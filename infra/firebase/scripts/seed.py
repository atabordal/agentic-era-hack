import argparse
import json
import os
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any

from google.cloud import firestore  # type: ignore
from google.oauth2 import service_account  # type: ignore
from tqdm import tqdm  # type: ignore

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


def load_credentials(creds_path: str | None):
    if creds_path and os.path.isfile(creds_path):
        return service_account.Credentials.from_service_account_file(creds_path)
    return None


def discover_customer_files(root: Path) -> list[Path]:
    return sorted([p for p in root.glob('customer_*.json') if p.is_file()])


def make_document_id(payload: Dict[str, Any], filename: str) -> str:
    # Prefer explicit id in data; fallback to filename stem
    return str(payload.get('customer_id') or Path(filename).stem)


def main():
    parser = argparse.ArgumentParser(description="Seed Firestore with customers data")
    parser.add_argument("--project", required=True, help="GCP project id")
    parser.add_argument(
        "--credentials", required=False, default=None, help="Path to service account JSON"
    )
    parser.add_argument(
        "--data-root",
        required=False,
        default=str(Path(__file__).resolve().parents[3] / "backend" / "capital_agent" / "customers"),
        help="Directory containing customer_*.json files",
    )
    parser.add_argument(
        "--collection",
        required=False,
        default="customers",
        help="Target Firestore collection name",
    )
    args = parser.parse_args()

    credentials = load_credentials(args.credentials)
    if credentials is not None:
        client = firestore.Client(project=args.project, credentials=credentials)
    else:
        # Falls back to ADC (gcloud auth application-default login)
        client = firestore.Client(project=args.project)

    data_root = Path(args.data_root)
    if not data_root.exists():
        raise SystemExit(f"Data root not found: {data_root}")

    files = discover_customer_files(data_root)
    if not files:
        raise SystemExit(f"No customer_*.json files found under: {data_root}")

    batch = client.batch()
    ops_in_batch = 0
    now_iso = datetime.now(timezone.utc).isoformat()

    for fp in tqdm(files, desc="Seeding customers"):
        with fp.open("r", encoding="utf-8") as f:
            payload = json.load(f)

        doc_id = make_document_id(payload, fp.name)
        payload["source_file"] = fp.name
        payload["ingested_at"] = now_iso

        ref = client.collection(args.collection).document(doc_id)
        batch.set(ref, payload)
        ops_in_batch += 1

        # Firestore limits: commit reasonably sized batches
        if ops_in_batch >= 400:
            batch.commit()
            batch = client.batch()
            ops_in_batch = 0

    if ops_in_batch:
        batch.commit()

    print(f"Seeded {len(files)} documents into collection '{args.collection}' in project {args.project}.")


if __name__ == "__main__":
    main()


