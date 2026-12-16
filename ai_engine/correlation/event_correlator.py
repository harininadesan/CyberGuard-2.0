
from datetime import datetime, timezone, timedelta


def parse_timestamp(value):
    if not isinstance(value, str):
        raise ValueError("Event timestamp must be a string")

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Invalid event timestamp")

    if parsed.tzinfo is None:
        raise ValueError("Event timestamp must include timezone")

    return parsed.astimezone(timezone.utc)


def correlate_events(
    events,
    rule_findings=None,
    anomaly_findings=None,
    window_minutes=15
):
    if not isinstance(events, list):
        raise ValueError("Events must be a list")

    if (
        not isinstance(window_minutes, (int, float))
        or isinstance(window_minutes, bool)
        or window_minutes <= 0
    ):
        raise ValueError("Window must be a positive number")

    rule_findings = [] if rule_findings is None else rule_findings
    anomaly_findings = [] if anomaly_findings is None else anomaly_findings

    if not isinstance(rule_findings, list):
        raise ValueError("Rule findings must be a list")

    if not isinstance(anomaly_findings, list):
        raise ValueError("Anomaly findings must be a list")

    prepared = []

    for event in events:
        if not isinstance(event, dict) or event.get("valid") is not True:
            raise ValueError("Every event must be a valid feature object")

        event_id = event.get("event_id")

        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("Every event must have an event ID")

        identifiers = {}

        for field in ["account_id", "user_name", "source_ip"]:
            value = event.get(field)

            if isinstance(value, str) and value.strip():
                identifiers[field] = value.strip()

        prepared.append({
            "event": event,
            "timestamp": parse_timestamp(event.get("timestamp")),
            "identifiers": identifiers
        })

    event_ids = [item["event"]["event_id"] for item in prepared]

    if len(event_ids) != len(set(event_ids)):
        raise ValueError("Event IDs must be unique")

    rule_map = {}
    for finding in rule_findings:
        if isinstance(finding, dict) and finding.get("event_id"):
            rule_map.setdefault(finding["event_id"], []).append(finding)

    anomaly_map = {}
    for finding in anomaly_findings:
        if (
            isinstance(finding, dict)
            and finding.get("prediction") == "anomaly"
            and finding.get("event_id")
        ):
            anomaly_map.setdefault(finding["event_id"], []).append(finding)

    parent = list(range(len(prepared)))

    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def union(first, second):
        root_first = find(first)
        root_second = find(second)

        if root_first != root_second:
            parent[root_second] = root_first

    time_window = timedelta(minutes=window_minutes)

    for i in range(len(prepared)):
        for j in range(i + 1, len(prepared)):
            first = prepared[i]
            second = prepared[j]

            difference = abs(first["timestamp"] - second["timestamp"])

            if difference > time_window:
                continue

            shared = set(first["identifiers"]) & set(second["identifiers"])

            if any(
                first["identifiers"][field] == second["identifiers"][field]
                for field in shared
            ):
                union(i, j)

    groups = {}

    for index in range(len(prepared)):
        root = find(index)
        groups.setdefault(root, []).append(index)

    results = []

    for indexes in groups.values():
        if len(indexes) < 2:
            continue

        group_events = []
        group_findings = []
        group_anomalies = []
        matched_on = set()

        for index in indexes:
            event = prepared[index]["event"]
            event_id = event["event_id"]

            group_events.append({
                "event_id": event_id,
                "timestamp": event["timestamp"],
                "event_name": event.get("event_name"),
                "source_ip": event.get("source_ip"),
                "account_id": event.get("account_id"),
                "user_name": event.get("user_name")
            })

            group_findings.extend(rule_map.get(event_id, []))
            group_anomalies.extend(anomaly_map.get(event_id, []))

        for position, first_index in enumerate(indexes):
            for second_index in indexes[position + 1:]:
                first = prepared[first_index]
                second = prepared[second_index]

                difference = abs(first["timestamp"] - second["timestamp"])

                if difference > time_window:
                    continue

                for field in (
                    set(first["identifiers"]) & set(second["identifiers"])
                ):
                    if (
                        first["identifiers"][field]
                        == second["identifiers"][field]
                    ):
                        matched_on.add(field)

        if not group_findings and not group_anomalies:
            continue

        group_events.sort(key=lambda item: item["timestamp"])

        results.append({
            "correlation_id": f"CORR-{len(results) + 1:03d}",
            "start_time": group_events[0]["timestamp"],
            "end_time": group_events[-1]["timestamp"],
            "event_count": len(group_events),
            "matched_on": sorted(matched_on),
            "events": group_events,
            "rule_findings": group_findings,
            "anomaly_findings": group_anomalies,
            "requires_investigation": True
        })

    return results
