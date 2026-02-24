import json
import os
from pathlib import Path

from loguru import logger
from lsegkd.api.services.street_events.methods._get_event_headlines import (
    EventHeadlineModel,
)
from lsegkd.xml.transcript import EventTranscript
from pydantic import BaseModel
from pymongo import MongoClient


class SecurityModel(BaseModel):
    """Securities data model for sector and code information."""

    Country: str | None = None
    RIC: str | None = None
    ISIN: str | None = None
    bbgticker: str | None = None
    GICS_SECTOR: str | None = None
    GICS_INDUSTRY_GROUP: str | None = None
    GICS_INDUSTRY: str | None = None
    GICS_SUB_INDUSTRY: str | None = None
    NAICS_CODE_LARGE: str | None = None
    NAICS_CODE_MID: str | None = None
    ID_NAICS_CODE: str | None = None
    RetailSalesFlag: str | None = None
    USISMFlag: str | None = None
    RetailSalesGICSFlag: str | None = None
    ManuNonManuGICSFlag: str | None = None
    COUNTRY_ISO: str | None = None
    BB_COUNTRY_CODE: str | None = None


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


def load_and_insert_data(data_dir: Path, db_name: str = "lsegkd") -> dict[str, int]:
    """Load data from raw directory and insert into MongoDB.

    Args:
        data_dir: Path to the data/raw directory
        db_name: Name of the MongoDB database

    Returns:
        Dictionary with counts of inserted documents per collection
    """
    client = get_mongo_client()
    db = client[db_name]

    headlines_col = db[os.getenv("MONGO_COLLECTION_NAME_HEADLINES", "headlines")]
    transcripts_col = db[os.getenv("MONGO_COLLECTION_NAME_TRANSCRIPTS", "transcripts")]
    securities_col = db[os.getenv("MONGO_COLLECTION_NAME_SECURITIES", "securities")]

    counts = {"headlines": 0, "transcripts": 0, "securities": 0}
    errors = {"headlines": 0, "transcripts": 0, "securities": 0}

    event_dirs = [d for d in data_dir.iterdir() if d.is_dir()]
    total = len(event_dirs)

    logger.info(f"Found {total} event directories")

    for i, event_dir in enumerate(event_dirs, 1):
        event_id = event_dir.name

        if i % 50 == 0 or i == total:
            logger.info(f"Processing {i}/{total}: {event_id}")

        # Load headline
        headline_path = event_dir / "headline.json"
        if headline_path.exists():
            try:
                with headline_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                headline = EventHeadlineModel.model_validate(data)
                doc = headline.model_dump(by_alias=True, mode="json")
                doc["_id"] = event_id
                headlines_col.replace_one({"_id": event_id}, doc, upsert=True)
                counts["headlines"] += 1
            except Exception as e:
                errors["headlines"] += 1
                logger.error(f"Error loading headline for {event_id}: {e}")

        # Load transcript
        transcript_path = event_dir / "transcript.json"
        if transcript_path.exists():
            try:
                with transcript_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                transcript = EventTranscript.model_validate(data)
                doc = transcript.model_dump(by_alias=True, mode="json")
                doc["_id"] = event_id
                transcripts_col.replace_one({"_id": event_id}, doc, upsert=True)
                counts["transcripts"] += 1
            except Exception as e:
                errors["transcripts"] += 1
                logger.error(f"Error loading transcript for {event_id}: {e}")

        # Load security/sector data
        security_path = event_dir / "sector_and_code.json"
        if security_path.exists():
            try:
                with security_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                security = SecurityModel.model_validate(data)
                doc = security.model_dump(by_alias=True, mode="json")
                doc["_id"] = event_id
                securities_col.replace_one({"_id": event_id}, doc, upsert=True)
                counts["securities"] += 1
            except Exception as e:
                errors["securities"] += 1
                logger.error(f"  Error loading security for {event_id}: {e}")

    client.close()

    logger.info(
        f"Headlines: {counts['headlines']} inserted, {errors['headlines']} errors"
    )
    logger.info(
        f"Transcripts: {counts['transcripts']} inserted, {errors['transcripts']} errors"
    )
    logger.info(
        f"Securities: {counts['securities']} inserted, {errors['securities']} errors"
    )

    return counts


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()

    data_dir = Path(__file__).parent.parent / "data" / "raw"
    if not data_dir.exists():
        logger.warning(f"Data directory not found: {data_dir}")
        exit(1)

    load_and_insert_data(data_dir)
