from enum import Enum

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from gatespec.domain.policy import PolicyAction


class EvaluationOutcome(str, Enum):
    VIOLATED = "VIOLATED"
    NOT_VIOLATED = "NOT_VIOLATED"
    SKIPPED = "SKIPPED"


class PolicyEvaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_id: str = Field(min_length=1)
    finding_id: str | None = None
    outcome: EvaluationOutcome
    action: PolicyAction
    reason: str = Field(min_length=1)

    @field_validator("policy_id", "finding_id", "reason")
    @classmethod
    def validate_non_empty_strings(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Value must not be empty or whitespace.")
        return value

    @model_validator(mode="after")
    def validate_violated_finding(self):
        if (
            self.outcome == EvaluationOutcome.VIOLATED
            and self.finding_id is None
        ):
            raise ValueError(
                "A VIOLATED evaluation must reference a finding."
            )

        return self
