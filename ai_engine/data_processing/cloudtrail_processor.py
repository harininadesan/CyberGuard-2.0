import json
from pathlib import Path
from datetime import datetime, timezone
from ipaddress import ip_address


REQUIRED_FIELDS = ["eventTime", "eventName", "eventSource"]


def normalize_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        return None

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.astimezone(timezone.utc).isoformat()
    except ValueError:
        return None


def validate_ip(value):
    if not isinstance(value, str):
        return None

    try:
        return str(ip_address(value))
    except ValueError:
        return None


def process_event(event):
    if not isinstance(event, dict):
        return {"valid": False, "error": "Event must be a JSON object"}

    missing_fields = [
        field for field in REQUIRED_FIELDS
        if not isinstance(event.get(field), str) or not event[field].strip()
    ]

    if missing_fields:
        return {
            "valid": False,
            "error": "Missing or invalid required fields",
            "missing_fields": missing_fields
        }

    timestamp = normalize_timestamp(event["eventTime"])

    if timestamp is None:
        return {"valid": False, "error": "Invalid event timestamp"}

    identity = event.get("userIdentity", {})

    if identity is None:
        identity = {}

    if not isinstance(identity, dict):
        return {"valid": False, "error": "Invalid user identity structure"}

    source_ip = event.get("sourceIPAddress")
    warnings = []

    if source_ip is not None and validate_ip(source_ip) is None:
        warnings.append("Invalid source IP address")

    resources = event.get("resources", [])

    if not isinstance(resources, list):
        resources = []
        warnings.append("Invalid resources structure")

    else:
        valid_resources = []

        for resource in resources:
            if isinstance(resource, dict):
                valid_resources.append({
                    "resource_type": resource.get("resourceType")
                    if isinstance(resource.get("resourceType"), str) else None,
                    "resource_name": resource.get("resourceName")
                    if isinstance(resource.get("resourceName"), str) else None
                })
            else:
                warnings.append("Invalid resource entry")

        resources = valid_resources
    return {
    "valid": True,
    "event_id": event.get("eventID") if isinstance(event.get("eventID"), str) else None,
    "timestamp": timestamp,
    "event_name": event["eventName"],
    "event_source": event["eventSource"],
    "aws_region": event.get("awsRegion") if isinstance(event.get("awsRegion"), str) else None,
    "source_ip": validate_ip(source_ip),
    "user_identity": {
        "type": identity.get("type") if isinstance(identity.get("type"), str) else None,
        "user_name": identity.get("userName") if isinstance(identity.get("userName"), str) else None,
        "account_id": identity.get("accountId") if isinstance(identity.get("accountId"), str) else None
    },
    "user_agent": event.get("userAgent") if isinstance(event.get("userAgent"), str) else None,
    "event_category": event.get("eventCategory") if isinstance(event.get("eventCategory"), str) else None,
    "error_code": event.get("errorCode") if isinstance(event.get("errorCode"), str) else None,
    "error_message": event.get("errorMessage") if isinstance(event.get("errorMessage"), str) else None,
    "read_only": event.get("readOnly") if isinstance(event.get("readOnly"), bool) else None,
    "management_event": event.get("managementEvent") if isinstance(event.get("managementEvent"), bool) else None,
    "recipient_account_id": event.get("recipientAccountId") if isinstance(event.get("recipientAccountId"), str) else None,
    "resources": resources,
    "warnings": warnings
}



def process_cloudtrail_data(data):
    if not isinstance(data, dict):
        return {
            "valid": False,
            "error": "CloudTrail data must be a JSON object",
            "events": []
        }

    records = data.get("Records")

    if records is None:
        records = [data]

    if not isinstance(records, list):
        return {
            "valid": False,
            "error": "Records must be a list",
            "events": []
        }

    results = [process_event(record) for record in records]

    return {
        "valid": True,
        "total_events": len(results),
        "valid_events": sum(result["valid"] for result in results),
        "invalid_events": sum(not result["valid"] for result in results),
        "events": results
    }

def process_cloudtrail_file(file_path):
    path = Path(file_path)

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {
            "valid": False,
            "error": "CloudTrail file not found",
            "events": []
        }
    except json.JSONDecodeError:
        return {
            "valid": False,
            "error": "Invalid JSON file",
            "events": []
        }
    except OSError:
        return {
            "valid": False,
            "error": "Unable to read CloudTrail file",
            "events": []
        }

    return process_cloudtrail_data(data)
