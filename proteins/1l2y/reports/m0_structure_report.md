# M0 结构预检报告（preflight）

- 蛋白：1l2y；文件：`C:\Users\Chen\Workspace\MTJ-Gibbs-Sampling\proteins\1l2y\input\1L2Y_model1.pdb`
- PDB ID：（无 HEADER 编号，NMR 提取模型常见）；解析日期：2026-12-03
- HEADER：—
- TITLE：—

## 1. 链与建模范围

- 链 A：建模残基 1–20（20 个）；SEQRES 声明 0 个；编号缺口：无

## 2. 缺失残基（REMARK 465 声明）

- 无声明

## 3. 缺失原子

**声明口径（REMARK 470）**：
- 无声明

**实测口径（重原子数 < 残基类型期望）**：
- 未发现（所有标准残基重原子齐全）

## 4. 结构质量指标

- 重原子 154 个（另有氢/氘 150 个）；altloc 备选构象原子 0 个；占据率 <0.99 的原子 0 个
- B 因子：min 0.0 / mean 0.0 / max 0.0

## 5. 配体、水与其他

- 水（HOH）：0 个；HETATM 非水：无
- ATOM 记录中的非标准残基：无

## 6. 二硫键检测（Cys SG–SG 距离）

- Cys 清单：无（二硫键 Cys 是否冻结为决策残基 → --clean 时决定）

## 7. 决策残基预估（非 Gly/Pro）

- 建模标准残基中：Gly 3 / Pro 4 / 其余（决策候选）**13**
- His 清单（质子化状态按 pH 7 中性处理，--clean 决定）：无

## 8. 待 --clean（PyRosetta，M0.1 后执行）决定的清单

1. HIS 质子化状态（默认 pH 7 中性 HIS）
2. 二硫键 Cys 的冻结/决策划分
3. 缺失残基/侧链的重建策略（如存在；以 REMARK 465/470 为准）
4. TITLE 声明的构建信息（突变体等）是否影响蛋白选型叙事——如与本蛋白计划书假设（如 WT）不符，须上报用户决策，不得静默采用
5. 配体/水是否剥离（侧链 repacking 默认剥离水，配体另行决定）

> 本报告由 `pipeline/structure_prep.py --preflight` 生成，只披露不修复。