"""M0 · 结构准备（两段式，计划书 §4 M0.3）。

--preflight（默认）纯 stdlib 完整性预检，不依赖 PyRosetta，任何 Python 可跑：
    解析 PDB 的 HEADER/TITLE/SEQRES/REMARK 465/470/ATOM/HETATM，报告——
    链与建模范围、缺失残基、缺失原子（声明 + 实测双重口径）、altloc、
    占据率、B 因子、氢原子、配体/水、二硫键（Cys SG–SG 距离）、构建信息
    （TITLE 里的突变体声明）、决策残基预估（非 Gly/Pro）→ Markdown 报告。
    只披露、不修复；清洗决定全部留给 --clean 并逐条给理由。

--clean   PyRosetta 清洗（pH 7 常态质子化、二硫键确认、缺侧链重建、
    cleaned.pdb）——需要 WSL+conda 的 PyRosetta 环境（M0.1），尚未实现。

用法（-I 隔离模式读取下载文件，只依赖 stdlib，见仓库环境约定）：
    python -I pipeline/structure_prep.py --protein t4l
    python -I pipeline/structure_prep.py --pdb proteins/1l2y/input/1L2Y_model1.pdb \
        --out proteins/1l2y/reports/m0_structure_report.md
"""
from __future__ import annotations

import argparse
import datetime as _dt
import math
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROTEINS = {"1l2y": "1L2Y_model1.pdb", "t4l": "3fa0.pdb"}

# 标准氨基酸重原子数（N,CA,C,O 为骨架；OXT 不算缺失）
EXPECTED_HEAVY = {
    "GLY": 4, "ALA": 5, "SER": 6, "CYS": 6, "PRO": 7, "THR": 7, "VAL": 7,
    "ILE": 8, "LEU": 8, "ASN": 8, "ASP": 8, "MET": 8, "GLN": 9, "GLU": 9,
    "LYS": 9, "HIS": 10, "PHE": 11, "ARG": 11, "TYR": 12, "TRP": 14,
}
SS_BOND_A, SS_NEAR_A = 2.5, 3.2      # 二硫键 / 近距判据（Å）


def parse_pdb(path: Path) -> dict:
    """单模型解析（多 MODEL 时取第一个），返回原始结构信息 dict。"""
    info = {"path": path, "header": "", "title": "", "idcode": "",
            "seqres": {}, "miss_res": [], "miss_atom": [],
            "res": {}, "het": {}, "water": set(), "n_models": 0, "ssbond": [],
            "altloc": 0, "occ_lt1": 0, "bs": [], "n_h": 0, "n_atom": 0}
    re465 = re.compile(r"^REMARK 465\s+([A-Z0-9]{2,3})\s+([A-Za-z])\s+(-?\d+)([A-Za-z])?\s*$")
    re470 = re.compile(r"^REMARK 470\s+([A-Z0-9]{2,3})\s+([A-Za-z])\s+(-?\d+)([A-Za-z])?\s+(.+)$")
    in_first_model, seen_model = True, False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        rec = line[:6].strip()
        if rec == "MODEL":
            info["n_models"] += 1
            if seen_model:
                in_first_model = False        # 只统计第一个 MODEL
            seen_model = True
            continue
        if rec in ("ATOM", "HETATM") and not in_first_model:
            continue
        if rec == "SSBOND":
            info["ssbond"].append(line.rstrip())
        if rec == "HEADER":
            info["header"] = line[10:50].strip()
            info["idcode"] = line[62:66].strip()
        elif rec == "TITLE":
            info["title"] += " " + line[10:].strip()
        elif rec == "SEQRES":
            toks = line.split()
            info["seqres"].setdefault(toks[2], []).extend(toks[4:])
        elif line.startswith("REMARK 465"):
            m = re465.match(line)
            if m and "MISSING" not in line and "FOLLOWING" not in line:
                info["miss_res"].append((m.group(2), int(m.group(3)), m.group(1)))
        elif line.startswith("REMARK 470"):
            m = re470.match(line)
            if m and "MISSING" not in line:
                info["miss_atom"].append((m.group(2), int(m.group(3)),
                                          m.group(1), m.group(5).split()))
        elif rec in ("ATOM", "HETATM"):
            name = line[12:16].strip()
            alt = line[16]
            resn = line[17:20].strip()
            chain = line[21]
            try:
                seq = int(line[22:26])
            except ValueError:
                continue
            ic = line[26].strip()
            try:
                x, y, z = float(line[30:38]), float(line[38:46]), float(line[46:54])
            except ValueError:
                continue
            try:
                occ, bf = float(line[54:60]), float(line[60:66])
            except ValueError:            # 部分文件占据率/B 列缺失——兜底，不丢原子
                occ, bf = 1.0, 0.0
            elem = line[76:78].strip().upper()
            if not elem:                  # 元素列缺失时按原子名推断（"1HB"→H，"CA"→C）
                stem = name.lstrip("0123456789")
                elem = (stem or name)[0]
            if elem in ("H", "D"):
                info["n_h"] += 1
                continue
            if alt not in (" ", "A"):
                info["altloc"] += 1
                continue                     # 只按主构象盘点
            if occ < 0.99:
                info["occ_lt1"] += 1
            info["n_atom"] += 1
            info["bs"].append(bf)
            key = (chain, seq, ic)
            if rec == "ATOM" or resn in EXPECTED_HEAVY:
                r = info["res"].setdefault(
                    key, {"resn": resn, "atoms": {}, "chain": chain, "seq": seq})
                r["atoms"].setdefault(name, (x, y, z))
            elif resn == "HOH":
                info["water"].add(key)
            else:
                h = info["het"].setdefault(key, {"resn": resn, "n": 0})
                h["n"] += 1
    return info


