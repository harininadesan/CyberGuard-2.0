SECURITY_RULES = {
    "iam_identity_change": {
        "events": [
            "CreateUser",
            "CreateAccessKey",
            "CreateLoginProfile",
            "AddUserToGroup"
        ],
        "severity": "medium",
        "title": "IAM identity change detected"
    },
    "iam_policy_change": {
        "events": [
            "AttachUserPolicy",
            "PutUserPolicy",
            "CreatePolicyVersion",
            "PutRolePolicy",
            "AttachRolePolicy"
        ],
        "severity": "medium",
        "title": "IAM permission change detected"
    }
}


def detect_rules(features):
    if not isinstance(features, dict):
        return []

    if features.get("valid") is not True:
        return []

    findings = []

    event_name = features.get("event_name")
    event_source = features.get("event_source")
    event_id = features.get("event_id")

    if (
        features.get("is_console_login") is True
        and features.get("is_failed_event") is True
    ):
        findings.append({
            "rule_id": "failed_console_login",
            "title": "Failed console login detected",
            "severity": "low",
            "event_id": event_id,
            "reason": "The console login event contains an error code.",
            "requires_review": True
        })

    if event_source == "iam.amazonaws.com":
        for rule_id, rule in SECURITY_RULES.items():
            if event_name in rule["events"]:
                findings.append({
                    "rule_id": rule_id,
                    "title": rule["title"],
                    "severity": rule["severity"],
                    "event_id": event_id,
                    "reason": (
                        f"The event {event_name} changes "
                        "an IAM identity or permission."
                    ),
                    "requires_review": True
                })

    return findings