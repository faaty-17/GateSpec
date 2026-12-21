import pytest
from pydantic import ValidationError

from gatespec.domain.finding import Finding, Severity, FindingCategory


@pytest.fixture
def valid_finding_data():
    return {
        "id": "F-001",
        "scanner": "trivy",
        "rule_id": "CVE-2025-1234",
        "title": "Vulnerable package",
        "description": "Known vulnerability detected.",
        "severity": Severity.HIGH,
        "category": FindingCategory.VULNERABILITY,
        "references": [],
        "metadata": {},
    }


def test_create_valid_finding(valid_finding_data):
    finding = Finding(**valid_finding_data)

    assert finding.id == "F-001"
    assert finding.severity == Severity.HIGH
    assert finding.category == FindingCategory.VULNERABILITY


def test_reject_invalid_line(valid_finding_data):
    valid_finding_data["line"] = 0

    with pytest.raises(ValidationError):
        Finding(**valid_finding_data)


@pytest.mark.parametrize(
    "file_path",
    ["/etc/passwd", "../secret.txt", "folder\\file.txt"],
)
def test_reject_invalid_file_path(valid_finding_data, file_path):
    valid_finding_data["file_path"] = file_path

    with pytest.raises(ValidationError):
        Finding(**valid_finding_data)


@pytest.mark.parametrize("field", ["references", "metadata"])
def test_reject_missing_required_fields(valid_finding_data, field):
    valid_finding_data.pop(field)

    with pytest.raises(ValidationError):
        Finding(**valid_finding_data)


def test_reject_empty_rule_id(valid_finding_data):
    valid_finding_data["rule_id"] = ""

    with pytest.raises(ValidationError):
        Finding(**valid_finding_data)


def test_reject_unknown_field(valid_finding_data):
    valid_finding_data["unknown_field"] = "unexpected"

    with pytest.raises(ValidationError):
        Finding(**valid_finding_data)
