#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID=""
CREDENTIALS_PATH="../../backend/credentials/service-key.json"

while getopts "p:c:" opt; do
  case $opt in
    p) PROJECT_ID="$OPTARG" ;;
    c) CREDENTIALS_PATH="$OPTARG" ;;
  esac
done

if [[ -z "${PROJECT_ID}" ]]; then
  echo "Usage: $0 -p <project-id> [-c <service-account-json>]" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/.venv"

echo "==> Preparing Python venv for seeding"
python -m venv "${VENV_DIR}"
"${VENV_DIR}/bin/pip" install --upgrade pip >/dev/null
"${VENV_DIR}/bin/pip" install -r "${SCRIPT_DIR}/../requirements.txt"

echo "==> Seeding Firestore"
"${VENV_DIR}/bin/python" "${SCRIPT_DIR}/seed.py" --project "${PROJECT_ID}" --credentials "${CREDENTIALS_PATH}"

echo "==> Seeding complete"


