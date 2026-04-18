from langdetect import detect
from app.models import Location


CRISIS_KEYWORDS = {
    "flood": ["flood", "barish", "வெள்ளம்", "বন্দি", "overflow", "शहर में पानी"],
    "accident": ["accident", "ट्रैफिक", "விபத்து", "দুর্ঘটনা", "crash", "रेमापार्थ"],
    "riot": ["riot", "दंगा", "கூட்டம்", "বিক্ষোভ", "clash", "हिंसा"],
    "medical": ["heart attack", "दिल का दौरा", "மருத்துவ", "চিকিৎসা", "sick", "मेडिकल"],
}

LOCATION_HINTS = ["near", "at", "behind", "beside", "in", "around"]


def detect_language(text: str) -> str:
    try:
        return detect(text)
    except Exception:
        return "unknown"


def detect_crisis(text: str) -> tuple[str, float]:
    lower = text.lower()
    best_match = "medical"
    confidence = 0.5

    for crisis, keywords in CRISIS_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in lower:
                return crisis, 0.9

    return best_match, confidence


def get_location(text: str) -> Location:
    lower = text.lower()
    for hint in LOCATION_HINTS:
        if hint in lower:
            words = lower.split()
            if hint in words:
                idx = words.index(hint)
                nearby = words[idx + 1 : idx + 4]
                if nearby:
                    return Location(name=" ".join(nearby).strip(), latitude=None, longitude=None)
    return Location(name="unknown location", latitude=None, longitude=None)


def rank_priority(crisis_type: str, severity: str) -> int:
    base = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    return base.get(severity, 1)


def get_priority(text: str) -> int:
    crisis_type, _ = detect_crisis(text)
    severity = "critical" if crisis_type in {"flood", "riot"} else "high"
    return rank_priority(crisis_type, severity)
    suggestions = {
        "flood": "Alert local disaster response and evacuate vulnerable areas.",
        "accident": "Dispatch emergency medical teams and clear the road.",
        "riot": "Notify law enforcement and establish a secure perimeter.",
        "medical": "Send ambulance and provide first aid instructions immediately.",
    }
    return suggestions.get(crisis_type, "Monitor the situation and escalate if it worsens.")

def get_priority(text):
    text = text.lower()

    if any(w in text for w in ["death", "मौत", "riot", "flood", "earthquake"]):
        return "High"
    elif any(w in text for w in ["accident", "injured", "fire"]):
        return "Medium"
    else:
        return "Low"
    
def suggest_action(category):
    if category == "flood":
        return "Send rescue teams and evacuate area"
    elif category == "accident":
        return "Dispatch emergency services and ambulances"
    elif category == "riot":
        return "Deploy police and control situation"
    elif category == "medical":
        return "Send medical assistance immediately"
    else:
        return "Monitor situation"
    

def get_coordinates(location):
    mapping = {
        "Mumbai": (19.0760, 72.8777),
        "Delhi": (28.7041, 77.1025),
        "Kolkata": (22.5726, 88.3639),
        "Chennai": (13.0827, 80.2707),
        "Bangalore": (12.9716, 77.5946),
    }

    return mapping.get(location, (20.5937, 78.9629))  

def extract_location(text):
    text = text.lower()

    cities = {
        "mumbai": "Mumbai",
        "delhi": "Delhi",
        "kolkata": "Kolkata",
        "chennai": "Chennai",
        "bangalore": "Bangalore",
        "hyderabad": "Hyderabad",
        "pune": "Pune",
        "lucknow": "Lucknow"
    }

    for key in cities:
        if key in text:
            return cities[key]

    return "India"  # fallback