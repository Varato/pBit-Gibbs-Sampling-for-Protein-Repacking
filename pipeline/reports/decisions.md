# 决策日志（预注册，执行中只增不改）

来源：T4L实施方案_工程细化_20261203.md §6。改口径必须新开条目并注明动因，
不许原地改写已定条目。

## 已定

- **D1** npz 内部一律 float64（弃计划书草案的 float32：65 万格二进制仅
  ~5 MB，而 float32 的 ulp 在 |E|≈10 REU 时会顶穿 V1 的 10⁻⁶ 审计门）。
- **D2** 窗口口径 A 的冻结残基态 = 全问题退火 GMEC 组合（M0.4 找回 1L2Y
  代码后复核；若口径不同，以找回口径为准并在此更新）。
- **D3** library 的 prior 仅元数据、不进能量（fa_dun 已含 Dunbrack 概率）。
- **D4** QUBO 的 J 用 scipy.sparse 按边分块组装，门禁审计全部向量化，
  不实例化 5000² 稠密阵。
- **D5** pipeline 包自包含，不 import 本仓 GUI 代码（数据在 proteins/{key}/）。
- **D6** 温度档 kT∈{0.4, 0.617, 1.0}、退火 3→0.02、PT 4 副本每 10 sweep
  交换——预注册，不临时加档。
- **D7**（2026-12-03 布局定稿）代码 `pipeline/` + 数据 `proteins/{key}/`
  同构目录；交付 JSON 的 E_int[K_i][K_j] 行 = res_i 候选（与 data/ 金样例
  及 engine.cond 用法一致）；边字段含 i/j 冗余编号与 type 标记
  （sequence-adj / spatial-only，不参与能量求和）。
- **D8**（2026-12-25，Q1 用户拍板）接受 3FA0 现状：R96H 温度敏感突变体、
  无二硫键（C54–C97 SG–SG ≈ 29 Å）、Cys 还原态按普通决策残基处理；
  不换 2LZM，一切对外报告如实标注构建背景。
- **D9**（2026-12-25，环境路线变更）PyRosetta 环境改走 **macOS 本机**
  （官方有 mac 原生包；Windows 无原生 wheel，WSL 探测弃用）。历史文档中
  "WSL+conda"的表述一律按"PyRosetta 环境 = macOS conda/pip"理解；搭建
  脚本 `pipeline/env/setup_mac.sh`，说明见 `pipeline/env/README.md`。
  管线代码本身环境无关，Mac 上命令不变（python -m pipeline.<模块>）。

## 待用户决策（OPEN）

- 上游文档/旧全池代码位置（`成果总结_Dunbrack到Gibbs_20260922_*.md`、
  `忆阻器pbit侧链构象采样_方法总结_v1_*.md` 或旧代码仓）——决定 M0.4 是
  回归旧代码还是按规格重建对数。未答复。
- PyRosetta 下载账号（若安装通道要求认证）：pyrosetta.org 学术注册的
  用户名/密码，或组里 2026-09 已有环境的复用方式。未答复。
