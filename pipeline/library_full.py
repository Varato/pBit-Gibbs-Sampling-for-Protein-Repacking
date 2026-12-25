"""M1 · Dunbrack 全池候选库（计划书 §4 M1）。

职责
----
对每个决策残基（非 Gly/Pro，清单来自 M0 结构报告）做
`get_all_rotamer_samples(bbs)` 全池查询，**无剪枝**；min-merge 口径与
1L2Y 严格一致：
- 质子子态合并到重原子（能量取 min）；
- 近重复 χ ≤ `common.MERGE_NEAR_DUP_DEG`(5.2°) 合并；
- canonical 概率降序编号，输出 χ 均值向量 + 先验概率（仅元数据、不进
  能量——fa_dun 已含 Dunbrack 概率，决策 D3）。

输入 / 输出
-----------
in : `proteins/{key}/input/cleaned.pdb`（M0.3 --clean 产物）
out: `proteins/{key}/library.json`——字段与 `data/library_chis.json` 逐字段
     对齐（schema 见 pipeline/reports/m0_hardware_schema.md）+ 可选 `prior`
     + `proteins/{key}/reports/m1_library_stats.md`

验收
----
- N 决策残基、逐残基 K_i、ΣK_i 对齐计划书 §1.2 预估（T4L ~145 /
  4500–5500），偏差大报告原因；
- K_i 分布直方图 + 最大 K_i 残基清单（Q/N/R 类 100+，硬件顺序轮盘成本
  大头，M6 预算要用）；
- Dunbrack 查询空/异常少的残基（罕见 φψ）记录并按 packer 默认行为兜底。

依赖 PyRosetta（WSL 环境）——M0.1 环境就绪 + M0.4 管线回归后实现执行体。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M1 · Dunbrack 全池候选库")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--pdb", help="覆盖默认结构路径（默认 input/cleaned.pdb）")
    ap.add_argument("--out", help="覆盖默认输出路径")
    args = ap.parse_args(argv)
    raise SystemExit(
        "M1 未实现：等 M0.1（WSL+PyRosetta 环境）与 M0.4（1L2Y 回归三数字）"
        "完成后动工。本骨架的规格见模块 docstring。")


if __name__ == "__main__":
    main()
