
from ai_engine.detection.feature_extractor import extract_features


def sample_event():
    return {
        "valid": True,
        "event_id": "sample-001",
        "timestamp": "2026-12-16T10:30:00+00:00",
        "event_name": "ConsoleLogin",
        "event_source": "signin.amazonaws.com",
        "event_category": "Management",
        "source_ip": "192.0.2.10",
        "user_identity": {
            "type": "IAMUser",
            "user_name": "test-user",
            "account_id": "123456789012"
        },
        "error_code": None,
        "read_only": False,
        "management_event": True,
        "resources": []
    }


def test_extract_console_login_features():
    result = extract_features(sample_event())

    assert result["valid"] is True
    assert result["is_console_login"] is True
    assert result["event_hour_utc"] == 10


def test_extract_iam_event():
    event = sample_event()
    event["event_name"] = "CreateUser"
    event["event_source"] = "iam.amazonaws.com"

    result = extract_features(event)

    assert result["is_iam_event"] is True


def test_extract_failed_event():
    event = sample_event()
    event["error_code"] = "AccessDenied"

    result = extract_features(event)

    assert result["is_failed_event"] is True


def test_extract_write_event():
    result = extract_features(sample_event())

    assert result["is_write_event"] is True


def test_extract_unknown_read_only():
    event = sample_event()
    event["read_only"] = None

    result = extract_features(event)

    assert result["is_write_event"] is None


def test_extract_timestamp_features():
    result = extract_features(sample_event())

    assert result["event_hour_utc"] == 10
    assert result["event_day_of_week_utc"] == 2


def test_invalid_timestamp():
    event = sample_event()
    event["timestamp"] = "invalid"

    result = extract_features(event)

    assert result["valid"] is False


def test_missing_event_name():
    event = sample_event()
    event["event_name"] = ""

    result = extract_features(event)

    assert result["valid"] is False
