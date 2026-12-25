"""M6 · 硬件交付转换 + 预算报告（计划书 §4 M6，V6 门禁）。

职责
----
1. **表交付**：从 npz 分片（单一真相源）生成——
   - 全表版 `deliver/energy_table.json` + `deliver/library_chis.json`
     （schema = pipeline/reports/m0_hardware_schema.md，与硬件 1L2Y 加载器
     逐字段兼容；先过 common.validate_* 再出门）；
   - 窗口版 `deliver/windows/{label}/energy_table.json`（含 window 附加块）。
2. **随机数预算**（给器件组的关键输入，`t4l_hardware_budget.json`）：
   - block-binary 核 + 顺序轮盘每 sweep 消耗 bit 数：估算公式 + 参考采样
     实测（1L2Y 口径：块内 Categorical 分解为一串 Bernoulli，平均消耗
     ≈ O(停止位)）；
   - 大 K_i 残基（Q/N/R 类 100+）单列轮盘成本，交器件组决策
     （顺序轮盘 vs Knuth-Yau）；
   - 硬件 4 路 MTJ 40 Mbit/s → 每 sweep 时长上限 → sweep/s 速率预测。
3. **硬件验收清单**（`硬件验收清单.md`）：硬件端复测项（退火 vs 参考
   GMEC、窗口占据 vs ground truth）+ 1L2Y 四坑预防——每个数字带口径标签
   （池版本/scorefxn/kT）、能耗口径写明、收敛判据写明、失败样本处置规则
   写明（不剔除、计入 n_fail）。

纯 numpy/stdlib；大 JSON 生成注意流式写与内存。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M6 · 交付转换 + 预算报告")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--check", action="store_true", help="V6：五件套齐全性 + schema 校验")
    args = ap.parse_args(argv)
    raise SystemExit("M6 未实现：依赖 M1–M5 产物。")


if __name__ == "__main__":
    main()
