#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID=""
REGION="us-central1"
CREDENTIALS_PATH="../../backend/credentials/service-key.json"

while getopts "p:r:c:" opt; do
  case $opt in
    p) PROJECT_ID="$OPTARG" ;;
    r) REGION="$OPTARG" ;;
    c) CREDENTIALS_PATH="$OPTARG" ;;
  esac
done

if [[ -z "${PROJECT_ID}" ]]; then
  echo "Usage: $0 -p <project-id> [-r <region>] [-c <service-account-json>]" >&2
  exit 1
fi

echo "==> Using project: ${PROJECT_ID}"
if [[ ! -f "${CREDENTIALS_PATH}" ]]; then
  echo "WARN: Service account key not found at ${CREDENTIALS_PATH}. Seeding will rely on gcloud auth."
fi

echo "==> Ensuring gcloud is authenticated and project is set"
gcloud config set project "${PROJECT_ID}" >/dev/null

echo "==> Enabling required APIs"
gcloud services enable firestore.googleapis.com firebaserules.googleapis.com firebase.googleapis.com --project "${PROJECT_ID}" >/dev/null

echo "==> Adding Firebase to project (idempotent)"
firebase projects:addfirebase "${PROJECT_ID}" --non-interactive >/dev/null || true

echo "==> Creating default Firestore database if missing"
if ! gcloud firestore databases describe --project "${PROJECT_ID}" --database="(default)" >/dev/null 2>&1; then
  gcloud firestore databases create --region="${REGION}" --project "${PROJECT_ID}" --quiet >/dev/null || true
fi

echo "==> Writing .firebaserc"
cat > "$(dirname "$0")/../../.firebaserc" <<EOF
{
  "projects": {
    "default": "${PROJECT_ID}"
  }
}
EOF

echo "==> Firebase setup complete"


