"""Retrieve headline and transcript for a specific event_id."""

import json
import os

import click
from dotenv import load_dotenv
from lsegkd.api.services.street_events.methods._get_event_headlines import (
    EventHeadlineModel,
)
from lsegkd.xml.transcript import EventTranscript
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


def get_event(event_id: str, db_name: str = "lsegkd") -> dict:
    """Retrieve headline and transcript for the given event_id.

    Args:
        event_id: The event ID to look up
        db_name: Name of the MongoDB database

    Returns:
        Dictionary with headline and transcript data
    """
    client = get_mongo_client()
    db = client[db_name]

    headlines_col = db[os.getenv("MONGO_COLLECTION_NAME_HEADLINES", "headlines")]
    transcripts_col = db[os.getenv("MONGO_COLLECTION_NAME_TRANSCRIPTS", "transcripts")]

    headline = headlines_col.find_one({"EventId": int(event_id)})
    transcript = transcripts_col.find_one({"event_id": event_id})

    client.close()

    return {
        "event_id": event_id,
        "headline": EventHeadlineModel.model_validate(headline),
        "transcript": EventTranscript.model_validate(transcript),
    }


@click.command()
@click.argument("event_id")
@click.option("--headline-only", is_flag=True, help="Only show headline")
@click.option("--transcript-only", is_flag=True, help="Only show transcript")
def main(event_id: str, headline_only: bool, transcript_only: bool) -> None:
    """Get event data by event_id."""
    result = get_event(event_id)

    if headline_only:
        output = result["headline"]
    elif transcript_only:
        output = result["transcript"]
    else:
        output = result

    if output is None:
        print(f"No data found for event_id: {event_id}")
    else:
        print(json.dumps(output, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
