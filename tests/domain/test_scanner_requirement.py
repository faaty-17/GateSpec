import pytest
from pydantic import ValidationError

from gatespec.domain.scanner_requirement import ScannerRequirement


@pytest.fixture
def valid_requirement_data():
    return {
        "scanner": "trivy",
        "required": True,
        "applicable": True,
    }


def test_create_valid_scanner_requirement(valid_requirement_data):
    requirement = ScannerRequirement(**valid_requirement_data)

    assert requirement.scanner == "trivy"
    assert requirement.required is True
    assert requirement.applicable is True


def test_accept_optional_scanner(valid_requirement_data):
    valid_requirement_data["required"] = False

    requirement = ScannerRequirement(**valid_requirement_data)

    assert requirement.required is False


def test_accept_non_applicable_scanner(valid_requirement_data):
    valid_requirement_data["applicable"] = False

    requirement = ScannerRequirement(**valid_requirement_data)

    assert requirement.applicable is False


def test_strip_scanner_name(valid_requirement_data):
    valid_requirement_data["scanner"] = "  trivy  "

    requirement = ScannerRequirement(**valid_requirement_data)

    assert requirement.scanner == "trivy"


@pytest.mark.parametrize("value", ["", "   "])
def test_reject_empty_scanner_name(valid_requirement_data, value):
    valid_requirement_data["scanner"] = value

    with pytest.raises(ValidationError):
        ScannerRequirement(**valid_requirement_data)


@pytest.mark.parametrize(
    "field",
    ["scanner", "required", "applicable"],
)
def test_reject_missing_required_fields(valid_requirement_data, field):
    valid_requirement_data.pop(field)

    with pytest.raises(ValidationError):
        ScannerRequirement(**valid_requirement_data)


@pytest.mark.parametrize(
    "value",
    ["true", "false", 1, 0, None],
)
def test_reject_non_boolean_required_values(valid_requirement_data, value):
    valid_requirement_data["required"] = value

    with pytest.raises(ValidationError):
        ScannerRequirement(**valid_requirement_data)


@pytest.mark.parametrize(
    "value",
    ["true", "false", 1, 0, None],
)
def test_reject_non_boolean_applicable_values(valid_requirement_data, value):
    valid_requirement_data["applicable"] = value

    with pytest.raises(ValidationError):
        ScannerRequirement(**valid_requirement_data)


def test_reject_unknown_field(valid_requirement_data):
    valid_requirement_data["unexpected"] = "value"

    with pytest.raises(ValidationError):
        ScannerRequirement(**valid_requirement_data)
