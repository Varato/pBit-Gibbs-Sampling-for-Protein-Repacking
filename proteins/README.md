# proteins/ —— 多蛋白数据目录（结构约定）

本仓的格局是"**一套管线代码 + 每蛋白一个数据目录**"：

- **代码只有一份**：`pipeline/`（蛋白无关，CLI 一律 `--protein {key}` 参数化，
  不硬编码任何 PDB）。Phase 2 加 GB1 / ubiquitin = 在这里建目录 +
  `pipeline/common.py` 注册一行 key，零代码改动。
- **数据按蛋白分目录**：`proteins/{key}/`，内部布局**完全同构**（见下），
  两个蛋白任何时刻可以直接 diff 对照。
- **GUI 的 `data/` 冻结**：那是 1L2Y v1 截断池（MTJ 硬件已对接的口径），
  归 GUI 演示仓专用；管线不读不写，避免口径污染。

```
仓根
├── engine.py / sampler/ / gui.py / ...     # GUI 演示仓（冻结，selftest+pytest 全绿）
├── data/                                   # 1L2Y v1 截断池（GUI+硬件对接口径，冻结）
├── pipeline/                               # 蛋白无关管线代码（一份）
│   ├── common.py        # 常量/softmax/分片 IO/schema 校验（无 PyRosetta，本仓 venv 可跑）
│   ├── structure_prep.py# M0 结构下载清洗（--preflight 纯 stdlib 可先跑）
│   ├── library_full.py / energy_table_full.py / window_table.py / window_bruteforce.py
│   ├── gibbs_full.py / qubo_encode.py / qubo_gibbs.py / deliver.py / regress_1l2y.py
│   ├── tests/           # 管线测试：.venv/Scripts/python -m pytest pipeline/tests -q
│   └── reports/         # 跨蛋白报告（m0_hardware_schema.md、decisions.md）
└── proteins/
    ├── README.md        # 本文件
    ├── 1l2y/            # 全池口径回归基准
    └── t4l/             # 本次目标
```

## 口径关系（先看这张表——1L2Y 时代最大的坑就是混口径）

| 目录 | 蛋白 | 结构文件 | 池口径 | 角色 |
|---|---|---|---|---|
| `data/`（仓根） | 1L2Y | `1L2Y_model1.pdb` | v1 截断池 152 候选，GMEC **−8.407** | GUI 演示 + 已完成的 MTJ 硬件对接（**冻结勿动**） |
| `proteins/1l2y/` | 1L2Y | `input/1L2Y_model1.pdb`（副本） | 全池 400 候选，退火 **−13.453** / 窗口 **−11.66** | 管线重建后的回归基准（M0.4 三数字） |
| `proteins/t4l/` | T4L 溶菌酶 | `input/3fa0.pdb` | 全池 ~4500–5500（M1 实测） | 本次目标（计划书主对象） |

任何对外引用的数字必须带口径标签（池版本 / scorefxn=ref2015 / kT）。

## 每个蛋白目录的布局（同构模板）

```
proteins/{key}/
  README.md            # 状态看板：口径声明 + 里程碑打勾 + 阻塞项
  input/               # {结构}.pdb（原始下载）、cleaned.pdb（M0 PyRosetta 清洗后）
  reports/             # 本蛋白各里程碑报告（m0_structure_report.md、m1_library_stats.md、
                       #   m2_table_stats.md、m5_gate_report.md …）
  library.json         # M1 候选池（χ 均值 + prior，canonical 降序编号）
  shards/              # M2 能量表分片（每残基一片 npz，float64，checkpoint 单位）
  manifest.json        # M2 进度 + 统计 + 每片 sha256（续跑凭据）
  windows/{label}/     # M3 窗口：table.json（口径 A 切出）+ truth.json（精确 Boltzmann）
                       #   label 约定：l99a_cavity / hydrophobic_core / surface_flex
  reference_run.json   # M4 参考采样器成绩单（KL/退火对拍/τ/性能）
  qubo.npz             # M5 one-hot QUBO（sparse 存储）
  deliver/             # M6 交付（energy_table.json 全表版 + 窗口版 + library_chis.json
                       #   + t4l_hardware_budget.json + 硬件验收清单，schema 见
                       #   pipeline/reports/m0_hardware_schema.md）
```

## 新蛋白接入（Phase 2：GB1 / ubiquitin）

1. `proteins/gb1/` 按模板建目录，结构 PDB 放 `input/`；
2. `pipeline/common.py` 的 `PROTEINS` 注册 key 与结构文件名；
3. 全部命令传 `--protein gb1`。

## git 策略

进 git：`input/`、`reports/`、各 README、`manifest.json`、`windows/*/truth.json`、
`library.json`、`reference_run.json`（验收证据，小）。
忽略（可由管线再生成，见 `.gitignore`）：`shards/`、`deliver/`、`qubo.npz`、
`windows/*/table.json`。
