
# GateSpec — Scanner Interface Design

## 1. Purpose

This document defines the common interface and execution contract for security scanners integrated into GateSpec.

The objective is to provide a consistent integration mechanism for external tools regardless of their individual command-line interfaces, output formats, and execution behavior.

## 2. Design Objectives

- Scanner independence.
- Consistent execution contracts.
- Standardized result handling.
- Explicit execution error management.
- Extensibility for future scanners.
- Secure subprocess execution.
- Separation between scanner execution and security decisions.

## 3. Initial Scanner Integrations

GateSpec initially integrates three external tools:

| Scanner | Responsibility | Target |
|---|---|---|
| Hadolint | Dockerfile linting | Dockerfiles |
| Trivy | Vulnerability and misconfiguration scanning | Container images and supported configuration files |
| Kubeconform | Kubernetes schema validation | Kubernetes manifests |

Each integration is implemented through a dedicated scanner adapter.

## 4. Common Scanner Interface

Every scanner adapter must implement the following logical operations:

### 4.1 Scanner Identification

Provide:

- Scanner name.
- Scanner version, when available.
- Supported analysis capabilities.

### 4.2 Applicability Check

Determine whether the scanner can analyze the submitted project or target.

A scanner that is not applicable must be explicitly reported as SKIPPED.

### 4.3 Scan Execution

Accept:

- Analysis target.
- Scanner configuration.
- Execution timeout.
- Relevant execution options.

Execute the external tool and collect its output.

### 4.4 Result Normalization

Convert scanner-specific output into normalized Finding objects following the Finding Model.

### 4.5 Execution Result

Return a structured ScanResult regardless of whether execution succeeds or fails.

## 5. ScanResult Model

The ScanResult represents the execution of one scanner.

| Field | Type | Description |
|---|---|---|
| scanner | String | Scanner identifier. |
| status | Enum | Execution status. |
| findings | List of Finding | Normalized findings. |
| exit_code | Integer or null | External process exit code, when available. |
| duration_ms | Integer | Execution duration in milliseconds. |
| error_message | String or null | Execution error description. |
| metadata | Object | Additional execution information. |

The findings list must be empty when no findings are available.

A failed execution must not be represented as a successful scan with an empty findings list.

## 6. Execution Status

The initial execution statuses are:

- SUCCESS: Scanner execution completed successfully and results were collected.
- FAILED: Scanner execution failed.
- TIMEOUT: Execution exceeded its configured time limit.
- PARTIAL: Execution produced incomplete or unreliable results.
- SKIPPED: Scanner was not applicable to the submitted target.

A successful scan with zero findings is valid.

A failed or incomplete scan must never be interpreted as a clean security result.

SKIPPED is not automatically an error. Its validity depends on whether the scanner was expected to run for the submitted project.

## 7. Scanner Adapter Responsibilities

Each adapter is responsible for:

1. Building the appropriate command arguments.
2. Validating execution parameters.
3. Starting the external scanner.
4. Applying execution timeouts.
5. Capturing standard output and standard error.
6. Interpreting the scanner-specific exit code.
7. Parsing and validating scanner output.
8. Normalizing detected findings.
9. Returning a structured ScanResult.
10. Reporting execution errors explicitly.

Scanner-specific exit codes must be interpreted by their adapters rather than assuming that every non-zero exit code has the same meaning.

## 8. Execution Security Requirements

External scanner execution must follow these constraints:

- Never execute submitted application code.
- Use argument lists instead of shell command construction.
- Restrict filesystem access to authorized analysis targets.
- Apply configurable execution timeouts.
- Avoid exposing environment secrets to scanner processes.
- Limit captured output size.
- Handle malformed scanner output safely.
- Avoid logging sensitive information.
- Use controlled working directories and execution environments.

## 9. Orchestrator Responsibilities

The Scan Orchestrator is responsible for:

1. Receiving the discovered project targets.
2. Selecting applicable scanners.
3. Invoking scanner adapters.
4. Managing scanner execution and timeouts.
5. Collecting ScanResult objects.
6. Identifying missing or incomplete expected scans.
7. Forwarding normalized findings to the Policy Engine.
8. Forwarding execution statuses to the Decision Engine.

The orchestrator must not implement scanner-specific parsing or security policy evaluation.

## 10. Error Handling

GateSpec must distinguish between:

- A successful scan with no findings.
- A successful scan with detected findings.
- A failed scanner execution.
- A timed-out scanner.
- An incomplete scan.
- A scanner that is not applicable.

An execution failure must never silently become an empty successful result.

If a required scanner fails or returns incomplete results, the overall analysis cannot receive PASS.

## 11. Extensibility

New scanners must be integrated through independent adapters implementing the same logical contract.

Adding a scanner should not require modifications to the Policy Engine or Finding Model unless new normalized fields or categories are genuinely necessary.

## 12. Initial Scope

The initial implementation supports:

- Hadolint Adapter.
- Trivy Adapter.
- Kubeconform Adapter.
- Common ScanResult representation.
- Scanner execution error handling.
- Finding normalization.

Parallel scanner execution and advanced resource management may be introduced after the initial sequential implementation is validated.
