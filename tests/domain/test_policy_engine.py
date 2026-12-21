import pytest

from gatespec.domain.finding import Finding, FindingCategory, Severity
from gatespec.domain.policy import Policy, PolicyAction
from gatespec.domain.policy_configuration import PolicyConfiguration
from gatespec.domain.policy_engine import PolicyEngine
from gatespec.domain.policy_evaluation import EvaluationOutcome


@pytest.fixture
def policy_data():
    return {
        "id": "POL-001",
        "name": "High vulnerability policy",
        "enabled": True,
        "category": FindingCategory.VULNERABILITY,
        "severity": Severity.HIGH,
        "action": PolicyAction.BLOCK,
    }


@pytest.fixture
def finding_data():
    return {
        "id": "F-001",
        "scanner": "trivy",
        "rule_id": "CVE-2025-1234",
        "title": "Vulnerable package",
        "description": "Known vulnerability detected.",
        "severity": Severity.HIGH,
        "category": FindingCategory.VULNERABILITY,
        "references": [],
        "metadata": {},
    }


@pytest.fixture
def engine():
    return PolicyEngine()


def test_matching_finding_produces_block_violation(
    engine, policy_data, finding_data
):
    policy = Policy(**policy_data)
    finding = Finding(**finding_data)
    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(configuration, [finding])

    assert len(results) == 1
    assert results[0].policy_id == "POL-001"
    assert results[0].finding_id == "F-001"
    assert results[0].outcome == EvaluationOutcome.VIOLATED
    assert results[0].action == PolicyAction.BLOCK


def test_matching_finding_produces_warn_violation(
    engine, policy_data, finding_data
):
    policy_data["action"] = PolicyAction.WARN
    policy = Policy(**policy_data)
    finding = Finding(**finding_data)
    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(configuration, [finding])

    assert results[0].outcome == EvaluationOutcome.VIOLATED
    assert results[0].action == PolicyAction.WARN


def test_disabled_policy_is_skipped(
    engine, policy_data, finding_data
):
    policy_data["enabled"] = False
    policy = Policy(**policy_data)
    finding = Finding(**finding_data)
    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(configuration, [finding])

    assert len(results) == 1
    assert results[0].outcome == EvaluationOutcome.SKIPPED
    assert results[0].finding_id is None


def test_category_mismatch_produces_not_violated(
    engine, policy_data, finding_data
):
    finding_data["category"] = FindingCategory.SECRET
    policy = Policy(**policy_data)
    finding = Finding(**finding_data)
    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(configuration, [finding])

    assert len(results) == 1
    assert results[0].outcome == EvaluationOutcome.NOT_VIOLATED
    assert results[0].finding_id is None


def test_severity_mismatch_produces_not_violated(
    engine, policy_data, finding_data
):
    finding_data["severity"] = Severity.CRITICAL
    policy = Policy(**policy_data)
    finding = Finding(**finding_data)
    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(configuration, [finding])

    assert len(results) == 1
    assert results[0].outcome == EvaluationOutcome.NOT_VIOLATED
    assert results[0].finding_id is None


def test_policy_without_severity_matches_any_severity(
    engine, policy_data, finding_data
):
    policy_data["severity"] = None
    finding_data["severity"] = Severity.CRITICAL

    policy = Policy(**policy_data)
    finding = Finding(**finding_data)
    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(configuration, [finding])

    assert len(results) == 1
    assert results[0].outcome == EvaluationOutcome.VIOLATED
    assert results[0].finding_id == "F-001"


def test_multiple_matching_findings_produce_multiple_violations(
    engine, policy_data, finding_data
):
    policy = Policy(**policy_data)

    first_finding = Finding(**finding_data)

    second_finding_data = {
        **finding_data,
        "id": "F-002",
        "rule_id": "CVE-2025-5678",
    }
    second_finding = Finding(**second_finding_data)

    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(
        configuration,
        [first_finding, second_finding],
    )

    assert len(results) == 2
    assert all(
        result.outcome == EvaluationOutcome.VIOLATED
        for result in results
    )
    assert {result.finding_id for result in results} == {
        "F-001",
        "F-002",
    }


def test_no_findings_produces_not_violated(
    engine, policy_data
):
    policy = Policy(**policy_data)
    configuration = PolicyConfiguration(policies=[policy])

    results = engine.evaluate(configuration, [])

    assert len(results) == 1
    assert results[0].outcome == EvaluationOutcome.NOT_VIOLATED
    assert results[0].finding_id is None
