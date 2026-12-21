from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from gatespec.domain.finding import Finding


class ScanStatus(str, Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    TIMEOUT = "TIMEOUT"
    PARTIAL = "PARTIAL"
    SKIPPED = "SKIPPED"


class ScanResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scanner: str = Field(min_length=1)
    status: ScanStatus
    findings: list[Finding]
    exit_code: int | None = None
    duration_ms: int = Field(ge=0)
    error_message: str | None = None
    metadata: dict[str, Any]

    @field_validator("scanner")
    @classmethod
    def validate_scanner(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Scanner identifier must not be empty.")
        return value

