"""M3 · 窗口切出（口径 A，计划书 §4 M3）。

职责
----
从全表分片切出窗口子表：给定窗口残基集 S，
`E_self^win(i,k) = E_self(i,k) + Σ_{j∉S,(i,j)∈E} E_int(i,k,j,x_j^frozen)`
（口径 A：冻结残基跨边能量并入 E_self；决策 D2——冻结态 = 全问题退火
GMEC 组合，若 M0.4 找回的 1L2Y 代码口径不同则以其为准并回写决策日志）。

T4L 三窗口（计划书指定）：
- `l99a_cavity`：残基 99 周 ±5 Å（含 F-helix 邻居；L99 按 WT Leu，L99A
  变体属 Phase 2）；
- `hydrophobic_core`：3–4 个 K_i 适中的密堆残基；
- `surface_flex`：含候选多的 Q/N/R 残基（大池子最坏情况）。

输入 / 输出
-----------
in : `proteins/t4l/shards/` + manifest + reference_run.json（取 GMEC 组合）
out: `proteins/t4l/windows/{label}/table.json`——字段与交付 schema 一致
     + `"window": {"residues": [...], "frozen_ref": "<GMEC 标识>",
     "convention_A": true}`

验收：组合数 ≤10⁷（超限缩窗并记录）；窗口表过
`common.validate_energy_table_json`。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M3 · 窗口切出（口径 A）")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--window", choices=("l99a_cavity", "hydrophobic_core", "surface_flex"))
    args = ap.parse_args(argv)
    raise SystemExit("M3 未实现：依赖 M2 分片 + M4 的 GMEC 组合（或 1L2Y 找回口径）。")


if __name__ == "__main__":
    main()
