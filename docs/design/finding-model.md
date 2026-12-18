
# GateSpec — Finding Model

## 1. Purpose

The Finding Model defines a normalized representation of security issues detected by external scanners.

Its purpose is to provide a common data structure independently of the scanner that generated the result.

The model acts as the contract between the Finding Normalizer and the Policy Engine.

## 2. Design Principles

- **Scanner independence:** The model must not depend on a specific scanner output format.
- **Consistency:** All findings follow the same internal structure.
- **Extensibility:** Scanner-specific information can be preserved.
- **Traceability:** Every finding must identify its source.
- **Separation of concerns:** A finding describes a detected issue; it does not determine whether deployment is blocked.

## 3. Finding Structure

Each normalized finding contains the following fields:

| Field | Type | Required | Description |
|---|---|---|---|
| id | String | Yes | Unique finding identifier. |
| scanner | String | Yes | Name of the scanner that generated the finding. |
| rule_id | String | Yes | Original rule or vulnerability identifier. |
| title | String | Yes | Short description of the issue. |
| description | String | Yes | Detailed explanation of the issue. |
| severity | Enum | Yes | Normalized severity level. |
| category | Enum | Yes | Classification of the issue. |
| file_path | String or null | No | Related file path. |
| line | Integer or null | No | Related line number. |
| remediation | String or null | No | Suggested corrective action. |
| references | List of strings | Yes | Related documentation references. |
| metadata | Object | Yes | Additional scanner-specific information. |

## 4. Severity Normalization

GateSpec uses a common severity scale:

- INFO
- LOW
- MEDIUM
- HIGH
- CRITICAL
- UNKNOWN

The UNKNOWN value is used when the scanner does not provide a severity or when it cannot be reliably normalized.

The original scanner severity may be preserved in metadata.

## 5. Finding Categories

The initial supported categories are:

- VULNERABILITY
- MISCONFIGURATION
- SECRET
- LINT
- SCHEMA

Additional categories may be introduced as new scanners are integrated.

## 6. Example

Example of a normalized Trivy vulnerability finding:

```json
{
  "id": "finding-001",
  "scanner": "trivy",
  "rule_id": "CVE-2025-1234",
  "title": "Vulnerable package detected",
  "description": "A package contains a known vulnerability.",
  "severity": "HIGH",
  "category": "VULNERABILITY",
  "file_path": null,
  "line": null,
  "remediation": "Upgrade the affected package.",
  "references": [],
  "metadata": {
    "package": "example-package",
    "installed_version": "1.0.0",
    "fixed_version": "1.2.0"
  }
}
```

## 7. Separation Between Findings and Policies

A Finding represents a detected issue.

It does not contain the final deployment decision or a hardcoded blocking flag.

The Policy Engine evaluates findings according to configurable policies.

For example:

- A HIGH vulnerability may generate a warning under one policy.
- The same HIGH vulnerability may block deployment under another policy.

This separation allows security policies to evolve without modifying scanner integrations.

## 8. Normalization Responsibilities

The Finding Normalizer is responsible for:

1. Receiving scanner-specific results.
2. Extracting relevant information.
3. Mapping scanner severities to the common severity scale.
4. Mapping scanner issue types to common categories.
5. Preserving useful scanner-specific information in metadata.
6. Producing validated Finding objects.

Invalid or unrecognized scanner results must be handled explicitly and must not silently become valid findings.

## 9. Initial Scope

The initial implementation will support normalized findings from:

- Hadolint
- Trivy
- Kubeconform

The Finding Model may evolve when real scanner outputs are integrated and tested.
