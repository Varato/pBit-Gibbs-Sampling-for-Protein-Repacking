"""M3 · 窗口精确 Boltzmann（ground truth，计划书 §4 M3）。

职责
----
对窗口表做混合进制全枚举（≤10⁷ 态；10⁷ × 8 B ≈ 80 MB/窗口，超限缩窗），
流式累积（log-sum-exp 防溢出）产出：
- 精确能谱（简并度）；
- 各 kT 档（`common.KT_TIERS` = 0.4/0.617/1.0）的精确 Boltzmann 分布：
  逐残基 marginal、⟨E⟩；
- GMEC 与 gap（到次优组合）；
- **τ 实测**：双独立 Gibbs 链的积分自相关时间（T4L 核心区可能远超 1L2Y
  的 5 sweep——这是 PT 模式正当性证据，如实报告，计划书 §6）。

输入 / 输出
-----------
in : `proteins/{key}/windows/{label}/table.json`
out: `proteins/{key}/windows/{label}/truth.json`（小文件，进 git——窗口
     验收的 ground truth 凭据）

纯 numpy，无 PyRosetta——M3 窗口表到手即可实现。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M3 · 窗口精确 Boltzmann 枚举")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--window", required=True)
    args = ap.parse_args(argv)
    raise SystemExit("M3 未实现：等 window_table 产出窗口表。纯 numpy，随时可实现。")


if __name__ == "__main__":
    main()
