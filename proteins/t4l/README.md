# t4l —— T4 溶菌酶（本次目标）

- 结构：`input/3fa0.pdb`（RCSB 下载，3572 行，高分辨率）
- 口径：**全池**（Dunbrack 无剪枝）；scorefxn=ref2015（REU）；
  kT ∈ {0.4, 0.617, 1.0}（预注册，不加档）
- 预期规模（计划书 §1.2）：决策残基 ~145 / 候选 ~4500–5500 / 相互作用边
  ~500–650 / 能量格 ~50–65 万 / QUBO ~5000 bit / 组合空间 ~10⁵⁰（不可枚举，
  窗口协议是唯一验收路径）

## 里程碑状态

- [x] M0.3a 结构预检（preflight，纯 stdlib）→ `reports/m0_structure_report.md`
- [ ] M0.3b PyRosetta 清洗（质子化 pH7、二硫键确认、缺侧链处理、突变体
      构建信息决策）→ `input/cleaned.pdb`
- [ ] M1 候选池 → `library.json`（K_i 直方图 + 大池残基清单进 reports）
- [ ] M2 能量表（分片 checkpoint）→ `shards/` + `manifest.json`
- [ ] M3 三窗口 ground truth → `windows/{l99a_cavity,hydrophobic_core,surface_flex}/`
- [ ] M4 参考采样器（恒温/退火/PT）→ `reference_run.json`
- [ ] M5 QUBO + 五门禁 → `qubo.npz` + `reports/m5_gate_report.md`
- [ ] M6 交付 → `deliver/`（全表/窗口 JSON + 预算 + 硬件验收清单）

## 阻塞项（M0.0，见 T4L实施方案 §9）

1. 上游文档/旧全池代码位置（决定 M0.4 回归还是重建对数）
2. PyRosetta 环境（组里已有 or WSL2 新建）
3. 硬件组 schema 确认（`pipeline/reports/m0_hardware_schema.md` §4 四点）

## 注意

- ⚠ 3FA0 的 TITLE 显示这是 **R96H 温度敏感突变体**（非严格 WT）；预检实测
  **C54–C97 SG–SG ≈ 29 Å、无 SSBOND、含 BME/HED → 无二硫键（Cys 还原态）**，
  与计划书"C54–C97 二硫键"假设冲突——已决策：**接受现状**（D8，
  2026-12-25，Cys 还原态按普通决策残基处理，报告如实标注）。
  详见 `reports/m0_structure_report.md` 与 `pipeline/reports/decisions.md`。
- 与 `proteins/1l2y/` 布局同构，任何对照直接 diff 两目录。
