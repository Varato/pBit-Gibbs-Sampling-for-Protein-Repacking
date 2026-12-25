# 1l2y —— Trp-cage（管线回归基准，全池口径）

- 结构：`input/1L2Y_model1.pdb`（= 仓内 `data/1L2Y_model1.pdb` 的副本，
  NMR model 1，20 残基干净结构）
- 角色：M0.4 重建管线后在此蛋白上回归**上游三数字**（计划书附表）：

| 项 | 目标 |
|---|---|
| 窗口 GMEC（Y3-W6-R16） | −11.66 REU |
| 全问题退火 GMEC | −13.453 REU（与 Rosetta packer 同组合） |
| block 核窗口 KL | ≤ 5.6×10⁻⁴（= 双独立链噪声地板） |

## 与 data/ 的关系（勿混口径）

`data/`（仓根）是 **v1 截断池**：152 候选、GMEC −8.407，GUI 演示与已完成
的 MTJ 硬件对接用的就是它——**冻结勿动**。本目录是**全池口径**（400 候选），
数字体系完全不同（见上表）。两套数字不可互相引用；对外报数必须带口径标签。

## 状态

- [x] input 就位（1L2Y_model1.pdb 副本）
- [x] M0.3a 结构预检 → `reports/m0_structure_report.md`
- [ ] M0.4 全池回归三数字（等 PyRosetta 环境 + 管线模块执行体）
