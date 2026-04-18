# AI Crisis Intelligence for India

A hackathon starter project for detecting and alerting on crises from multilingual sources.

## Project Goals

- Ingest multilingual reports from social media, emergency calls, and news feeds.
- Detect crisis types such as floods, accidents, riots, and medical emergencies.
- Output real-time alerts, location mapping, priority ranking, and suggested response actions.

## Setup

1. Install Python 3.11+.
2. Run the setup script:
   - In PowerShell: `.\scripts\setup_env.ps1`
3. Start the API:
   - `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

## Usage

- Open the frontend in your browser at `http://127.0.0.1:8000`
- API docs: `http://127.0.0.1:8000/docs`
- `POST /alerts` to send a crisis report from the UI or API client.
- `GET /health` to verify the service.

## Ideas to Extend

- Add real ingestion from Twitter/X, WhatsApp, or simulated call logs.
- Use a stronger multilingual model for intent and entity extraction.
- Integrate map visualization and geocoding dashboards.
- Add persistence with Postgres or MongoDB.
