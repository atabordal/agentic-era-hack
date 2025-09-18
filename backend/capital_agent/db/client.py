from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
import logging

from google.cloud import firestore
from google.oauth2 import service_account

logger = logging.getLogger(__name__)

_client: Optional[firestore.Client] = None


def get_db_client() -> firestore.Client:

    global _client
    if _client is not None:
        return _client

    cred_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not cred_path:
        raise RuntimeError(
            "GOOGLE_APPLICATION_CREDENTIALS is not defined in the environment (nor .env file)."
        )
    cred_file = Path(cred_path)
    if not cred_file.exists():
        raise FileNotFoundError(
            f"Credentials file does not exist: {cred_file.resolve()}"
        )

    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    if not project_id:
        raise RuntimeError(
            "GOOGLE_CLOUD_PROJECT is not defined in the environment (nor .env file)."
        )

    creds = service_account.Credentials.from_service_account_file(str(cred_file))
    _client = firestore.Client(project=project_id, credentials=creds)
    return _client

def get_firestore_client():
    """Initializes and returns a Firestore client."""
    try:
        db = get_db_client()
        if db is None:
            raise ValueError("Firestore client is not initialized.")
        return db
    except Exception as e:
        raise e

def get_customer_data(customer_id: str) -> dict:
    db = get_firestore_client()

    doc_ref = db.collection("customers").document(customer_id)
    doc = doc_ref.get()
    if not doc.exists:
        raise ValueError(f"Customer with ID {customer_id} does not exist.")
    return doc.to_dict()

def get_product_data(product_category: str) -> dict:
    db = get_firestore_client()

    doc_ref = db.collection("products").document(product_category)
    doc = doc_ref.get()
    if not doc.exists:
        return {}
    return doc.to_dict()