
import json
from pathlib import Path

from ai_engine.data_processing.cloudtrail_processor import (
    process_cloudtrail_data,
    process_cloudtrail_file,
    process_event
)


def test_cloudtrail_sample():
    sample_path = (
        Path(__file__).parents[1]
        / "sample_data"
        / "cloudtrail_sample.json"
    )

    with open(sample_path, encoding="utf-8") as file:
        data = json.load(file)

    result = process_cloudtrail_data(data)

    assert result["valid"] is True
    assert result["total_events"] == 2
    assert result["valid_events"] == 2
    assert result["invalid_events"] == 0


def test_invalid_timestamp():
    event = {
        "eventTime": "invalid",
        "eventName": "ConsoleLogin",
        "eventSource": "signin.amazonaws.com"
    }

    result = process_event(event)

    assert result["valid"] is False
    assert result["error"] == "Invalid event timestamp"


def test_missing_required_fields():
    result = process_event({
        "eventTime": "2026-12-16T10:30:00Z"
    })

    assert result["valid"] is False
    assert "missing_fields" in result


def test_non_dictionary_event():
    result = process_event("invalid event")

    assert result["valid"] is False


def test_invalid_ip_address():
    event = {
        "eventTime": "2026-12-16T10:30:00Z",
        "eventName": "ConsoleLogin",
        "eventSource": "signin.amazonaws.com",
        "sourceIPAddress": "not-an-ip"
    }

    result = process_event(event)

    assert result["valid"] is True
    assert result["source_ip"] is None
    assert "Invalid source IP address" in result["warnings"]


def test_invalid_identity_structure():
    event = {
        "eventTime": "2026-12-16T10:30:00Z",
        "eventName": "ConsoleLogin",
        "eventSource": "signin.amazonaws.com",
        "userIdentity": "invalid"
    }

    result = process_event(event)

    assert result["valid"] is False


def test_records_must_be_a_list():
    result = process_cloudtrail_data({"Records": "invalid"})

    assert result["valid"] is False
    assert result["events"] == []


def test_non_dictionary_cloudtrail_data():
    result = process_cloudtrail_data(["invalid"])

    assert result["valid"] is False
    assert result["events"] == []

def test_process_cloudtrail_file():
    sample_path = (
        Path(__file__).parents[1]
        / "sample_data"
        / "cloudtrail_sample.json"
    )

    result = process_cloudtrail_file(sample_path)

    assert result["valid"] is True
    assert result["total_events"] == 2
    assert result["valid_events"] == 2


def test_missing_cloudtrail_file():
    result = process_cloudtrail_file("missing_cloudtrail.json")

    assert result["valid"] is False
    assert result["error"] == "CloudTrail file not found"


def test_invalid_json_file(tmp_path):
    invalid_file = tmp_path / "invalid.json"
    invalid_file.write_text("{invalid json}", encoding="utf-8")

    result = process_cloudtrail_file(invalid_file)

    assert result["valid"] is False
    assert result["error"] == "Invalid JSON file"

def test_mixed_valid_and_invalid_events():
    data = {
        "Records": [
            {
                "eventTime": "2026-12-16T10:30:00Z",
                "eventName": "ConsoleLogin",
                "eventSource": "signin.amazonaws.com"
            },
            {
                "eventTime": "invalid",
                "eventName": "CreateUser",
                "eventSource": "iam.amazonaws.com"
            },
            {
                "eventTime": "2026-12-16T10:40:00Z",
                "eventName": "DeleteUser",
                "eventSource": "iam.amazonaws.com"
            }
        ]
    }

    result = process_cloudtrail_data(data)

    assert result["total_events"] == 3
    assert result["valid_events"] == 2
    assert result["invalid_events"] == 1


def test_additional_cloudtrail_fields():
    event = {
        "eventTime": "2026-12-16T10:30:00Z",
        "eventName": "CreateUser",
        "eventSource": "iam.amazonaws.com",
        "eventCategory": "Management",
        "errorCode": "AccessDenied",
        "errorMessage": "User is not authorized",
        "readOnly": False,
        "managementEvent": True,
        "recipientAccountId": "123456789012",
        "resources": [
            {
                "resourceType": "AWS::IAM::User",
                "resourceName": "test-user"
            }
        ]
    }

    result = process_event(event)

    assert result["valid"] is True
    assert result["event_category"] == "Management"
    assert result["error_code"] == "AccessDenied"
    assert result["error_message"] == "User is not authorized"
    assert result["read_only"] is False
    assert result["management_event"] is True
    assert result["recipient_account_id"] == "123456789012"
    assert len(result["resources"]) == 1

def test_invalid_resource_entries():
    event = {
        "eventTime": "2026-12-16T10:30:00Z",
        "eventName": "CreateUser",
        "eventSource": "iam.amazonaws.com",
        "resources": [
            {
                "resourceType": "AWS::IAM::User",
                "resourceName": "test-user"
            },
            "invalid-resource"
        ]
    }

    result = process_event(event)

    assert result["valid"] is True
    assert len(result["resources"]) == 1
    assert result["resources"][0]["resource_type"] == "AWS::IAM::User"
    assert "Invalid resource entry" in result["warnings"]

def test_missing_user_identity():
    event = {
        "eventTime": "2026-12-16T10:30:00Z",
        "eventName": "ConsoleLogin",
        "eventSource": "signin.amazonaws.com"
    }

    result = process_event(event)

    assert result["valid"] is True
    assert result["user_identity"]["type"] is None
    assert result["user_identity"]["user_name"] is None
    assert result["user_identity"]["account_id"] is None


def test_empty_list_user_identity():
    event = {
        "eventTime": "2026-12-16T10:30:00Z",
        "eventName": "ConsoleLogin",
        "eventSource": "signin.amazonaws.com",
        "userIdentity": []
    }

    result = process_event(event)

    assert result["valid"] is False
    assert result["error"] == "Invalid user identity structure"
