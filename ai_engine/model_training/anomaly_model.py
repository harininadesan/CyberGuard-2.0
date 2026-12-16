
from sklearn.ensemble import IsolationForest


def convert_features(features):
    if not isinstance(features, dict) or features.get("valid") is not True:
        raise ValueError("Invalid event features")

    boolean_fields = [
        "is_console_login",
        "is_iam_event",
        "is_failed_event",
        "has_source_ip"
    ]

    values = []

    for field in boolean_fields:
        value = features.get(field)

        if not isinstance(value, bool):
            raise ValueError(f"Invalid feature: {field}")

        values.append(int(value))

    for field in ["is_write_event", "is_management_event"]:
        value = features.get(field)

        if value is None:
            values.append(-1)
        elif isinstance(value, bool):
            values.append(int(value))
        else:
            raise ValueError(f"Invalid feature: {field}")

    resource_count = features.get("resource_count")
    event_hour = features.get("event_hour_utc")
    event_day = features.get("event_day_of_week_utc")

    if (
        not isinstance(resource_count, int)
        or isinstance(resource_count, bool)
        or resource_count < 0
    ):
        raise ValueError("Invalid resource count")

    if (
        not isinstance(event_hour, int)
        or isinstance(event_hour, bool)
        or not 0 <= event_hour <= 23
    ):
        raise ValueError("Invalid event hour")

    if (
        not isinstance(event_day, int)
        or isinstance(event_day, bool)
        or not 0 <= event_day <= 6
    ):
        raise ValueError("Invalid event day")

    values.extend([resource_count, event_hour, event_day])

    return values


def train_anomaly_model(training_features, contamination=0.05):
    if not isinstance(training_features, list):
        raise ValueError("Training data must be a list")

    if not isinstance(contamination, (int, float)) or isinstance(contamination, bool):
        raise ValueError("Invalid contamination value")

    if not 0 < contamination <= 0.5:
        raise ValueError("Contamination must be between 0 and 0.5")

    if len(training_features) < 10:
        raise ValueError("At least 10 training events are required")

    vectors = [
        convert_features(features)
        for features in training_features
    ]

    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42
    )

    model.fit(vectors)

    return model


def predict_anomalies(model, event_features):
    if not isinstance(event_features, list):
        raise ValueError("Prediction data must be a list")

    if not event_features:
        return []

    vectors = [
        convert_features(features)
        for features in event_features
    ]

    predictions = model.predict(vectors)
    scores = model.decision_function(vectors)

    results = []

    for features, prediction, score in zip(
        event_features, predictions, scores
    ):
        is_anomaly = prediction == -1

        results.append({
            "event_id": features.get("event_id"),
            "detection_type": "ml_anomaly",
            "prediction": "anomaly" if is_anomaly else "normal",
            "anomaly_score": round(float(score), 6),
            "requires_review": bool(is_anomaly)
        })

    return results
