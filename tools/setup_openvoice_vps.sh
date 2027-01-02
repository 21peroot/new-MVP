#!/usr/bin/env bash
set -Eeuo pipefail

# OpenVoice V2 setup + personal voice-profile extraction for Ubuntu/Debian VPS.
# Run from the new-MVP repository root:
#   bash tools/setup_openvoice_vps.sh /absolute/path/to/user_reference.wav
#
# Optional environment:
#   PYTHON_BIN=python3.9  DEVICE=cpu|cuda|auto
#
# The reference recording and generated embedding stay on this VPS. They are
# not committed or uploaded by this script.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REFERENCE="${1:-}"
PYTHON_BIN="${PYTHON_BIN:-python3.9}"
DEVICE="${DEVICE:-auto}"
DEPS_DIR="${ROOT}/.deps"
OPENVOICE_DIR="${DEPS_DIR}/OpenVoice"
VENV_DIR="${ROOT}/.venv-openvoice"
CHECKPOINT_ZIP="${DEPS_DIR}/checkpoints_v2_0417.zip"

if [[ -z "${REFERENCE}" ]]; then
  echo "Usage: bash tools/setup_openvoice_vps.sh /path/to/reference.wav" >&2
  exit 2
fi
if [[ ! -f "${REFERENCE}" ]]; then
  echo "Reference audio not found: ${REFERENCE}" >&2
  exit 2
fi
if [[ "${DEVICE}" != "auto" && "${DEVICE}" != "cpu" && "${DEVICE}" != "cuda" ]]; then
  echo "DEVICE must be auto, cpu, or cuda" >&2
  exit 2
fi

mkdir -p "${DEPS_DIR}" "${ROOT}/storage"
if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
  echo "Python 3.9 is required (missing: ${PYTHON_BIN}). Install Python 3.9 and rerun." >&2
  exit 1
fi
if ! command -v git >/dev/null 2>&1 || ! command -v curl >/dev/null 2>&1 || ! command -v unzip >/dev/null 2>&1; then
  echo "Missing system tools. Install git, curl, and unzip, then rerun." >&2
  exit 1
fi

if [[ ! -d "${OPENVOICE_DIR}/.git" ]]; then
  git clone --depth 1 https://github.com/myshell-ai/OpenVoice.git "${OPENVOICE_DIR}"
else
  git -C "${OPENVOICE_DIR}" pull --ff-only
fi

if [[ ! -d "${VENV_DIR}" ]]; then
  "${PYTHON_BIN}" -m venv "${VENV_DIR}"
fi
# shellcheck disable=SC1091
source "${VENV_DIR}/bin/activate"
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e "${OPENVOICE_DIR}"

if [[ ! -s "${CHECKPOINT_ZIP}" ]]; then
  curl -fL --retry 3 --retry-delay 2 \
    "https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip" \
    -o "${CHECKPOINT_ZIP}"
fi
mkdir -p "${ROOT}/checkpoints_v2"
if [[ ! -s "${ROOT}/checkpoints_v2/converter/config.json" || ! -s "${ROOT}/checkpoints_v2/converter/checkpoint.pth" ]]; then
  unzip -oq "${CHECKPOINT_ZIP}" -d "${ROOT}"
fi

if [[ ! -s "${ROOT}/checkpoints_v2/converter/config.json" || ! -s "${ROOT}/checkpoints_v2/converter/checkpoint.pth" ]]; then
  echo "Checkpoint extraction did not produce checkpoints_v2/converter/{config.json,checkpoint.pth}." >&2
  echo "Inspect the extracted archive layout before retrying." >&2
  exit 1
fi

PROFILE="${ROOT}/storage/user_voice_embedding.pth"
python "${ROOT}/tools/openvoice_indonesian_poc.py" \
  --reference "${REFERENCE}" \
  --profile-output "${PROFILE}" \
  --profile-only \
  --device "${DEVICE}"

echo
echo "SUCCESS: speaker profile created at ${PROFILE}"
echo "Keep this file private. Next step: provide an Indonesian TTS WAV as --source to test conversion."
