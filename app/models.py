from pydantic import BaseModel, Field
from typing import List, Optional
import pickle

model = pickle.load(open("app/model.pkl", "rb"))
vectorizer = pickle.load(open("app/vectorizer.pkl", "rb"))


class AlertRequest(BaseModel):
    source: str = Field(..., description="Origin of the report, e.g. social_media, emergency_call, news_feed")
    language: Optional[str] = Field(None, description="Language code if known")
    message: str = Field(..., description="Raw text of the report")
    location_hint: Optional[str] = Field(None, description="Location text or hint from the report")
    timestamp: Optional[str] = Field(None, description="ISO-8601 timestamp of the report")


class Location(BaseModel):
    name: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class AlertItem(BaseModel):
    crisis_type: str
    severity: str
    priority: int
    suggested_action: str
    confidence: float
    location: Location


class AlertResponse(BaseModel):
    summary: str
    alerts: List[AlertItem]
    raw_language: str
    detected_location: Optional[str] = None
