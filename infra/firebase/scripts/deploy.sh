#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID=""
while getopts "p:" opt; do
  case $opt in
    p) PROJECT_ID="$OPTARG" ;;
  esac
done

if [[ -z "${PROJECT_ID}" ]]; then
  echo "Usage: $0 -p <project-id>" >&2
  exit 1
fi

echo "==> Deploying Firestore rules and indexes to ${PROJECT_ID}"
firebase deploy --only firestore --project "${PROJECT_ID}" --non-interactive
echo "==> Deploy complete"


