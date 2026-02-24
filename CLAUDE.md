# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This project creates a MongoDB database for transcript analysis. It loads event data (headlines, transcripts, and securities information) from JSON files into MongoDB collections.

## Commands

### Setup and Run

```bash
# Start MongoDB server
docker compose up -d

# Install dependencies and run scripts
uv run scripts/create_db.py      # Load data into MongoDB
uv run scripts/create_index.py   # Create search indexes
uv run scripts/create_index.py --show  # Show existing indexes

# Data retrieval
uv run scripts/get_event.py <event_id>              # Get headline & transcript
uv run scripts/get_event.py <event_id> --headline-only
uv run scripts/get_event.py <event_id> --transcript-only
uv run scripts/get_security.py <RIC>                # Search securities by RIC
```

### Verify Data

```bash
docker exec mongodb mongosh -u root -p password --quiet --eval '
db = db.getSiblingDB("lsegkd");
print("headlines:", db.headlines.countDocuments({}));
print("transcripts:", db.transcripts.countDocuments({}));
print("securities:", db.securities.countDocuments({}));
'
```

### Development

```bash
uv run ruff check .          # Lint
uv run ruff format .         # Format
uv run ty check              # Type check
```

## Architecture

### Data Flow

1. Raw JSON files are stored in `data/raw/{event_id}/` with three files per event:
   - `headline.json` - Event metadata (uses `EventHeadlineModel` from lsegkd)
   - `transcript.json` - Full transcript (uses `EventTranscript` from lsegkd)
   - `sector_and_code.json` - Security/sector data (uses local `SecurityModel`)

2. `create_db.py` loads these files and inserts into MongoDB collections:
   - `headlines` - Event headlines with organization info
   - `transcripts` - Full event transcripts
   - `securities` - GICS/NAICS codes and country data

3. `create_index.py` creates text search and filter indexes

4. Retrieval scripts:
   - `get_event.py` - Fetch headline/transcript by event_id
   - `get_security.py` - Search securities by RIC

### Key Dependencies

- `lsegkd` - Provides Pydantic models for headlines (`EventHeadlineModel`) and transcripts (`EventTranscript`)
- `pymongo` - MongoDB client
- `click` - CLI framework
- `loguru` - Logging

### Environment Variables

All MongoDB settings come from `.env` (copy from `.env.sample`):
- `MONGO_BIND_IP`, `MONGO_PORT` - Connection settings
- `MONGO_INITDB_ROOT_USERNAME`, `MONGO_INITDB_ROOT_PASSWORD` - Auth
- `MONGO_DB_NAME` - Database name (default: `lsegkd`)
- Collection names: `MONGO_COLLECTION_NAME_HEADLINES`, `MONGO_COLLECTION_NAME_TRANSCRIPTS`, `MONGO_COLLECTION_NAME_SECURITIES`
