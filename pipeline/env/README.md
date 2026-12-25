# pipeline/env/ —— PyRosetta 环境说明（M0.1）

## 路线（D9，2026-12-25）

- **macOS 本机**：conda（Miniforge）+ python 3.11 + PyRosetta（graylab 通道，
  osx-arm64 / osx-64 原生包）+ numpy/scipy/matplotlib/pytest/psutil。
- Windows 本机**装不了** PyRosetta（官方无 win wheel）——本仓 `.venv`
  （py3.14）继续专职 GUI/selftest，两个环境互不相干、互不混装。
- 一键搭建：`bash pipeline/env/setup_mac.sh`（无 conda 会先装 Miniforge；
  graylab 通道若要求认证，先 `export PYROSETTA_USERNAME=... PYROSETTA_PASSWORD=...`
  再跑；组里 2026-09 已有环境可直接复用）。

## Mac 接管后的第一批命令

```bash
git pull && bash pipeline/env/setup_mac.sh     # 环境（一次）
conda activate mtj-pyrosetta
python -m pytest pipeline/tests -q             # 8/8（无 PyRosetta 依赖部分）
python -c "import pyrosetta; pyrosetta.init(''); \
  print(pyrosetta.pose_from_pdb('proteins/t4l/input/3fa0.pdb').total_residue())"
# ↑ 应 ≈162（配体/水处理方式不同可能略有出入）
# 之后即可：python -m pipeline.structure_prep --protein t4l --clean
```

## 里程碑挂钩

M0.1 验收 = setup 脚本跑通 + 上面 import/pose 冒烟通过；跑通后把
`m0_environment.md`（Python/PyRosetta 版本、安装通道、耗时）写到本目录。
