import pytest
from pydantic import ValidationError

from gatespec.domain.finding import Finding, FindingCategory, Severity
from gatespec.domain.scan_result import ScanResult, ScanStatus


@pytest.fixture
def valid_finding():
    return Finding(
        id="F-001",
        scanner="trivy",
        rule_id="CVE-2025-1234",
        title="Vulnerable package",
        description="Known vulnerability detected.",
        severity=Severity.HIGH,
        category=FindingCategory.VULNERABILITY,
        references=[],
        metadata={},
    )


@pytest.fixture
def valid_scan_result_data():
    return {
        "scanner": "trivy",
        "status": ScanStatus.SUCCESS,
        "findings": [],
        "exit_code": 0,
        "duration_ms": 1200,
        "error_message": None,
        "metadata": {},
    }


def test_create_successful_scan_with_findings(valid_scan_result_data, valid_finding):
    valid_scan_result_data["findings"] = [valid_finding]

    result = ScanResult(**valid_scan_result_data)

    assert result.status == ScanStatus.SUCCESS
    assert len(result.findings) == 1
    assert result.findings[0].id == "F-001"


def test_create_successful_scan_without_findings(valid_scan_result_data):
    result = ScanResult(**valid_scan_result_data)

    assert result.status == ScanStatus.SUCCESS
    assert result.findings == []


@pytest.mark.parametrize("status", list(ScanStatus))
def test_accept_all_scan_statuses(valid_scan_result_data, status):
    valid_scan_result_data["status"] = status

    result = ScanResult(**valid_scan_result_data)

    assert result.status == status


def test_reject_negative_duration(valid_scan_result_data):
    valid_scan_result_data["duration_ms"] = -1

    with pytest.raises(ValidationError):
        ScanResult(**valid_scan_result_data)


def test_reject_empty_scanner(valid_scan_result_data):
    valid_scan_result_data["scanner"] = "   "

    with pytest.raises(ValidationError):
        ScanResult(**valid_scan_result_data)


def test_reject_missing_metadata(valid_scan_result_data):
    valid_scan_result_data.pop("metadata")

    with pytest.raises(ValidationError):
        ScanResult(**valid_scan_result_data)


def test_reject_unknown_field(valid_scan_result_data):
    valid_scan_result_data["unexpected"] = "value"

    with pytest.raises(ValidationError):
        ScanResult(**valid_scan_result_data)
