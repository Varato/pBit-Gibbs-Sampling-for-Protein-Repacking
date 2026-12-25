"""M5/M4 · block-binary 核采样器（V3 采样门禁的对拍方）。

职责
----
在 QUBO 二值表示上跑 block-binary Gibbs：每残基块内按 one-hot 互斥约束
采样（**约束在块内处理，不进 J 矩阵**——三不变量之 3）。用途：
- M3 窗口上 vs 精确 Boltzmann 算 KL（V3：KL ≤ 双独立链噪声地板）；
- 与 Potts 核（gibbs_full）等价性对拍（1L2Y 已证 KL ≤ 5.6×10⁻⁴ = 噪声
  地板，三不变量之 2）；
- M6 随机数预算：块内 Categorical 分解为一串 Bernoulli（顺序轮盘）的
  每 sweep bit 消耗实测口径。

纯 numpy，无 PyRosetta。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="block-binary 核（窗口 KL 门禁）")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--kl-gate", action="store_true", help="V3：窗口 KL vs truth.json")
    args = ap.parse_args(argv)
    raise SystemExit("M5 block-binary 核未实现：依赖 M3 窗口表 + truth.json。")


if __name__ == "__main__":
    main()
