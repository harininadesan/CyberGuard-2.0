
import pytest

from ai_engine.model_training.anomaly_model import (
    train_anomaly_model,
    predict_anomalies
)


def sample_features(index=0):
    return {
        "valid": True,
        "event_id": f"event-{index}",
        "is_console_login": True,
        "is_iam_event": False,
        "is_failed_event": False,
        "has_source_ip": True,
        "is_write_event": False,
        "is_management_event": True,
        "resource_count": index % 3,
        "event_hour_utc": index % 24,
        "event_day_of_week_utc": index % 7
    }


def training_data():
    return [sample_features(i) for i in range(40)]


def test_train_anomaly_model():
    model = train_anomaly_model(training_data())

    assert model is not None


def test_insufficient_training_data():
    with pytest.raises(ValueError):
        train_anomaly_model(training_data()[:5])


def test_invalid_training_data():
    data = training_data()
    data[0]["valid"] = False

    with pytest.raises(ValueError):
        train_anomaly_model(data)


def test_invalid_contamination():
    with pytest.raises(ValueError):
        train_anomaly_model(training_data(), contamination=0.8)


def test_predict_anomalies():
    model = train_anomaly_model(training_data())
    results = predict_anomalies(model, [sample_features(1)])

    assert len(results) == 1
    assert results[0]["prediction"] in ["normal", "anomaly"]


def test_prediction_contains_required_fields():
    model = train_anomaly_model(training_data())
    results = predict_anomalies(model, [sample_features(1)])

    assert "event_id" in results[0]
    assert "anomaly_score" in results[0]
    assert "requires_review" in results[0]


def test_invalid_prediction_features():
    model = train_anomaly_model(training_data())
    event = sample_features()
    event["event_hour_utc"] = 30

    with pytest.raises(ValueError):
        predict_anomalies(model, [event])


def test_empty_prediction_data():
    model = train_anomaly_model(training_data())

    assert predict_anomalies(model, []) == []
