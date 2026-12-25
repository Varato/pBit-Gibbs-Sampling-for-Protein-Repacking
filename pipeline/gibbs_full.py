"""M4 · Potts Gibbs 参考采样器（计划书 §4 M4；验收基准的对拍方）。

职责
----
`GibbsTable` 同构的逐残基单点 Gibbs（Gumbel-max；`common.cond_probs` 折算
温度），放大到 T4L 全问题（~145 残基）。三种模式：
1. **恒温**：kT ∈ `common.KT_TIERS`，逐残基后验 marginal + ⟨E⟩；
2. **几何退火**：`common.ANNEAL_KT_HI→ANNEAL_KT_LO`（3→0.02），多种子；
3. **并行回火 PT**：`common.PT_LADDER` 4 副本，每 `PT_SWAP_EVERY` sweep
   交换一次（对齐硬件 PPT，给硬件端行为预测）。

验收（计划书 V3/V4/V5，全部对齐 1L2Y 协议）
-------------------------------------------
- 退火 ≥5 种子到达同一能量/同一组合，并与 **PyRosetta pack_rotamers 全问题
  run 互验同解**（T4L 全问题唯一可做的全局对拍）；
- 恒温：⟨E⟩ 末段 vs 独立链自洽 |Δ⟨E⟩| ≤ 1σ；
- 性能：每 10⁵ sweep 耗时入报告（预估 ~35–60 s 纯 numpy）；若 >10 分钟只做
  向量化/实现层优化，**不改算法**（负面清单，计划书 §5.2）。

输入 / 输出
-----------
in : `proteins/{key}/shards/` + manifest
out: `proteins/{key}/reference_run.json` + 三张图（marginal 散点 / KL vs
     kT / GMEC 占据率 vs 温度，同 1L2Y 图式，matplotlib）

纯 numpy 核心；退火-与-packer-互验那一步需要 PyRosetta（WSL）。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M4 · Potts Gibbs 参考采样器（三模式）")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--mode", choices=("equil", "anneal", "pt"), default="anneal")
    ap.add_argument("--seeds", type=int, default=5)
    args = ap.parse_args(argv)
    raise SystemExit("M4 未实现：依赖 M2 分片。纯 numpy 核心随时可实现；"
                     "packer 互验需 WSL 环境。")


if __name__ == "__main__":
    main()
