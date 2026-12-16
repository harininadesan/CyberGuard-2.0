from ai_engine.rule_engine.rule_detector import detect_rules


def sample_features():
    return {
        "valid": True,
        "event_id": "sample-001",
        "event_name": "ConsoleLogin",
        "event_source": "signin.amazonaws.com",
        "is_console_login": True,
        "is_failed_event": False
    }


def test_failed_console_login():
    features = sample_features()
    features["is_failed_event"] = True

    result = detect_rules(features)

    assert len(result) == 1
    assert result[0]["rule_id"] == "failed_console_login"
    assert result[0]["severity"] == "low"


def test_iam_identity_change():
    features = sample_features()
    features["event_name"] = "CreateUser"
    features["event_source"] = "iam.amazonaws.com"

    result = detect_rules(features)

    assert len(result) == 1
    assert result[0]["rule_id"] == "iam_identity_change"


def test_iam_policy_change():
    features = sample_features()
    features["event_name"] = "AttachUserPolicy"
    features["event_source"] = "iam.amazonaws.com"

    result = detect_rules(features)

    assert len(result) == 1
    assert result[0]["rule_id"] == "iam_policy_change"


def test_normal_event_no_finding():
    result = detect_rules(sample_features())

    assert result == []


def test_invalid_features():
    features = sample_features()
    features["valid"] = False

    assert detect_rules(features) == []


def test_non_dictionary_input():
    assert detect_rules(None) == []


def test_unrelated_event_no_finding():
    features = sample_features()
    features["event_name"] = "DescribeInstances"
    features["event_source"] = "ec2.amazonaws.com"

    assert detect_rules(features) == []