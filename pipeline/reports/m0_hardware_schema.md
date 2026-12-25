# M0.2 · 硬件交付 JSON schema（基准 = 本仓 data/ 金样例）

日期：2026-12-03
基准来源：`data/energy_table.json` / `data/library_chis.json` /
`data/native_chis.json` / `data/gibbs_ref.json`——**这四件就是万老师组
1L2Y 对接实际跑通的文件**（v1 截断池口径），因此 schema 以它们为准；
待硬件组确认的扩展点在 §4（确认前照此交付，标注"待确认"，不阻塞）。

校验工具：`pipeline.common.validate_energy_table_json / validate_library_json`
（金样例回归在 `pipeline/tests/test_common.py::test_v1_golden_samples_pass`，
篡改维度/字段/重复边均会被抓住）。

## 1. energy_table.json（问题实例本体）

| 字段 | 类型 | 语义 |
|---|---|---|
| `scorefxn` | str | 打分函数名，`"ref2015"` |
| `convention` | str | 口径说明字符串：E 求和式、单位 REU、质子子态 min-merge、rotamer 顺序与 library 对齐 |
| `nodes` | list | 决策残基有序表（顺序 = 库/表/引用共用） |
| `nodes[].res` | str | 残基键 = 一字母 + pdbnum，如 `"N1"`、`"R16"` |
| `nodes[].pdbnum` | int | PDB 残基编号 |
| `nodes[].E_self` | float[K_i] | 单体能量向量（含 fa_dun，故 Dunbrack 先验已在内；口径 A 场景并入冻结残基跨边能量） |
| `edges` | list | 相互作用边，**每条只存一次** |
| `edges[].res_i` / `res_j` | str | 端点残基键 |
| `edges[].i` / `j` | int | 端点 pdbnum（冗余字段，加载时可校验） |
| `edges[].type` | str | 建边来源标记（v1 实测两种）：`"sequence-adj"` 序列相邻（1L2Y 9 条）/ `"spatial-only"` 空间接触（44 条）；**不参与能量求和**，T4L 沿用 |
| `edges[].E_int` | float[K_i][K_j] | 嵌套列表；**行 = res_i 候选，列 = res_j 候选**（依据 `engine.cond` 的 `M[:, state[j]]` 用法反推；若硬件侧转置约定不同请指出，交付前可整体转置） |

## 2. library_chis.json（候选池）

| 字段 | 类型 | 语义 |
|---|---|---|
| `residues[].pdbnum / aa3 / aa1` | int / str / str | 编号与氨基酸（表/库共用键 = aa1+pdbnum） |
| `phi / psi` | float | 主链二面角（Dunbrack 查询键；**主链固定**，仅作元数据） |
| `nchi_heavy / nchi_proton` | int / int | 重原子 χ 数 / 已合并的质子 χ 数 |
| `n_rotamers` | int | 候选数 K_i（= len(rotamer_chis)，交付前校验） |
| `rotamer_chis` | float[K_i][nchi] | 各候选 χ 均值向量（°）；行序与 E_self/E_int 维度一致 |

## 3. native_chis.json / gibbs_ref.json（参照件，1L2Y 有、T4L 对应物待定）

- `native_chis.json`：`{"residues": {"N1": [χ…], …}}`——实验构象 χ（dict，
  键 = 残基键）。T4L 用 3FA0 的 WT 构象同理生成。
- `gibbs_ref.json`：`{convention, gmec_E, gmec_combo[K], marginal:[{res,
  P_post[K]}]}`——参考采样器成绩单（GMEC 能量/组合 + kT 档 marginal）。
  T4L 对应 `reference_run.json` 的子集导出，字段保持同名。

## 4. T4L 扩展提案（待硬件组确认——M0.0 第 3 项）

1. `library_chis.json` 残基增**可选**字段 `prior: float[K]`（canonical
   概率降序编号；不进能量，纯元数据——fa_dun 已含，决策 D3）；
2. 窗口版 energy_table 增附加块
   `"window": {"residues": [...], "frozen_ref": "<GMEC 标识>", "convention_A": true}`；
3. T4L 全表为 ~50–100 MB 文本：确认整文件加载可行，还是需要分块通道
   （我们内部有 npz 分片 + manifest，可按需出二进制/分块版本）；
4. `edges[].type` 的取值集合在 T4L 会保持上述两种（若 T4L 建边规则产生
   新类别，先确认再启用）。

## 5. 交付纪律

- 一切 JSON 由 `pipeline/deliver.py` 从 npz 分片（单一真相源）生成，
  出门必过 `validate_*`；数字带口径标签（池版本/scorefxn/kT）。
- 1L2Y 时代四坑（基准对不上/能耗口径/未收敛/剔除失败样本）的预防规则
  写进 M6 的硬件验收清单。
