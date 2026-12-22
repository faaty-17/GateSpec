from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from gatespec.domain.analysis_decision import (
    AnalysisDecision,
    DecisionStatus,
)
from gatespec.domain.policy import PolicyAction
from gatespec.domain.policy_evaluation import (
    EvaluationOutcome,
    PolicyEvaluation,
)
from gatespec.domain.scan_result import ScanResult, ScanStatus


def make_evaluation(
    action: PolicyAction = PolicyAction.BLOCK,
    outcome: EvaluationOutcome = EvaluationOutcome.VIOLATED,
) -> PolicyEvaluation:
    return PolicyEvaluation(
        policy_id="policy-1",
        finding_id="finding-1" if outcome == EvaluationOutcome.VIOLATED else None,
        outcome=outcome,
        action=action,
        reason="Security issue detected.",
    )


def make_decision(**overrides) -> AnalysisDecision:
    data = {
        "analysis_id": "analysis-001",
        "status": DecisionStatus.PASS,
        "reasons": ["All required checks passed."],
    }
    data.update(overrides)
    return AnalysisDecision(**data)


def test_create_pass_decision():
    decision = make_decision()

    assert decision.status == DecisionStatus.PASS
    assert decision.blocking_violations == []
    assert decision.warnings == []
    assert decision.reasons == ["All required checks passed."]
    assert decision.created_at.tzinfo is not None


def test_create_fail_decision_with_blocking_violation():
    violation = make_evaluation()

    decision = make_decision(
        status=DecisionStatus.FAIL,
        blocking_violations=[violation],
    )

    assert decision.status == DecisionStatus.FAIL
    assert decision.blocking_violations == [violation]


def test_create_error_decision_preserving_blocking_violations():
    violation = make_evaluation()

    decision = make_decision(
        status=DecisionStatus.ERROR,
        blocking_violations=[violation],
        reasons=["A required scanner failed."],
    )

    assert decision.status == DecisionStatus.ERROR
    assert decision.blocking_violations == [violation]


def test_create_decision_with_warning():
    warning = make_evaluation(action=PolicyAction.WARN)

    decision = make_decision(warnings=[warning])

    assert decision.warnings == [warning]


def test_create_decision_with_scanner_result():
    scan = ScanResult(
        scanner="trivy",
        status=ScanStatus.SUCCESS,
        findings=[],
        duration_ms=150,
        metadata={},
    )

    decision = make_decision(scanner_results=[scan])

    assert decision.scanner_results == [scan]


def test_trim_analysis_id():
    decision = make_decision(analysis_id="  analysis-001  ")

    assert decision.analysis_id == "analysis-001"


def test_reject_empty_analysis_id():
    with pytest.raises(ValidationError):
        make_decision(analysis_id="   ")


def test_trim_reasons():
    decision = make_decision(reasons=["  Analysis completed.  "])

    assert decision.reasons == ["Analysis completed."]


def test_reject_empty_reasons_list():
    with pytest.raises(ValidationError):
        make_decision(reasons=[])


def test_reject_blank_reason():
    with pytest.raises(ValidationError):
        make_decision(reasons=["   "])


def test_reject_missing_reasons():
    with pytest.raises(ValidationError):
        AnalysisDecision(
            analysis_id="analysis-001",
            status=DecisionStatus.PASS,
        )


def test_reject_warning_in_blocking_violations():
    warning = make_evaluation(action=PolicyAction.WARN)

    with pytest.raises(ValidationError):
        make_decision(
            status=DecisionStatus.FAIL,
            blocking_violations=[warning],
        )


def test_reject_non_violated_blocking_evaluation():
    evaluation = make_evaluation(
        outcome=EvaluationOutcome.NOT_VIOLATED,
    )

    with pytest.raises(ValidationError):
        make_decision(
            status=DecisionStatus.FAIL,
            blocking_violations=[evaluation],
        )


def test_reject_blocking_violation_in_warnings():
    violation = make_evaluation(action=PolicyAction.BLOCK)

    with pytest.raises(ValidationError):
        make_decision(warnings=[violation])


def test_reject_non_violated_warning():
    evaluation = make_evaluation(
        action=PolicyAction.WARN,
        outcome=EvaluationOutcome.NOT_VIOLATED,
    )

    with pytest.raises(ValidationError):
        make_decision(warnings=[evaluation])


def test_reject_naive_created_at():
    with pytest.raises(ValidationError):
        make_decision(created_at=datetime(2026, 12, 22))


def test_accept_timezone_aware_created_at():
    timestamp = datetime.now(timezone.utc)

    decision = make_decision(created_at=timestamp)

    assert decision.created_at == timestamp


def test_reject_pass_with_blocking_violation():
    violation = make_evaluation()

    with pytest.raises(ValidationError):
        make_decision(
            status=DecisionStatus.PASS,
            blocking_violations=[violation],
        )


def test_reject_fail_without_blocking_violation():
    with pytest.raises(ValidationError):
        make_decision(status=DecisionStatus.FAIL)


def test_reject_unknown_status():
    with pytest.raises(ValidationError):
        make_decision(status="UNKNOWN")


def test_reject_extra_field():
    with pytest.raises(ValidationError):
        make_decision(unexpected_field="value")
