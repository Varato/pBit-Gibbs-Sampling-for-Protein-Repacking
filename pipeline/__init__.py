"""蛋白无关侧链计算管线：Dunbrack 全池 → PyRosetta 能量表 → 窗口 ground
truth → Gibbs 参考采样器 → QUBO 编码 → 硬件交付。

布局与约定见 proteins/README.md、总纲见
T4L计算代码_项目计划书_codingagent_20261203.md 与
T4L实施方案_工程细化_20261203.md。

环境：PyRosetta 相关模块在 WSL+conda（py3.11/3.12）跑；common 与
structure_prep 的 preflight 无第三方依赖，本仓 .venv（3.14）也能跑。
"""
