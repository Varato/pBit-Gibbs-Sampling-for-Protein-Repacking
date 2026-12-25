"""M5 · one-hot QUBO 编码 + 五道门禁（计划书 §4 M5，V2 门禁）。

职责
----
把 Potts 问题编码为 one-hot QUBO：h（~5000 项，来自 E_self）+ J（来自
E_int 格，~50–65 万）。**决策 D4：J 用 scipy.sparse（COO 按边分块组装），
绝不实例化 5000² 稠密阵**；互斥约束不烘焙进 J（三不变量之 3——采样时块内
处理，λ 三难困境的教训）。

五道门禁（全部向量化，`--gates all` 或单选）：
1. 系数审计：h + J 与能量表逐格恒等，max|Δ| < 10⁻⁶（1L2Y 时代 152 bit
   做到过 <10⁻⁸）；
2. 随机有效态 roundtrip：≥10⁴ 样本，E_QUBO(有效态) ≡ E_Potts；
3. 窗口子块全枚举对拍（用 M3 窗口）；
4. 罚项单独验证（非整 λ，1L2Y 协议）；
5. Ising 形式转换核对（s = 2x−1 的 h/J 变换）。

输入 / 输出
-----------
in : `proteins/{key}/shards/` + manifest
out: `proteins/{key}/qubo.npz`（sparse COO + 偏置 + λ 记录）
     + `proteins/{key}/reports/m5_gate_report.md`（五门禁各自数字）

纯 numpy/scipy，无 PyRosetta。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M5 · one-hot QUBO 编码 + 五道门禁")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--gates", default="all",
                    help="all 或逗号分隔：audit,roundtrip,window,penalty,ising")
    args = ap.parse_args(argv)
    raise SystemExit("M5 未实现：依赖 M2 分片（窗口门禁另依赖 M3）。可与 M4 并行。")


if __name__ == "__main__":
    main()
