
from datetime import datetime, timezone


def extract_features(event):
    if not isinstance(event, dict):
        return {
            "valid": False,
            "error": "Event must be a normalized JSON object"
        }

    timestamp = event.get("timestamp")
    event_name = event.get("event_name")
    event_source = event.get("event_source")

    if not isinstance(timestamp, str):
        return {"valid": False, "error": "Missing event timestamp"}

    if not isinstance(event_name, str) or not event_name.strip():
        return {"valid": False, "error": "Missing event name"}

    if not isinstance(event_source, str) or not event_source.strip():
        return {"valid": False, "error": "Missing event source"}

    try:
        parsed_time = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

        if parsed_time.tzinfo is None:
            return {
                "valid": False,
                "error": "Timestamp must include timezone information"
            }

        parsed_time = parsed_time.astimezone(timezone.utc)

    except ValueError:
        return {"valid": False, "error": "Invalid event timestamp"}

    identity = event.get("user_identity") or {}

    if not isinstance(identity, dict):
        return {"valid": False, "error": "Invalid user identity"}

    resources = event.get("resources", [])

    if not isinstance(resources, list):
        return {"valid": False, "error": "Invalid resources structure"}

    read_only = event.get("read_only")

    if not isinstance(read_only, bool):
        read_only = None

    error_code = event.get("error_code")

    return {
        "valid": True,
        "event_id": event.get("event_id"),
        "timestamp": parsed_time.isoformat(),
        "event_name": event_name,
        "event_source": event_source,
        "event_category": event.get("event_category"),
        "source_ip": event.get("source_ip"),
        "identity_type": identity.get("type"),
        "user_name": identity.get("user_name"),
        "account_id": identity.get("account_id"),
        "is_console_login": (
            event_name == "ConsoleLogin"
            and event_source == "signin.amazonaws.com"
        ),
        "is_iam_event": event_source == "iam.amazonaws.com",
        "is_failed_event": (
            isinstance(error_code, str) and bool(error_code.strip())
        ),
        "is_write_event": None if read_only is None else not read_only,
        "is_management_event": event.get("management_event"),
        "resource_count": len(resources),
        "has_source_ip": isinstance(event.get("source_ip"), str),
        "event_hour_utc": parsed_time.hour,
        "event_day_of_week_utc": parsed_time.weekday()
    }
