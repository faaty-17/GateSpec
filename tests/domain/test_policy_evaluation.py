import pytest
from pydantic import ValidationError

from gatespec.domain.policy import PolicyAction
from gatespec.domain.policy_evaluation import (
    EvaluationOutcome,
    PolicyEvaluation,
)


@pytest.fixture
def valid_evaluation_data():
    return {
        "policy_id": "POL-001",
        "finding_id": "FIND-001",
        "outcome": EvaluationOutcome.VIOLATED,
        "action": PolicyAction.BLOCK,
        "reason": "A critical vulnerability violates this policy.",
    }


def test_create_valid_policy_evaluation(valid_evaluation_data):
    evaluation = PolicyEvaluation(**valid_evaluation_data)

    assert evaluation.policy_id == "POL-001"
    assert evaluation.finding_id == "FIND-001"
    assert evaluation.outcome == EvaluationOutcome.VIOLATED


@pytest.mark.parametrize("outcome", list(EvaluationOutcome))
def test_accept_all_evaluation_outcomes(valid_evaluation_data, outcome):
    valid_evaluation_data["outcome"] = outcome

    if outcome != EvaluationOutcome.VIOLATED:
        valid_evaluation_data["finding_id"] = None

    evaluation = PolicyEvaluation(**valid_evaluation_data)

    assert evaluation.outcome == outcome


@pytest.mark.parametrize("action", list(PolicyAction))
def test_accept_all_policy_actions(valid_evaluation_data, action):
    valid_evaluation_data["action"] = action

    evaluation = PolicyEvaluation(**valid_evaluation_data)

    assert evaluation.action == action


@pytest.mark.parametrize(
    "outcome",
    [EvaluationOutcome.NOT_VIOLATED, EvaluationOutcome.SKIPPED],
)
def test_accept_optional_finding_id(valid_evaluation_data, outcome):
    valid_evaluation_data["outcome"] = outcome
    valid_evaluation_data["finding_id"] = None

    evaluation = PolicyEvaluation(**valid_evaluation_data)

    assert evaluation.finding_id is None


def test_reject_violated_without_finding(valid_evaluation_data):
    valid_evaluation_data["finding_id"] = None

    with pytest.raises(ValidationError):
        PolicyEvaluation(**valid_evaluation_data)


@pytest.mark.parametrize(
    "field",
    ["policy_id", "reason"],
)
def test_reject_empty_required_strings(valid_evaluation_data, field):
    valid_evaluation_data[field] = "   "

    with pytest.raises(ValidationError):
        PolicyEvaluation(**valid_evaluation_data)


def test_reject_empty_finding_id(valid_evaluation_data):
    valid_evaluation_data["finding_id"] = "   "

    with pytest.raises(ValidationError):
        PolicyEvaluation(**valid_evaluation_data)


@pytest.mark.parametrize(
    "field",
    ["policy_id", "outcome", "action", "reason"],
)
def test_reject_missing_required_fields(valid_evaluation_data, field):
    valid_evaluation_data.pop(field)

    with pytest.raises(ValidationError):
        PolicyEvaluation(**valid_evaluation_data)


def test_reject_invalid_outcome(valid_evaluation_data):
    valid_evaluation_data["outcome"] = "UNKNOWN"

    with pytest.raises(ValidationError):
        PolicyEvaluation(**valid_evaluation_data)


def test_reject_invalid_action(valid_evaluation_data):
    valid_evaluation_data["action"] = "DELETE"

    with pytest.raises(ValidationError):
        PolicyEvaluation(**valid_evaluation_data)


def test_reject_unknown_field(valid_evaluation_data):
    valid_evaluation_data["unexpected"] = "value"

    with pytest.raises(ValidationError):
        PolicyEvaluation(**valid_evaluation_data)
