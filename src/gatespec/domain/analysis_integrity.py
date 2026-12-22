from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    field_validator,
    model_validator,
)

class AnalysisIntegrity(BaseModel):
    """Represents the reliability of an analysis."""

    model_config = ConfigDict(extra="forbid")

    valid: StrictBool
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    @field_validator("errors", "warnings")
    @classmethod
    def validate_messages(cls, messages: list[str]) -> list[str]:
        validated_messages = []

        for message in messages:
            if not isinstance(message, str) or not message.strip():
                raise ValueError("Messages must not be empty.")

            validated_messages.append(message.strip())

        return validated_messages

    @model_validator(mode="after")
    def validate_integrity(self) -> "AnalysisIntegrity":
        if not self.valid and not self.errors:
            raise ValueError(
                "Invalid analysis must contain at least one error."
            )

        if self.valid and self.errors:
            raise ValueError(
                "Valid analysis must not contain critical errors."
            )

        return self
