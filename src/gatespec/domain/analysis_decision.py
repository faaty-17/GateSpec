from datetime import datetime, timezone
from enum import Enum

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from gatespec.domain.policy import PolicyAction
from gatespec.domain.policy_evaluation import (
    EvaluationOutcome,
    PolicyEvaluation,
)
from gatespec.domain.scan_result import ScanResult


class DecisionStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"


class AnalysisDecision(BaseModel):
    """Represents the final security analysis decision."""

    model_config = ConfigDict(extra="forbid")

    analysis_id: str
    status: DecisionStatus

    blocking_violations: list[PolicyEvaluation] = Field(
        default_factory=list
    )
    warnings: list[PolicyEvaluation] = Field(default_factory=list)
    scanner_results: list[ScanResult] = Field(default_factory=list)
    reasons: list[str]
    evaluated_policies: list[PolicyEvaluation] = Field(
        default_factory=list
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("analysis_id")
    @classmethod
    def validate_analysis_id(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Analysis ID must not be empty.")

        return value.strip()

    @field_validator("reasons")
    @classmethod
    def validate_reasons(cls, reasons: list[str]) -> list[str]:
        validated_reasons = []

        for reason in reasons:
            if not reason.strip():
                raise ValueError("Reasons must not be empty.")

            validated_reasons.append(reason.strip())

        if not validated_reasons:
            raise ValueError("At least one decision reason is required.")

        return validated_reasons

    @field_validator("blocking_violations")
    @classmethod
    def validate_blocking_violations(
        cls,
        violations: list[PolicyEvaluation],
    ) -> list[PolicyEvaluation]:
        for violation in violations:
            if (
                violation.outcome != EvaluationOutcome.VIOLATED
                or violation.action != PolicyAction.BLOCK
            ):
                raise ValueError(
                    "Blocking violations must be violated BLOCK policies."
                )

        return violations

    @field_validator("warnings")
    @classmethod
    def validate_warnings(
        cls,
        warnings: list[PolicyEvaluation],
    ) -> list[PolicyEvaluation]:
        for warning in warnings:
            if (
                warning.outcome != EvaluationOutcome.VIOLATED
                or warning.action != PolicyAction.WARN
            ):
                raise ValueError(
                    "Warnings must be violated WARN policies."
                )

        return warnings

    @field_validator("created_at")
    @classmethod
    def validate_created_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Created_at must be timezone-aware.")

        return value

    @model_validator(mode="after")
    def validate_decision(self) -> "AnalysisDecision":
        if self.status == DecisionStatus.PASS and self.blocking_violations:
            raise ValueError("PASS decision cannot contain blocking violations.")

        if self.status == DecisionStatus.FAIL and not self.blocking_violations:
            raise ValueError("FAIL decision must contain a blocking violation.")

        return self