def dist(a, b) -> float:
    return math.dist(a, b)


def build_report(info: dict, protein: str | None) -> str:
    """结构信息 → Markdown 预检报告（只披露不修复）。"""
    p = info
    L: list[str] = []
    add = L.append
    add(f"# M0 结构预检报告（preflight）\n")
    add(f"- 蛋白：{protein or '（未指定，按 --pdb 路径）'}；文件：`{p['path']}`")
    add(f"- PDB ID：{p['idcode'] or '（无 HEADER 编号，NMR 提取模型常见）'}；"
        f"解析日期：{_dt.date.today().isoformat()}")
    add(f"- HEADER：{p['header'] or '—'}")
    add(f"- TITLE：{p['title'].strip() or '—'}")
    add("")

    chains = sorted({k[0] for k in p["res"]})
    add("## 1. 链与建模范围\n")
    for c in chains:
        seqs = sorted(s for (ch, s, _) in p["res"] if ch == c)
        std = [s for s in seqs if s >= 0]
        n_seqres = len(p["seqres"].get(c, []))
        gaps = []
        for a, b in zip(seqs, seqs[1:]):
            if b - a > 1 and a >= 0:
                gaps.append(f"{a + 1}–{b - 1}")
        add(f"- 链 {c}：建模残基 {min(seqs)}–{max(seqs)}（{len(seqs)} 个）；"
            f"SEQRES 声明 {n_seqres} 个；编号缺口：{', '.join(gaps) or '无'}")
    if p["n_models"] > 1:
        add(f"- ⚠ 文件含 {p['n_models']} 个 MODEL，本报告按第一个统计")
    add("")

    add("## 2. 缺失残基（REMARK 465 声明）\n")
    if p["miss_res"]:
        for ch, s, rn in p["miss_res"]:
            add(f"- 链 {ch} {s} {rn}")
    else:
        add("- 无声明")
    add("")

    add("## 3. 缺失原子\n")
    add("**声明口径（REMARK 470）**：")
    if p["miss_atom"]:
        for ch, s, rn, atoms in p["miss_atom"]:
            add(f"- 链 {ch} {s} {rn}：{' '.join(atoms)}")
    else:
        add("- 无声明")
    add("")
    add("**实测口径（重原子数 < 残基类型期望）**：")
    short = []
    for (ch, s, _), r in sorted(p["res"].items()):
        exp = EXPECTED_HEAVY.get(r["resn"])
        if exp and len(r["atoms"]) < exp:
            short.append(f"链{ch} {s} {r['resn']}（{len(r['atoms'])}/{exp}）")
    if short:
        for x in short:
            add(f"- {x}")
    else:
        add("- 未发现（所有标准残基重原子齐全）")
    add("")

    add("## 4. 结构质量指标\n")
    bs = p["bs"]
    if bs:
        add(f"- 重原子 {p['n_atom']} 个（另有氢/氘 {p['n_h']} 个）；"
            f"altloc 备选构象原子 {p['altloc']} 个；占据率 <0.99 的原子 {p['occ_lt1']} 个")
        add(f"- B 因子：min {min(bs):.1f} / mean {sum(bs)/len(bs):.1f} / max {max(bs):.1f}")
    add("")

    add("## 5. 配体、水与其他\n")
    hets = {}
    for h in p["het"].values():
        hets[h["resn"]] = hets.get(h["resn"], 0) + 1
    add(f"- 水（HOH）：{len(p['water'])} 个；HETATM 非水："
        f"{hets if hets else '无'}")
    nonstd = sorted({r['resn'] for r in p['res'].values()
                     if r['resn'] not in EXPECTED_HEAVY})
    add(f"- ATOM 记录中的非标准残基：{nonstd if nonstd else '无'}")
    add("")

    add(f"## 6. 二硫键检测（Cys SG–SG 距离；<{SS_BOND_A:g} Å 判键，<{SS_NEAR_A:g} Å 近距）\n")
    for s in p["ssbond"]:
        add(f"- 文件 SSBOND 声明：`{s}`")
    if not p["ssbond"]:
        add("- 文件无 SSBOND 声明")
    cys = [(f"{ch}{s}", r["atoms"]["SG"]) for (ch, s, _), r in sorted(p["res"].items())
           if r["resn"] == "CYS" and "SG" in r["atoms"]]
    any_ss = False
    for a in range(len(cys)):
        for b in range(a + 1, len(cys)):
            d = dist(cys[a][1], cys[b][1])
            if d < SS_BOND_A:
                any_ss = True
                add(f"- **{cys[a][0]}–{cys[b][0]}：{d:.2f} Å → 判定二硫键**")
            elif d < SS_NEAR_A:
                add(f"- {cys[a][0]}–{cys[b][0]}：{d:.2f} Å（近距，未达判据，待 --clean 确认）")
            else:
                add(f"- {cys[a][0]}–{cys[b][0]}：{d:.2f} Å（远距，无二硫键）")
    cys_list = [a for a, _ in cys]
    add(f"- Cys 清单：{cys_list if cys_list else '无'}"
        f"（成键 Cys 是否冻结出决策残基 → --clean 时决定）")
    if cys and not any_ss and not p["ssbond"] and any(
            h in hets for h in ("BME", "HED", "DTT", "TCE")):
        add("- 推断：结晶液含巯基乙醇/DTT 类物质（"
            + "/".join(h for h in ("BME", "HED", "DTT", "TCE") if h in hets)
            + "），Cys 大概率还原态——**若与计划书二硫键假设冲突，上报用户决策**"
            "（换结构 or 修订叙事，不得静默采用）")
    add("")

    add("## 7. 决策残基预估（非 Gly/Pro）\n")
    n_dec = sum(1 for r in p["res"].values()
                if r["resn"] in EXPECTED_HEAVY and r["resn"] not in ("GLY", "PRO"))
    his = [f"{r['chain']}{r['seq']}" for r in sorted(p["res"].values(),
                                                      key=lambda r: (r["chain"], r["seq"]))
           if r["resn"] == "HIS"]
    ngly = sum(1 for r in p["res"].values() if r["resn"] == "GLY")
    npro = sum(1 for r in p["res"].values() if r["resn"] == "PRO")
    add(f"- 建模标准残基中：Gly {ngly} / Pro {npro} / 其余（决策候选）**{n_dec}**")
    add(f"- His 清单（质子化状态按 pH 7 中性处理，--clean 决定）："
        f"{his if his else '无'}")
    add("")

    add("## 8. 待 --clean（PyRosetta，M0.1 后执行）决定的清单\n")
    add("1. HIS 质子化状态（默认 pH 7 中性 HIS）")
    add("2. 二硫键 Cys 的冻结/决策划分（若实测与计划书二硫键假设冲突——"
        "如 3FA0 实测无二硫键——先上报用户：换结构 or 修订叙事，不得静默采用）")
    add("3. 缺失残基/侧链的重建策略（如存在；以 REMARK 465/470 为准）")
    add("4. TITLE 声明的构建信息（突变体等）是否影响蛋白选型叙事——"
        "如与本蛋白计划书假设（如 WT）不符，须上报用户决策，不得静默采用")
    add("5. 配体/水是否剥离（侧链 repacking 默认剥离水，配体另行决定）")
    add("")
    add("> 本报告由 `pipeline/structure_prep.py --preflight` 生成，只披露不修复。")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="M0 结构准备：preflight（纯 stdlib 预检）/ clean（PyRosetta，未实现）")
    ap.add_argument("--protein", choices=sorted(PROTEINS), help="蛋白 key")
    ap.add_argument("--pdb", type=Path, help="结构文件路径（与 --protein 二选一）")
    ap.add_argument("--out", type=Path, help="报告输出路径（默认 proteins/{key}/reports/）")
    ap.add_argument("--clean", action="store_true", help="PyRosetta 清洗（未实现）")
    args = ap.parse_args(argv)

    if args.clean:
        raise SystemExit("--clean 需要 PyRosetta（WSL+conda 环境，M0.1）——尚未实现。"
                         "当前请先跑预检：去掉 --clean。")

    if args.protein:
        pdb = REPO / "proteins" / args.protein / "input" / PROTEINS[args.protein]
        out = args.out or REPO / "proteins" / args.protein / "reports" / "m0_structure_report.md"
        protein = args.protein
    elif args.pdb:
        pdb, out = args.pdb, args.out
        protein = None
    else:
        ap.error("需要 --protein 或 --pdb")

    if not pdb.is_file():
        raise SystemExit(f"结构文件不存在：{pdb}")
    info = parse_pdb(pdb)
    report = build_report(info, protein)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    n = sum(1 for r in info["res"].values()
            if r["resn"] in EXPECTED_HEAVY and r["resn"] not in ("GLY", "PRO"))
    print(f"[preflight] {pdb.name}: residues={len(info['res'])} "
          f"decision~={n} hydrogens={info['n_h']} -> {out}")


if __name__ == "__main__":
    main()
