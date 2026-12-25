"""M0.4 · 1L2Y 全池回归（重建管线的金标准对数，计划书 §4 M0.1）。

职责
----
重建的全池管线在 1L2Y（proteins/1l2y/input/1L2Y_model1.pdb）上完整跑
一遍，对齐上游验收三数字（计划书附表）：

| 项 | 目标 |
|---|---|
| 窗口 GMEC（Y3-W6-R16） | −11.66 REU |
| 全问题退火 GMEC | −13.453 REU（与 Rosetta packer 同组合） |
| block 核窗口 KL | ≤ 5.6×10⁻⁴（= 双独立链噪声地板） |

三数字全中 = 基线可信，才允许动 T4L（M1 起）。附加回归项（有则更佳）：
SA 对照 KL 0.73 @ kT=0.5、单点 Gibbs τ ≈ 5 sweep、310K ⟨E⟩ 自洽
−9.68±1.88 vs −9.78±1.90、QUBO 系数审计 max|ΔE| < 10⁻⁸（152 bit 时代）。

注意：这是**全池口径**（400 候选），与本仓 GUI 的 v1 截断池
（152 候选，GMEC −8.407）是两回事——见 proteins/README.md 口径表。

依赖 PyRosetta（WSL 环境）+ 找回的上游文档/旧代码（若用户提供了旧仓，
先 diff 重建代码与其代码摘录再跑对数）。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M0.4 · 1L2Y 全池回归对数")
    ap.add_argument("--pdb", default="proteins/1l2y/input/1L2Y_model1.pdb")
    args = ap.parse_args(argv)
    raise SystemExit("M0.4 未实现：依赖 M0.1（PyRosetta 环境）+ 管线模块执行体。"
                     "回归目标三数字见模块 docstring。")


if __name__ == "__main__":
    main()
