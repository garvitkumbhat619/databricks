from app.models import AlertRequest, AlertResponse, AlertItem, Location, model, vectorizer
from app.utils import detect_crisis, get_location, rank_priority, suggest_action, detect_language, get_priority


def process_report(report: AlertRequest) -> AlertResponse:
    language = report.language or detect_language(report.message)
    crisis_type, confidence = detect_crisis(report.message)
    location = get_location(report.location_hint or report.message)
    severity = "critical" if crisis_type in {"flood", "riot"} else "high"
    priority = rank_priority(crisis_type, severity)
    suggested_action = suggest_action(crisis_type)

    alert = AlertItem(
        crisis_type=crisis_type,
        severity=severity,
        priority=priority,
        suggested_action=suggested_action,
        confidence=confidence,
        location=location,
    )

    summary = f"Detected {crisis_type} with priority {priority} in {location.name}."
    return AlertResponse(
        summary=summary,
        alerts=[alert],
        raw_language=language,
        detected_location=location.name,
    )


def process_news(text):
    vec = vectorizer.transform([text])
    category = model.predict(vec)[0]
    priority = get_priority(text)

    return {
        "text": text,
        "category": category,
        "priority": priority
    }