# M0 结构预检报告（preflight）

- 蛋白：t4l；文件：`C:\Users\Chen\Workspace\MTJ-Gibbs-Sampling\proteins\t4l\input\3fa0.pdb`
- PDB ID：3FA0；解析日期：2026-12-03
- HEADER：HYDROLASE
- TITLE：EVAULAUTION AT ATOMIC RESOLUTION OF THE ROLE OF STRAIN IN DESTABILIZING THE TEMPERATURE SENSITIVE T4 LYSOZYME MUTANT ARG96-- >HIS

## 1. 链与建模范围

- 链 A：建模残基 1–162（162 个）；SEQRES 声明 162 个；编号缺口：无

## 2. 缺失残基（REMARK 465 声明）

- 无声明

## 3. 缺失原子

**声明口径（REMARK 470）**：
- 链 A 162 LYS：CG CD CE NZ

**实测口径（重原子数 < 残基类型期望）**：
- 链A 162 LYS（5/9）

## 4. 结构质量指标

- 重原子 1531 个（另有氢/氘 0 个）；altloc 备选构象原子 37 个；占据率 <0.99 的原子 83 个
- B 因子：min 11.2 / mean 20.2 / max 122.4

## 5. 配体、水与其他

- 水（HOH）：218 个；HETATM 非水：{'HED': 1, 'BME': 1, 'PO4': 2, 'CL': 2, 'K': 1}
- ATOM 记录中的非标准残基：无

## 6. 二硫键检测（Cys SG–SG 距离；<2.5 Å 判键，<3.2 Å 近距）

- 文件无 SSBOND 声明
- A54–A97：29.04 Å（远距，无二硫键）
- Cys 清单：['A54', 'A97']（成键 Cys 是否冻结出决策残基 → --clean 时决定）
- 推断：结晶液含巯基乙醇/DTT 类物质（BME/HED），Cys 大概率还原态——**若与计划书二硫键假设冲突，上报用户决策**（换结构 or 修订叙事，不得静默采用）

## 7. 决策残基预估（非 Gly/Pro）

- 建模标准残基中：Gly 11 / Pro 3 / 其余（决策候选）**148**
- His 清单（质子化状态按 pH 7 中性处理，--clean 决定）：['A31']

## 8. 待 --clean（PyRosetta，M0.1 后执行）决定的清单

1. HIS 质子化状态（默认 pH 7 中性 HIS）
2. 二硫键 Cys 的冻结/决策划分（若实测与计划书二硫键假设冲突——如 3FA0 实测无二硫键——先上报用户：换结构 or 修订叙事，不得静默采用）
3. 缺失残基/侧链的重建策略（如存在；以 REMARK 465/470 为准）
4. TITLE 声明的构建信息（突变体等）是否影响蛋白选型叙事——如与本蛋白计划书假设（如 WT）不符，须上报用户决策，不得静默采用
5. 配体/水是否剥离（侧链 repacking 默认剥离水，配体另行决定）

> 本报告由 `pipeline/structure_prep.py --preflight` 生成，只披露不修复。