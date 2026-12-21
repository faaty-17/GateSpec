import pytest

from gatespec.domain.policy_configuration import PolicyConfiguration
from gatespec.infrastructure.policy_loader import (
    PolicyConfigurationError,
    load_policy_configuration,
)


VALID_YAML = """
policies:
  - id: POL-001
    name: Block critical vulnerabilities
    enabled: true
    category: VULNERABILITY
    severity: CRITICAL
    action: BLOCK
"""


def test_load_valid_policy_configuration(tmp_path):
    config_file = tmp_path / "policies.yaml"
    config_file.write_text(VALID_YAML, encoding="utf-8")

    configuration = load_policy_configuration(config_file)

    assert isinstance(configuration, PolicyConfiguration)
    assert len(configuration.policies) == 1
    assert configuration.policies[0].id == "POL-001"


def test_reject_missing_file(tmp_path):
    with pytest.raises(PolicyConfigurationError):
        load_policy_configuration(tmp_path / "missing.yaml")


def test_reject_directory_instead_of_file(tmp_path):
    with pytest.raises(PolicyConfigurationError):
        load_policy_configuration(tmp_path)


def test_reject_malformed_yaml(tmp_path):
    config_file = tmp_path / "invalid.yaml"
    config_file.write_text("policies: [invalid", encoding="utf-8")

    with pytest.raises(PolicyConfigurationError):
        load_policy_configuration(config_file)


def test_reject_invalid_policy(tmp_path):
    config_file = tmp_path / "invalid_policy.yaml"
    config_file.write_text(
        """
policies:
  - id: POL-001
    name: Invalid policy
    enabled: true
    category: VULNERABILITY
    action: DELETE
""",
        encoding="utf-8",
    )

    with pytest.raises(PolicyConfigurationError):
        load_policy_configuration(config_file)


def test_reject_duplicate_policy_ids(tmp_path):
    config_file = tmp_path / "duplicate.yaml"
    config_file.write_text(
        """
policies:
  - id: POL-001
    name: First policy
    enabled: true
    category: VULNERABILITY
    action: BLOCK

  - id: POL-001
    name: Second policy
    enabled: true
    category: SECRET
    action: WARN
""",
        encoding="utf-8",
    )

    with pytest.raises(PolicyConfigurationError):
        load_policy_configuration(config_file)
