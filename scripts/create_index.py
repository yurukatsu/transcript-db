"""Create MongoDB indexes for search functionality."""

import os

import click
from dotenv import load_dotenv
from loguru import logger
from pymongo import MongoClient
from pymongo.errors import OperationFailure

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


def create_indexes(db_name: str = "lsegkd") -> None:
    """Create all required indexes."""
    client = get_mongo_client()
    db = client[db_name]

    transcripts = db[os.getenv("MONGO_COLLECTION_NAME_TRANSCRIPTS", "transcripts")]
    headlines = db[os.getenv("MONGO_COLLECTION_NAME_HEADLINES", "headlines")]
    securities = db[os.getenv("MONGO_COLLECTION_NAME_SECURITIES", "securities")]

    logger.info("Creating index...")

    # 1. event_id index on transcripts
    logger.info("\n[transcripts] Creating event_id index...")
    try:
        transcripts.create_index([("event_id", 1)], name="transcript_event_id")
        logger.info("Created: transcript_event_id")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: transcript_event_id (already exists)")
        else:
            raise

    # 2. Text Index on transcripts (for keyword search)
    logger.info("\n[transcripts] Creating text index...")
    try:
        transcripts.create_index(
            [
                ("transcript.episode.sections.turns.segments.text", "text"),
                ("notes", "text"),
            ],
            name="transcript_text_search",
            default_language="english",
            weights={
                "transcript.episode.sections.turns.segments.text": 10,
                "notes": 5,
            },
        )
        logger.info("Created: transcript_text_search")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: transcript_text_search (already exists)")
        else:
            raise

    # 3. EventId index on headlines
    print("\n[headlines] Creating EventId index...")
    try:
        headlines.create_index([("EventId", 1)], name="headline_event_id")
        print("  Created: headline_event_id")
    except OperationFailure as e:
        if "already exists" in str(e):
            print("  Skipped: headline_event_id (already exists)")
        else:
            raise

    # 4. Text Index on headlines (for event/company name search)
    logger.info("\n[headlines] Creating text index...")
    try:
        headlines.create_index(
            [
                ("Name", "text"),
                ("Organization.Name", "text"),
            ],
            name="headline_text_search",
            default_language="english",
            weights={
                "Name": 10,
                "Organization.Name": 5,
            },
        )
        logger.info("Created: headline_text_search")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.info("Skipped: headline_text_search (already exists)")
        else:
            raise

    # 3. Index on headlines for date filtering
    logger.info("\n[headlines] Creating date index...")
    try:
        headlines.create_index(
            [("Duration.EndDateTime", 1)],
            name="headline_end_datetime",
        )
        logger.info("Created: headline_end_datetime")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: headline_end_datetime (already exists)")
        else:
            raise

    # 4. Compound index on securities for filtering
    logger.info("\n[securities] Creating filter indexes...")
    try:
        securities.create_index(
            [
                ("GICS_SECTOR", 1),
                ("Country", 1),
            ],
            name="security_sector_country",
        )
        logger.info("Created: security_sector_country")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_sector_country (already exists)")
        else:
            raise

    try:
        securities.create_index([("Country", 1)], name="security_country")
        logger.info("Created: security_country")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_country (already exists)")
        else:
            raise

    # GICS hierarchy indexes
    try:
        securities.create_index(
            [("GICS_INDUSTRY_GROUP", 1)], name="security_gics_industry_group"
        )
        logger.info("Created: security_gics_industry_group")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_gics_industry_group (already exists)")
        else:
            raise

    try:
        securities.create_index([("GICS_INDUSTRY", 1)], name="security_gics_industry")
        logger.info("Created: security_gics_industry")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_gics_industry (already exists)")
        else:
            raise

    try:
        securities.create_index(
            [("GICS_SUB_INDUSTRY", 1)], name="security_gics_sub_industry"
        )
        logger.info("Created: security_gics_sub_industry")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_gics_sub_industry (already exists)")
        else:
            raise

    # NAICS hierarchy indexes
    try:
        securities.create_index([("NAICS_CODE_LARGE", 1)], name="security_naics_large")
        logger.info("Created: security_naics_large")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_naics_large (already exists)")
        else:
            raise

    try:
        securities.create_index([("NAICS_CODE_MID", 1)], name="security_naics_mid")
        logger.info("Created: security_naics_mid")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_naics_mid (already exists)")
        else:
            raise

    try:
        securities.create_index([("ID_NAICS_CODE", 1)], name="security_naics_code")
        logger.info("Created: security_naics_code")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_naics_code (already exists)")
        else:
            raise

    try:
        securities.create_index([("RIC", 1)], name="security_ric")
        logger.info("Created: security_ric")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_ric (already exists)")
        else:
            raise

    try:
        securities.create_index([("ISIN", 1)], name="security_isin")
        logger.info("Created: security_isin")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_isin (already exists)")
        else:
            raise

    try:
        securities.create_index([("bbgticker", 1)], name="security_bbgticker")
        logger.info("Created: security_bbgticker")
    except OperationFailure as e:
        if "already exists" in str(e):
            logger.warning("Skipped: security_bbgticker (already exists)")
        else:
            raise

    client.close()
    print("\nDone.")


def show_indexes(db_name: str = "lsegkd") -> None:
    """Display all indexes in the database."""
    client = get_mongo_client()
    db = client[db_name]

    for collection_name in ["transcripts", "headlines", "securities"]:
        collection = db[collection_name]
        print(f"\n[{collection_name}] Indexes:")
        for index in collection.list_indexes():
            name = index["name"]
            keys = dict(index["key"])
            print(f"  - {name}: {keys}")

    client.close()


@click.command()
@click.option("--show", is_flag=True, help="Show existing indexes")
def main(show: bool) -> None:
    """Manage MongoDB indexes."""
    if show:
        show_indexes()
    else:
        create_indexes()
        print("\n" + "=" * 50)
        show_indexes()


if __name__ == "__main__":
    main()
