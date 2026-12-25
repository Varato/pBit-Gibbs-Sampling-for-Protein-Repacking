"""管线公共层：预注册常量、概率折算、能量表分片 IO、交付 JSON schema 校验。

设计约束（T4L实施方案_工程细化_20261203.md §2.2/§3）：
- 蛋白无关：路径由调用方传入或经 protein_dir(key) 推导，禁止硬编码 3FA0；
- 自包含：不 import 本仓 GUI 代码（engine/sampler/gui），整个 pipeline/
  可原样搬进 WSL/PyRosetta 环境跑（决策 D5）；
- 口径：全池（Dunbrack 无剪枝）；数值一律 float64（决策 D1——65 万格
  二进制仅 ~5 MB，而 float32 的 ulp 在 |E|≈10 REU 时会顶穿 10⁻⁶ 审计门）；
- 温度档预注册（计划书 §5.3）：kT ∈ {0.4, 0.617, 1.0}，退火 3→0.02，
  不临时加档。

Run: 被 pipeline 各模块 import；也可
  python -m pipeline.common
对仓内 v1 样例（data/energy_table.json 等）跑 schema 冒烟。
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
PROTEINS_DIR = REPO / "proteins"

# ---- 预注册常量（决策 D6，计划书 §5.3） ----
KT_TIERS = (0.4, 0.617, 1.0)        # 0.617 = 310 K 体温档（1 REU ≈ 1 kcal/mol）
ANNEAL_KT_HI = 3.0                  # 几何退火区间（对齐硬件 PPT）
ANNEAL_KT_LO = 0.02
PT_LADDER = (0.02, 0.3, 1.0, 3.0)   # 并行回火 4 副本
PT_SWAP_EVERY = 10                  # 每 10 sweep 交换一次
MERGE_NEAR_DUP_DEG = 5.2            # 近重复 χ 合并阈值（°，1L2Y 口径）
AUDIT_TOL = 1e-6                    # V1 抽查回读容差（REU）
SCOREFXN = "ref2015"

# 边来源标记（v1 样例实测两种；语义 = 建边依据，不参与能量求和）
EDGE_TYPES = ("sequence-adj", "spatial-only")

# 蛋白注册表：新蛋白 = 加一行 + proteins/{key}/ 按模板建目录（proteins/README.md）
PROTEINS: dict[str, dict] = {
    "1l2y": {"struct": "1L2Y_model1.pdb", "label": "Trp-cage，全池口径回归基准"},
    "t4l": {"struct": "3fa0.pdb", "label": "T4 溶菌酶，本次目标"},
}

# χ 与 χ+180 同一构象（末端基团二重对称）→ 距离折叠（与 engine.py 同表）
DEGEN = {"L": {2}, "F": {2}, "Y": {2}, "W": {2},
         "N": {2}, "D": {2}, "Q": {3}, "E": {3}, "R": {5}}


def protein_dir(key: str) -> Path:
    """蛋白 key → proteins/{key} 目录（未注册/不存在即报错，防静默拼错）。"""
    if key not in PROTEINS:
        raise KeyError(f"未注册的蛋白 key：{key}（已注册：{sorted(PROTEINS)}）")
    d = PROTEINS_DIR / key
    if not d.is_dir():
        raise FileNotFoundError(f"{d} 不存在（按 proteins/README.md 模板建立）")
    return d


def cond_probs(v, kT: float) -> np.ndarray:
    """条件能量向量 → 归一概率 p = softmax(-v/kT)。

    与 engine.cond_probs 同式（自包含副本，决策 D5）：温度折算全在引擎侧，
    硬件侧拿到的 p 已折算完毕、不要再乘 kT。
    """
    z = -np.asarray(v, dtype=np.float64) / kT
    z -= z.max()                     # 数值稳定
    w = np.exp(z)
    return w / w.sum()


def circ_dist(a: float, b: float, fold: bool) -> float:
    """二面角距离（°）；fold=True 时按末端基团二重对称折叠（DEGEN 表用）。"""
    d = abs(((a - b + 180.0) % 360.0) - 180.0)
    return min(d, 180.0 - d) if fold else d


# ---- 能量表分片 IO（实施方案 §3.1：单一真相源 = npz 分片，float64） ----

def save_shard(path, i: int, res: str, E_self, edges) -> None:
    """落盘残基 i 的分片：E_self[K_i] + 其邻边 E_int[K_i,K_j]（仅存 j>i 一侧）。

    edges: [(j:int, M:K_i×K_j array-like), ...]；行列约定与交付 JSON 一致：
    行 = res_i（本片残基）候选，列 = res_j 候选。
    """
    d = {"i": np.int64(i), "res": res,
         "E_self": np.asarray(E_self, dtype=np.float64)}
    for n, (j, M) in enumerate(edges):
        d[f"j_{n}"] = np.int64(j)
        d[f"M_{n}"] = np.asarray(M, dtype=np.float64)
    np.savez(str(path), **d)


def load_shard(path) -> dict:
    """读回分片 → {i, res, E_self[float64,K_i], edges:[(j, M[float64,K_i,K_j])]}。"""
    with np.load(str(path)) as z:
        i, res = int(z["i"]), str(z["res"])
        E_self = z["E_self"]
        edges = [(int(z[f"j_{n}"]), z[f"M_{n}"]) for n in range(len(z.files) // 2 - 1)]
    return {"i": i, "res": res, "E_self": E_self, "edges": edges}


def sha256_file(path) -> str:
    """整文件 sha256（manifest 的分片完整性凭据，checkpoint 续跑校验用）。"""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(path, payload: dict) -> None:
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=1),
                          encoding="utf-8")


def load_manifest(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---- 交付 JSON schema 校验（M0.2 基准 = 硬件跑通的 data/*.json 金样例） ----

def validate_energy_table_json(path, library_path=None) -> list[str]:
    """校验 energy_table.json：字段齐全、维度自洽、边不重复。

    维度约定：E_int 为 K_i×K_j 嵌套列表，行 = res_i 候选、列 = res_j 候选
    （由 engine.cond 的 M[:, state[j]] 用法反推）。返回问题清单（空 = 通过）。
    """
    problems: list[str] = []
    T = json.loads(Path(path).read_text(encoding="utf-8"))
    for k in ("scorefxn", "convention", "nodes", "edges"):
        if k not in T:
            problems.append(f"缺顶层字段 {k}")
    if not isinstance(T.get("nodes"), list) or not T["nodes"]:
        return problems + ["nodes 为空或非列表"]

    K, pdbnum = {}, {}
    for n, node in enumerate(T["nodes"]):
        for k in ("res", "pdbnum", "E_self"):
            if k not in node:
                problems.append(f"nodes[{n}] 缺字段 {k}")
        res, num, es = node.get("res"), node.get("pdbnum"), node.get("E_self")
        if not isinstance(es, list) or not all(isinstance(x, (int, float)) for x in es):
            problems.append(f"nodes[{n}].E_self 非数值列表")
            continue
        if res in K:
            problems.append(f"残基重复：{res}")
        K[res], pdbnum[res] = len(es), num
        tail = "".join(c for c in str(res) if c.isdigit())
        if str(num) != tail:
            problems.append(f"res {res} 的编号后缀与 pdbnum {num} 不一致")

    seen = set()
    for e in T.get("edges", []):
        ri, rj = e.get("res_i"), e.get("res_j")
        for k in ("res_i", "res_j", "i", "j", "type", "E_int"):
            if k not in e:
                problems.append(f"edge {ri}-{rj} 缺字段 {k}")
        if ri not in K or rj not in K:
            problems.append(f"edge {ri}-{rj} 端点不在 nodes 里")
            continue
        if ri == rj:
            problems.append(f"自环边 {ri}")
        if (ri, rj) in seen or (rj, ri) in seen:
            problems.append(f"重复边 {ri}-{rj}")
        seen.add((ri, rj))
        if e.get("i") != pdbnum[ri] or e.get("j") != pdbnum[rj]:
            problems.append(f"edge {ri}-{rj} 的 i/j 与 pdbnum 不一致")
        if e.get("type") not in EDGE_TYPES:
            problems.append(f"edge {ri}-{rj} type 异常：{e.get('type')!r}")
        M = e.get("E_int")
        if (not isinstance(M, list) or len(M) != K[ri]
                or any(not isinstance(r, list) or len(r) != K[rj] for r in M)):
            problems.append(f"edge {ri}-{rj} E_int 维度 ≠ ({K[ri]},{K[rj]})")

    if library_path:
        lib = {f"{r.get('aa1')}{r.get('pdbnum')}": r for r in
               json.loads(Path(library_path).read_text(encoding="utf-8"))["residues"]}
        for res, k in K.items():
            if res not in lib:
                problems.append(f"{res} 不在 library 里")
            elif len(lib[res]["rotamer_chis"]) != k:
                problems.append(f"{res} 候选数不一致：表 {k} vs 库 "
                                f"{len(lib[res]['rotamer_chis'])}")
    return problems


def validate_library_json(path) -> list[str]:
    """校验 library_chis.json：字段齐全、每残基 χ 向量等长、res 键唯一。"""
    problems: list[str] = []
    L = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(L.get("residues"), list) or not L["residues"]:
        return ["residues 为空或非列表"]
    keys = set()
    for n, r in enumerate(L["residues"]):
        for k in ("pdbnum", "aa3", "aa1", "phi", "psi", "nchi_heavy",
                  "nchi_proton", "n_rotamers", "rotamer_chis"):
            if k not in r:
                problems.append(f"residues[{n}] 缺字段 {k}")
        chis, nr = r.get("rotamer_chis"), r.get("n_rotamers")
        if not isinstance(chis, list):
            continue
        if nr != len(chis):
            problems.append(f"residues[{n}] n_rotamers={nr} ≠ 实际 {len(chis)}")
        widths = {len(c) for c in chis}
        if len(widths) > 1:
            problems.append(f"residues[{n}] rotamer_chis 向量长度不一：{sorted(widths)}")
        key = f"{r.get('aa1')}{r.get('pdbnum')}"
        if key in keys:
            problems.append(f"残基键重复：{key}")
        keys.add(key)
    return problems


if __name__ == "__main__":
    fails = 0
    for name, fn in (("energy_table.json", validate_energy_table_json),
                     ("library_chis.json", lambda p: validate_library_json(p))):
        probs = fn(REPO / "data" / name)
        print(f"{name}: {'PASS' if not probs else 'FAIL'}")
        for s in probs:
            print("  -", s)
        fails += bool(probs)
    raise SystemExit(1 if fails else 0)
