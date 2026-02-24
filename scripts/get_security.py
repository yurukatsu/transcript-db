"""Retrieve security data by RIC."""

import json
import os

import click
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()


def get_mongo_client() -> MongoClient:
    """Create MongoDB client from environment variables."""
    host = os.getenv("MONGO_BIND_IP", "localhost")
    port = int(os.getenv("MONGO_PORT", "27017"))
    username = os.getenv("MONGO_INITDB_ROOT_USERNAME", "root")
    password = os.getenv("MONGO_INITDB_ROOT_PASSWORD", "password")

    return MongoClient(
        host=host,
        port=port,
        username=username,
        password=password,
    )


def get_security_by_ric(ric: str, db_name: str = "lsegkd") -> list[dict]:
    """Retrieve securities for the given RIC.

    Args:
        ric: The RIC to look up
        db_name: Name of the MongoDB database

    Returns:
        List of matching security documents
    """
    client = get_mongo_client()
    db = client[db_name]

    securities_col = db[os.getenv("MONGO_COLLECTION_NAME_SECURITIES", "securities")]
    results = list(securities_col.find({"RIC": ric}))

    client.close()

    return results


@click.command()
@click.argument("ric")
def main(ric: str) -> None:
    """Search securities by RIC."""
    results = get_security_by_ric(ric)

    if not results:
        print(f"No securities found for RIC: {ric}")
    else:
        print(f"Found {len(results)} security(ies) for RIC: {ric}")
        print(json.dumps(results, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
