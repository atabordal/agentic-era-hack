from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List
from dotenv import load_dotenv
import argparse

from ..db.client import get_db_client

# Config logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s:  %(message)s")
logger = logging.getLogger(__name__)

def repo_root() -> Path:
    # Repository root
    return Path(__file__).resolve().parents[2]

def package_dir() -> Path:
    # 'customer_service' directory
    return Path(__file__).resolve().parents[1]

def customers_dir() -> Path:
    # Customer files directory
    return package_dir() / "data" / "customers"

def upload_customer(file_path: Path) -> str:
    if not file_path.exists():
        raise FileNotFoundError(f"File does not exist: {file_path}")

    with file_path.open("r", encoding="utf-8") as f:
        customer: Dict[str, Any] = json.load(f)

    if not isinstance(customer, dict):
        raise ValueError(f"{file_path.name} file must contain a JSON object.")

    customer_id = customer.get("customer_id")
    if not customer_id:
        raise KeyError(f"{file_path.name} file does not contain 'customer_id'.")

    # Create Firestore client
    db = get_db_client()

    # Uploads doc to customer collection
    db.collection("customers").document(str(customer_id)).set(customer)

    return str(customer_id)

def upload_all_customers(directory: Path) -> List[str]:
    "Uploads all customers from the 'customer' folder"
    uploaded_ids: List[str] = []
    for json_file in sorted(directory.glob("*.json")):
        try:
            cid = upload_customer(json_file)
            logger.info("Uploaded: %s -> %s", json_file.name, cid)
            uploaded_ids.append(cid)
        except Exception as e:
            logger.error("Error uploading %s: %s", json_file.name, e)
    return uploaded_ids

def products_dir() -> Path:
    # Product directory
    return package_dir() / "data" / "products"

def upload_products(file_path: Path) -> str:
    if not file_path.exists():
        raise FileNotFoundError(f"File does not exist: {file_path}")

    with file_path.open("r", encoding="utf-8") as f:
        products: Dict[str, Any] = json.load(f)

    if not isinstance(products, dict):
        raise ValueError(f"{file_path.name} file must contain a JSON object.")

    # Create Firestore client
    db = get_db_client()

    doc_name = file_path.stem  
    db.collection("products").document(doc_name).set(products)

    return f"Products with ID '{doc_name}'."


def upload_all_products(directory: Path) -> List[str]:
    "Uploads all products from the 'products' folder"
    uploaded_ids: List[str] = []
    for json_file in sorted(directory.glob("*.json")):
        try:
            cid = upload_products(json_file)
            logger.info("Uploaded: %s -> %s", json_file.name, cid)
            uploaded_ids.append(cid)
        except Exception as e:
            logger.error("Error uploading %s: %s", json_file.name, e)
    return uploaded_ids

def main() -> None:
    load_dotenv(dotenv_path=repo_root() / ".env")

    parser = argparse.ArgumentParser(description="Uploads all JSONs to Firestore.")
    parser.add_argument(
        "-c",
        "--customers_dir",
        default=str(customers_dir()),
        help="Directory with JSON files of customers"
    )
    parser.add_argument(
        "-p",
        "--products_dir",
        default=str(products_dir()),
        help="Directory with JSON files of products"
    )
    args = parser.parse_args()

    customers_folder = Path(args.customers_dir)
    products_folder = Path(args.products_dir)

    if not customers_folder.exists() or not customers_folder.is_dir():
        logger.error("Customers directory does not exist or is not a directory: %s", customers_folder)
        raise SystemExit(1)
    
    logger.info("Uploading customers from: %s", customers_folder)
    uploaded = upload_all_customers(customers_folder)
    logger.info("Total uploaded: %d", len(uploaded))

    if not products_folder.exists() or not products_folder.is_dir():
        logger.error("Products directory does not exist or is not a directory: %s", products_folder)
        raise SystemExit(1)
    
    logger.info("Uploading products from: %s", products_folder)
    uploaded = upload_all_products(products_folder)
    logger.info("Total uploaded: %d", len(uploaded))

if __name__ == "__main__":
    main()
