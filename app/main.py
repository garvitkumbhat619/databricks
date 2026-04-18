from pathlib import Path
import random
import asyncio
import csv
import asyncio
from app.utils import extract_location, get_coordinates
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.models import AlertRequest, AlertResponse
from app.pipeline import process_report, process_news

app = FastAPI(
    title="AI Crisis Intelligence",
    description="Multilingual crisis alerting for floods, accidents, riots, and emergencies.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")

alerts = []

sample_data = [
    "Flood in Mumbai due to heavy rain",
    "Major accident reported in Delhi",
    "Riot situation in Kolkata",
    "Medical emergency in Chennai",
]


def analyze_text(text: str) -> tuple[str, str, str]:
    text_lower = text.lower()

    if "flood" in text_lower:
        return "Flood", "Mumbai", "High"
    elif "accident" in text_lower:
        return "Accident", "Delhi", "Medium"
    elif "riot" in text_lower:
        return "Riot", "Kolkata", "High"
    elif "medical" in text_lower:
        return "Medical", "Chennai", "High"
    return "Unknown", "Unknown", "Low"


async def generate_alerts() -> None:
    while True:
        text = random.choice(sample_data)
        crisis, location, priority = analyze_text(text)

        alert = {
            "text": text,
            "crisis_type": crisis,
            "location": location,
            "priority": priority,
        }

        alerts.insert(0, alert)
        if len(alerts) > 10:
            alerts.pop()

        await asyncio.sleep(5)


@app.on_event("startup")
async def startup_event() -> None:
    asyncio.create_task(generate_alerts())
    asyncio.create_task(stream_dataset_news())


def load_news_from_csvs() -> List[str]:
    news_list = []
    data_dir = Path(__file__).resolve().parent.parent / "data" / "dataset"
    csv_files = [
        "BBCHindi.csv",
        "DainikBhaskar.csv",
        "JagranNews.csv",
        "Live_Hindustan.csv",
        "NavbharatTimes.csv",
    ]
    for csv_file in csv_files:
        file_path = data_dir / csv_file
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if "text" in row and row["text"].strip():
                        news_list.append(row["text"].strip())
    return news_list


news_items = load_news_from_csvs()


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (static_dir / "index.html").read_text(encoding="utf-8")


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "AI Crisis Intelligence"}


@app.get("/alerts")
def get_alerts() -> list[dict]:
    return alerts


@app.get("/news")
def get_news() -> List[str]:
    return news_items


@app.post("/alerts", response_model=AlertResponse)
def create_alert(alert: AlertRequest) -> AlertResponse:
    response = process_report(alert)
    alerts.insert(0, {
        "text": alert.message,
        "crisis_type": response.alerts[0].crisis_type,
        "location": response.alerts[0].location.name,
        "priority": response.alerts[0].severity,
    })
    if len(alerts) > 20:
        alerts.pop()
    return response

from pydantic import BaseModel

class PredictRequest(BaseModel):
    text: str


@app.post("/predict")
def predict_news(req: PredictRequest):
    result = process_news(req.text)
    return result



async def stream_dataset_news():
    global news_items, alerts

    index = 0

    while True:
        if not news_items:
            await asyncio.sleep(5)
            continue

        text = news_items[index % len(news_items)]
        index += 1

        try:
            result = process_news(text)

            # 🔥 NEW: extract real location
            location = extract_location(text)
            coords = get_coordinates(location)

            alert = {
                "text": text,
                "crisis_type": result["category"],
                "location": location,
                "priority": result["priority"],
                "coords": coords,   # 🔥 needed for map
            }

            # 🔥 Insert based on priority
            if result["priority"] == "High":
                alerts.insert(0, alert)
            elif result["priority"] == "Medium":
                alerts.insert(len(alerts)//2, alert)
            else:
                alerts.append(alert)

            # 🔥 Limit size
            if len(alerts) > 30:
                alerts.pop()

        except Exception as e:
            print("Error processing news:", e)

        await asyncio.sleep(3)