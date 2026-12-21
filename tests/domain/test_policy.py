import pytest
from pydantic import ValidationError

from gatespec.domain.finding import FindingCategory, Severity
from gatespec.domain.policy import Policy, PolicyAction

@pytest.fixture
def valid_policy_data():
    return {
        "id": "POL-001",
        "name": "Block critical vulnerabilities",
        "description": "Block critical vulnerabilities.",
        "enabled": True,
        "category": FindingCategory.VULNERABILITY,
        "severity": Severity.CRITICAL,
        "action": PolicyAction.BLOCK,
    }

def test_create_valid_policy(valid_policy_data):
    policy = Policy(**valid_policy_data)

    assert policy.id == "POL-001"
    assert policy.action == PolicyAction.BLOCK
    assert policy.category == FindingCategory.VULNERABILITY

@pytest.mark.parametrize("action", list(PolicyAction))
def test_accept_all_policy_actions(valid_policy_data, action):
    valid_policy_data["action"] = action

    policy = Policy(**valid_policy_data)

    assert policy.action == action

def test_accept_policy_without_severity(valid_policy_data):
    valid_policy_data["severity"] = None

    policy = Policy(**valid_policy_data)

    assert policy.severity is None

def test_accept_policy_without_description(valid_policy_data):
    valid_policy_data.pop("description")

    policy = Policy(**valid_policy_data)

    assert policy.description is None

@pytest.mark.parametrize("field", ["id", "name"])
def test_reject_empty_required_strings(valid_policy_data, field):
    valid_policy_data[field] = "   "

    with pytest.raises(ValidationError):
        Policy(**valid_policy_data)

@pytest.mark.parametrize(
    "field",
    ["id", "name", "enabled", "category", "action"],
)
def test_reject_missing_required_fields(valid_policy_data, field):
    valid_policy_data.pop(field)

    with pytest.raises(ValidationError):
        Policy(**valid_policy_data)

def test_reject_invalid_action(valid_policy_data):
    valid_policy_data["action"] = "DELETE"

    with pytest.raises(ValidationError):
        Policy(**valid_policy_data)

def test_reject_invalid_category(valid_policy_data):
    valid_policy_data["category"] = "UNKNOWN_CATEGORY"

    with pytest.raises(ValidationError):
        Policy(**valid_policy_data)

def test_reject_invalid_severity(valid_policy_data):
    valid_policy_data["severity"] = "EXTREME"

    with pytest.raises(ValidationError):
        Policy(**valid_policy_data)

def test_reject_unknown_field(valid_policy_data):
    valid_policy_data["unexpected"] = "value"

    with pytest.raises(ValidationError):
        Policy(**valid_policy_data)


@pytest.mark.parametrize("value", ["true", "false", 1, 0])
def test_reject_non_boolean_enabled_values(valid_policy_data, value):
    valid_policy_data["enabled"] = value

    with pytest.raises(ValidationError):
        Policy(**valid_policy_data)
