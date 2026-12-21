from enum import Enum
from pathlib import PurePosixPath, PureWindowsPath
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Severity(str, Enum):
    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


class FindingCategory(str, Enum):
    VULNERABILITY = "VULNERABILITY"
    MISCONFIGURATION = "MISCONFIGURATION"
    SECRET = "SECRET"
    LINT = "LINT"
    SCHEMA = "SCHEMA"


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    scanner: str = Field(min_length=1)
    rule_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    severity: Severity
    category: FindingCategory
    file_path: str | None = None
    line: int | None = Field(default=None, gt=0)
    remediation: str | None = None
    references: list[str]
    metadata: dict[str, Any]

    @field_validator("id", "scanner", "rule_id", "title", "description")
    @classmethod
    def validate_non_empty_strings(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be empty or whitespace.")
        return value

    @field_validator("file_path")
    @classmethod
    def validate_file_path(cls, value: str | None) -> str | None:
        if value is None:
            return value

        if not value.strip():
            raise ValueError("file_path must not be empty.")

        if "\\" in value:
            raise ValueError("file_path must use forward slashes.")

        path = PurePosixPath(value)

        if path.is_absolute() or PureWindowsPath(value).is_absolute():
            raise ValueError("file_path must be relative.")

        if ".." in path.parts:
            raise ValueError("file_path must not contain '..'.")

        return value

    @field_validator("references")
    @classmethod
    def validate_references(cls, value: list[str]) -> list[str]:
        if any(not reference.strip() for reference in value):
            raise ValueError("References must not contain empty strings.")
        return value
