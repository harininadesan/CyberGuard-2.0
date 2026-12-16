
import pytest

from ai_engine.correlation.event_correlator import correlate_events


def sample_event(event_id, minute, user="test-user", ip="192.0.2.10"):
    return {
        "valid": True,
        "event_id": event_id,
        "timestamp": f"2026-12-16T10:{minute:02d}:00+00:00",
        "event_name": "ConsoleLogin",
        "source_ip": ip,
        "account_id": "123456789012",
        "user_name": user
    }


def test_correlate_events_with_same_user():
    events = [
        sample_event("event-1", 0),
        sample_event("event-2", 5)
    ]

    findings = [{
        "event_id": "event-1",
        "rule_id": "failed_console_login"
    }]

    result = correlate_events(events, rule_findings=findings)

    assert len(result) == 1
    assert result[0]["event_count"] == 2
    assert "user_name" in result[0]["matched_on"]



def test_different_users_and_ips_not_correlated():
    event1 = sample_event("event-1", 0, "user-a", "192.0.2.10")
    event2 = sample_event("event-2", 5, "user-b", "192.0.2.20")

    event1["account_id"] = "111111111111"
    event2["account_id"] = "222222222222"

    events = [event1, event2]

    findings = [{"event_id": "event-1"}]

    assert correlate_events(events, rule_findings=findings) == []


def test_events_outside_time_window_not_correlated():
    events = [
        sample_event("event-1", 0),
        sample_event("event-2", 30)
    ]

    findings = [{"event_id": "event-1"}]

    assert correlate_events(events, rule_findings=findings) == []


def test_correlate_using_same_source_ip():
    events = [
        sample_event("event-1", 0, "user-a"),
        sample_event("event-2", 5, "user-b")
    ]

    findings = [{"event_id": "event-1"}]

    result = correlate_events(events, rule_findings=findings)

    assert len(result) == 1
    assert "source_ip" in result[0]["matched_on"]


def test_ml_anomaly_can_trigger_investigation_candidate():
    events = [
        sample_event("event-1", 0),
        sample_event("event-2", 5)
    ]

    anomalies = [{
        "event_id": "event-2",
        "prediction": "anomaly"
    }]

    result = correlate_events(events, anomaly_findings=anomalies)

    assert len(result) == 1
    assert result[0]["requires_investigation"] is True


def test_no_detection_signal_no_candidate():
    events = [
        sample_event("event-1", 0),
        sample_event("event-2", 5)
    ]

    assert correlate_events(events) == []


def test_invalid_timestamp():
    events = [
        sample_event("event-1", 0),
        sample_event("event-2", 5)
    ]

    events[0]["timestamp"] = "invalid"

    with pytest.raises(ValueError):
        correlate_events(events)


def test_invalid_time_window():
    with pytest.raises(ValueError):
        correlate_events([], window_minutes=0)
