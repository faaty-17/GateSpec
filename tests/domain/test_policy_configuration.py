import pytest
from pydantic import ValidationError

from gatespec.domain.policy import PolicyAction
from gatespec.domain.finding import FindingCategory, Severity
from gatespec.domain.policy_configuration import PolicyConfiguration


@pytest.fixture
def valid_policy_data():
    return {
        "id": "POL-001",
        "name": "Block critical vulnerabilities",
        "enabled": True,
        "category": FindingCategory.VULNERABILITY,
        "severity": Severity.CRITICAL,
        "action": PolicyAction.BLOCK,
    }


def test_create_valid_policy_configuration(valid_policy_data):
    configuration = PolicyConfiguration(policies=[valid_policy_data])

    assert len(configuration.policies) == 1
    assert configuration.policies[0].id == "POL-001"


def test_accept_empty_policy_list():
    configuration = PolicyConfiguration(policies=[])

    assert configuration.policies == []


def test_accept_multiple_policies(valid_policy_data):
    second_policy = {
        **valid_policy_data,
        "id": "POL-002",
        "name": "Warn on critical vulnerabilities",
        "action": PolicyAction.WARN,
    }

    configuration = PolicyConfiguration(
        policies=[valid_policy_data, second_policy]
    )

    assert len(configuration.policies) == 2


def test_reject_duplicate_policy_ids(valid_policy_data):
    second_policy = {
        **valid_policy_data,
        "name": "Another policy",
    }

    with pytest.raises(ValidationError):
        PolicyConfiguration(policies=[valid_policy_data, second_policy])


def test_reject_invalid_policy(valid_policy_data):
    invalid_policy = {
        **valid_policy_data,
        "action": "DELETE",
    }

    with pytest.raises(ValidationError):
        PolicyConfiguration(policies=[invalid_policy])


def test_reject_missing_policies_field():
    with pytest.raises(ValidationError):
        PolicyConfiguration()


def test_reject_unknown_field(valid_policy_data):
    with pytest.raises(ValidationError):
        PolicyConfiguration(
            policies=[valid_policy_data],
            unexpected="value",
        )
