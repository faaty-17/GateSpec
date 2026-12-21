from pydantic import BaseModel, ConfigDict, StrictBool, field_validator


class ScannerRequirement(BaseModel):
    """Defines whether a scanner is required and applicable."""

    model_config = ConfigDict(extra="forbid")

    scanner: str
    required: StrictBool
    applicable: StrictBool

    @field_validator("scanner")
    @classmethod
    def validate_scanner(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Scanner name must not be empty.")

        return value
