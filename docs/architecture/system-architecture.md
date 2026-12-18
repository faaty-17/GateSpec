
# GateSpec — System Architecture

## 1. Purpose

This document describes the system architecture of GateSpec, a policy-driven platform for automated Docker and Kubernetes security validation before deployment.

It defines the main components, their responsibilities, interactions, and the overall analysis workflow.

## 2. Architectural Principles

GateSpec follows these principles:

- **Modularity:** Each component has a clearly defined responsibility.
- **Separation of concerns:** Scanning, normalization, policy evaluation, and decision-making are independent stages.
- **Extensibility:** New scanners and security policies can be added without redesigning the entire platform.
- **Fail-safe behavior:** Incomplete or failed analyses must never produce a PASS decision.
- **Traceability:** Every analysis must produce structured results and a traceable report.
- **Security by design:** Submitted projects must be analyzed without executing their application code.

## 3. High-Level Architecture

GateSpec is organized around a central analysis workflow orchestrated by a backend service.

Main components:

1. User Interface — Streamlit dashboard.
2. API Layer — FastAPI REST API.
3. Project Discovery — identifies supported infrastructure files.
4. Scan Orchestrator — coordinates security scanners.
5. Scanner Adapters — integrate external security tools.
6. Finding Normalizer — converts scanner outputs into a common format.
7. Policy Engine — evaluates findings against security policies.
8. Decision Engine — determines the final analysis status.
9. Reporting — generates JSON and HTML reports.
10. Persistence — stores analysis history using SQLite.

## 4. Component Responsibilities

### 4.1 User Interface

The Streamlit dashboard provides an interface for submitting projects, launching analyses, and viewing results.

### 4.2 API Layer

FastAPI exposes endpoints for analysis requests, status retrieval, and report access.

It validates incoming requests and coordinates the analysis workflow.

### 4.3 Project Discovery

This component identifies supported files, including:

- Dockerfiles
- Kubernetes YAML manifests

It determines which scanners are relevant to the submitted project.

### 4.4 Scan Orchestrator

The orchestrator manages scanner execution.

Its responsibilities include:

- Selecting applicable scanners.
- Starting scanner processes.
- Enforcing execution timeouts.
- Capturing standard output and errors.
- Detecting scanner execution failures.
- Collecting scan results.

### 4.5 Scanner Adapters

GateSpec initially integrates:

- **Hadolint:** Dockerfile linting and best-practice checks.
- **Trivy:** Vulnerability and infrastructure misconfiguration scanning.
- **Kubeconform:** Kubernetes manifest schema validation.

Each adapter provides a consistent interface to the orchestrator.

### 4.6 Finding Normalizer

Scanner outputs are converted into a common internal finding format.

This allows the Policy Engine to evaluate findings independently of the original scanner.

### 4.7 Policy Engine

The Policy Engine evaluates normalized findings against configurable security policies.

Policies define severity thresholds, blocking conditions, and non-blocking warnings.

### 4.8 Decision Engine

The Decision Engine aggregates policy evaluation results and analysis execution status.

It produces one of three final statuses:

- PASS: Analysis completed successfully without blocking violations.
- FAIL: Analysis completed successfully but at least one blocking violation was detected.
- ERROR: Analysis failed or was incomplete.

### 4.9 Reporting

The reporting component generates structured JSON and HTML reports containing:

- Analysis metadata.
- Detected findings.
- Policy evaluation results.
- Final decision.
- Scanner execution status.

### 4.10 Persistence

SQLite stores analysis metadata, results, and report references to support analysis history.

## 5. Analysis Workflow

The main workflow is:

1. A user or CI/CD pipeline submits a project.
2. FastAPI validates the request.
3. Project Discovery identifies supported infrastructure files.
4. The Scan Orchestrator selects and executes applicable scanners.
5. Scanner Adapters collect tool outputs.
6. Finding Normalizer converts outputs into a common format.
7. Policy Engine evaluates security policies.
8. Decision Engine calculates the final status.
9. Reporting generates the analysis report.
10. Persistence stores the analysis history.
11. The API returns the analysis result to the caller.

## 6. Decision Model

| Status | Condition |
|---|---|
| PASS | Analysis completed and no blocking policy violation exists. |
| FAIL | Analysis completed and at least one blocking violation exists. |
| ERROR | Analysis is incomplete or a critical execution error prevents a reliable decision. |

An unavailable or failed scanner must not be interpreted as a successful security check.

## 7. Initial Technology Stack

| Layer | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Dashboard | Streamlit |
| Dockerfile analysis | Hadolint |
| Security scanning | Trivy |
| Kubernetes validation | Kubeconform |
| Policy evaluation | Custom Python engine |
| Persistence | SQLite |
| Testing | Pytest |
| CI/CD | GitHub Actions |
| Containerization | Docker, Docker Compose |
| Future deployment | Kubernetes / K3s, Helm |

## 8. Security Considerations

- Never execute submitted application code.
- Validate submitted project paths.
- Restrict scanner access to the intended project directory.
- Apply execution timeouts.
- Capture scanner errors and distinguish them from findings.
- Avoid exposing secrets in logs and reports.
- Treat scanner outputs and submitted files as untrusted input.

## 9. Future Extensions

The architecture may later support:

- GitHub repository integration.
- Additional security scanners.
- Advanced policy configuration.
- Jenkins integration.
- Kubernetes deployment workflows.
- Authentication and role-based access control.

These extensions are outside the initial implementation scope unless explicitly added to the project requirements.
