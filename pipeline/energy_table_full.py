"""M2 · PyRosetta 交互图 → 能量表分片（计划书 §4 M2，全链条最贵一步）。

职责
----
1. `AppendResidueRotamerSet` 注入 library 全部候选 → `pack_rotamers_setup`
   建交互图（IG）；
2. 逐残基读 one-body（`get_one_body_energy_for_node_state`）、逐边读
   two-body（`get_two_body_energy`），**按残基分片落盘**（common.save_shard，
   float64，行=res_i 候选/列=res_j 候选）；
3. **checkpoint**：manifest 记录每片 sha256 与状态，重启跳过已校验通过的片
   （进程可中断续跑；先小批实测定批次大小，耗时/内存曲线写进报告）；
4. 数值抽查：随机 20 条边二次打分回读对比，max|ΔE| < `common.AUDIT_TOL`
   (10⁻⁶ REU)（V1 门禁）；
5. 口径 A 预留：窗口冻结残基的跨边能量并入 E_self 的记账在 window_table
   实现，本模块只产全表分片。

输入 / 输出
-----------
in : `proteins/{key}/input/cleaned.pdb` + `proteins/{key}/library.json`
out: `proteins/{key}/shards/{i:03d}.npz` ×N + `manifest.json`
     + `proteins/{key}/reports/m2_table_stats.md`（边数/格数/最大边/最强
     冲突边/构建耗时与峰值内存曲线，psutil 采集）

验收
----
- 总格数 40–70 万（偏差大报告原因）；
- 分片 → 合并 → 再分片 roundtrip bit-exact；
- OOM 兜底（计划书 §6）：按残基子图分批打分再拼表 + 一致性抽查。

依赖 PyRosetta + psutil（WSL 环境）。`--audit` 子模式复跑 V1 抽查。
"""
from __future__ import annotations

import argparse

from pipeline.common import PROTEINS


def main(argv=None):
    ap = argparse.ArgumentParser(description="M2 · IG 打分 → 能量表分片（checkpoint）")
    ap.add_argument("--protein", required=True, choices=sorted(PROTEINS))
    ap.add_argument("--audit", action="store_true",
                    help="只复跑 V1 抽查（20 边二次打分 + roundtrip）")
    ap.add_argument("--batch", type=int, help="每次落盘的残基数（先小批实测再调）")
    args = ap.parse_args(argv)
    raise SystemExit(
        "M2 未实现：依赖 M1 产物 + PyRosetta（WSL 环境）。骨架规格见模块 "
        "docstring；checkpoint 分片 IO 已在 pipeline.common 备好并有测试。")


if __name__ == "__main__":
    main()
