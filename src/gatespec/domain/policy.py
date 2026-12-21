from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator

from gatespec.domain.finding import FindingCategory, Severity

class PolicyAction(str, Enum):
    BLOCK = "BLOCK"
    WARN = "WARN"

class Policy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    description: str | None = None
    enabled: StrictBool
    category: FindingCategory
    severity: Severity | None = None
    action: PolicyAction

    @field_validator("id", "name")
    @classmethod
    def validate_non_empty_strings(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be empty or whitespace.")
        return value
