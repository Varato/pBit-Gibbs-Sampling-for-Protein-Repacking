#!/usr/bin/env bash
# M0.1 · PyRosetta 环境一键搭建（macOS 本机，D9 路线；2026-12-25）
# 用法： bash pipeline/env/setup_mac.sh
#   认证（graylab 通道要求时）：
#     export PYROSETTA_USERNAME=<pyrosetta.org 学术账号>
#     export PYROSETTA_PASSWORD=<密码>
#   组里 2026-09 跑 1L2Y 全池的环境若还在，可直接复用，跳过本脚本。
set -euo pipefail

ENV_NAME="mtj-pyrosetta"
PY_VER="3.11"          # PyRosetta 支持矩阵内的稳妥版本（勿用 3.13+）

# 1) conda（Miniforge：Apple Silicon 友好，无 Anaconda 商业条款问题）
if command -v conda >/dev/null 2>&1; then
  CONDA_BIN="$(command -v conda)"
else
  echo "[setup] 未检出 conda → 安装 Miniforge3 到 ~/miniforge3"
  case "$(uname -m)" in
    arm64) MF="Miniforge3-MacOSX-arm64.sh" ;;
    *)     MF="Miniforge3-MacOSX-x86_64.sh" ;;
  esac
  curl -L --fail -o /tmp/miniforge.sh \
    "https://github.com/conda-forge/miniforge/releases/latest/download/$MF"
  bash /tmp/miniforge.sh -b -p "$HOME/miniforge3"
  CONDA_BIN="$HOME/miniforge3/bin/conda"
fi
BASE="$("$CONDA_BIN" info --base)"
ENV_PREFIX="$BASE/envs/$ENV_NAME"

# 2) 环境本体
"$CONDA_BIN" create -y -n "$ENV_NAME" "python=$PY_VER"

# 3) 管线依赖（PyRosetta 侧完整集合；与仓根 requirements.txt 分离）
"$ENV_PREFIX/bin/pip" install numpy scipy matplotlib pytest psutil

# 4) PyRosetta：graylab 通道（有账号则带认证重试）
CHANNEL="https://conda.graylab.jhu.edu"
if [[ -n "${PYROSETTA_USERNAME:-}" ]]; then
  CHANNEL="https://${PYROSETTA_USERNAME}:${PYROSETTA_PASSWORD}@conda.graylab.jhu.edu"
fi
if ! "$CONDA_BIN" install -y -p "$ENV_PREFIX" -c "$CHANNEL" pyrosetta; then
  echo "[setup] conda 通道失败（大概率通道要认证）。" >&2
  echo "  解法 1：export PYROSETTA_USERNAME=... PYROSETTA_PASSWORD=... 后重跑本脚本" >&2
  echo "  解法 2：conda activate $ENV_NAME && pip install pyrosetta-installer && python -m pyrosetta_installer" >&2
  exit 1
fi

# 5) 冒烟：import + 版本 + 读 3FA0（应 ≈162 残基；配体/水处理不同可能略有出入）
"$ENV_PREFIX/bin/python" - <<'PY'
import pyrosetta
print("PyRosetta", pyrosetta.__version__)
pyrosetta.init("")
pose = pyrosetta.pose_from_pdb("proteins/t4l/input/3fa0.pdb")
print("3FA0 total_residue =", pose.total_residue())
PY

echo "[setup] 环境就绪：$ENV_PREFIX"
echo "        用法：conda activate $ENV_NAME && python -m pipeline.<模块> --protein t4l"
