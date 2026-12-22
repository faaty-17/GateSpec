import pytest
from pydantic import ValidationError

from gatespec.domain.analysis_integrity import AnalysisIntegrity

def test_create_valid_analysis():
    integrity = AnalysisIntegrity(valid=True)

    assert integrity.valid is True
    assert integrity.errors == []
    assert integrity.warnings == []

def test_create_invalid_analysis_with_errors():
    integrity = AnalysisIntegrity(
        valid=False,
        errors=["Scanner execution failed."],
    )

    assert integrity.valid is False
    assert integrity.errors == ["Scanner execution failed."]

def test_valid_analysis_can_contain_warnings():
    integrity = AnalysisIntegrity(
        valid=True,
        warnings=["Optional scanner was skipped."],
    )

    assert integrity.valid is True
    assert integrity.warnings == ["Optional scanner was skipped."]

def test_invalid_analysis_can_contain_warnings():
    integrity = AnalysisIntegrity(
        valid=False,
        errors=["Required scanner failed."],
        warnings=["Optional scanner was skipped."],
    )

    assert integrity.valid is False
    assert len(integrity.errors) == 1
    assert len(integrity.warnings) == 1

def test_strip_message_whitespace():
    integrity = AnalysisIntegrity(
        valid=False,
        errors=["  Scanner failed.  "],
        warnings=["  Optional scanner skipped.  "],
    )

    assert integrity.errors == ["Scanner failed."]
    assert integrity.warnings == ["Optional scanner skipped."]

def test_reject_invalid_analysis_without_errors():
    with pytest.raises(ValidationError):
        AnalysisIntegrity(valid=False)

def test_reject_valid_analysis_with_errors():
    with pytest.raises(ValidationError):
        AnalysisIntegrity(
            valid=True,
            errors=["Scanner failed."],
        )

@pytest.mark.parametrize("message", ["", " ", "   "])
def test_reject_empty_messages(message):
    with pytest.raises(ValidationError):
        AnalysisIntegrity(valid=False, errors=[message])

@pytest.mark.parametrize("message", [123, None])
def test_reject_non_string_messages(message):
    with pytest.raises(ValidationError):
        AnalysisIntegrity(valid=False, errors=[message])

@pytest.mark.parametrize("value", [1, 0, "true", "false"])
def test_reject_non_boolean_valid_values(value):
    with pytest.raises(ValidationError):
        AnalysisIntegrity(valid=value)

def test_reject_unknown_fields():
    with pytest.raises(ValidationError):
        AnalysisIntegrity(valid=True, unknown_field="unexpected")
