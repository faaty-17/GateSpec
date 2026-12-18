# DevSecFlow
## Software Requirements Specification (SRS)

**Project:** DevSecFlow
**Version:** 1.0
**Status:** Initial specification
**Date:** December 2026

---

# 1. Project Overview

## 1.1 Description

DevSecFlow is a lightweight DevSecOps validation platform designed
to analyze Docker and Kubernetes configurations before deployment.

The platform integrates existing security and validation tools,
centralizes their results, applies custom security policies,
and produces a final deployment decision.

## 1.2 Problem Statement

Software projects may contain:
- Insecure Dockerfile configurations.
- Vulnerable container images.
- Invalid Kubernetes manifests.
- Insecure Kubernetes configurations.
- Exposed secrets.
- Missing automated security checks.

DevSecFlow aims to centralize these checks in a single workflow
and prevent non-compliant configurations from progressing
through the CI/CD pipeline.

## 1.3 Main Objective

Provide an automated validation workflow that analyzes project
configurations, identifies security issues, evaluates custom
policies, and returns a PASS or FAIL decision.

# 2. Scope

## 2.1 Included in the MVP

- Local project submission.
- Dockerfile analysis.
- Container image vulnerability analysis.
- Kubernetes manifest validation.
- Kubernetes security misconfiguration analysis.
- Custom security policy evaluation.
- Centralized PASS / FAIL decision.
- JSON and HTML report generation.
- REST API using FastAPI.
- Dashboard using Streamlit.
- Analysis history using SQLite.
- Automated tests.
- GitHub Actions CI integration.

## 2.2 Future Extensions

- GitHub repository integration.
- Kubernetes deployment automation.
- Helm chart integration.
- Jenkins pipeline integration.
- Advanced monitoring.
- Role-based access control.
- Multi-user support.

# 3. Functional Requirements

## FR-01: Project Input

The system shall accept a local project directory
containing Docker and/or Kubernetes configuration files.

The system shall verify the submitted directory before analysis.

## FR-02: Docker Analysis

The system shall detect Dockerfiles and analyze them
using Hadolint.

The system shall identify relevant configuration issues,
including insecure or non-recommended practices.

## FR-03: Container Image Analysis

The system shall use Trivy to scan container images
for known vulnerabilities.

## FR-04: Kubernetes Analysis

The system shall detect Kubernetes YAML manifests
and validate their structure using Kubeconform.

## FR-05: Kubernetes Security Analysis

The system shall analyze Kubernetes configurations
for security misconfigurations using Trivy.

## FR-06: Policy Engine

The system shall evaluate scanner findings against
custom security policies.

Each policy shall define:
- A unique identifier.
- A description.
- A severity.
- A condition.
- A blocking or non-blocking behavior.

## FR-07: Decision Engine

The system shall produce one of two final decisions:

- PASS: no blocking policy has been violated.
- FAIL: at least one blocking policy has been violated.

Warnings shall be reported without necessarily blocking
the pipeline.

## FR-08: Reporting

The system shall generate structured JSON reports
and human-readable HTML reports.

Reports shall include:
- Project identification.
- Scan date.
- Tools executed.
- Findings.
- Severity levels.
- Policy evaluation.
- Final decision.

## FR-09: Dashboard

The dashboard shall allow users to:
- Submit a local project for analysis.
- Start an analysis.
- View findings.
- View the final decision.
- Consult previous analysis reports.

## FR-10: CI Integration

The platform shall expose a command-line or API interface
that allows CI pipelines to execute an analysis.

A failed decision shall return a non-zero exit status
so that the pipeline can stop.

# 4. Non-Functional Requirements

## NFR-01: Modularity

The application shall separate API, scanners, policies,
decision logic, reporting, and persistence.

## NFR-02: Maintainability

Each major component shall be independently testable.

## NFR-03: Security

The platform shall:
- Validate input paths.
- Avoid executing submitted project code.
- Use controlled subprocess execution.
- Apply execution timeouts.
- Avoid logging secrets.
- Restrict access to submitted project files.

## NFR-04: Reliability

Scanner failures shall be distinguished from successful
scans with zero findings.

An incomplete analysis shall not be silently considered PASS.

## NFR-05: Portability

The application shall support containerized execution
and deployment on a Linux environment.

## NFR-06: Observability

The application shall log important events and errors
to facilitate debugging and maintenance.

# 5. Main Use Cases

## UC-01: Analyze a Project

1. User submits a local project.
2. System validates the project path.
3. System discovers supported configuration files.
4. System executes the relevant scanners.
5. System collects scanner results.
6. Policy Engine evaluates the findings.
7. Decision Engine calculates PASS or FAIL.
8. System generates reports.
9. System stores the analysis history.

## UC-02: Review an Analysis

1. User opens the dashboard.
2. User selects an analysis.
3. System displays findings and severity levels.
4. System displays the policy evaluation.
5. System displays the final decision.

## UC-03: Stop a CI Pipeline

1. GitHub Actions triggers DevSecFlow.
2. DevSecFlow analyzes the project.
3. Policy Engine evaluates the results.
4. Decision Engine returns PASS or FAIL.
5. CI continues or stops according to the result.

# 6. Acceptance Criteria

The MVP shall be considered functional when:

- A valid local project can be submitted.
- Dockerfiles can be detected and analyzed.
- Kubernetes manifests can be detected and validated.
- Scanner results are correctly collected.
- Custom policies can be evaluated.
- Blocking findings produce FAIL.
- Non-blocking findings produce warnings.
- Scanner execution failures are not treated as PASS.
- JSON and HTML reports are generated.
- Analysis history can be retrieved.
- Automated tests cover the main components.
- GitHub Actions can execute the validation workflow.

# 7. Technical Constraints

- Python is the primary backend language.
- FastAPI provides the REST API.
- Streamlit provides the dashboard.
- SQLite provides initial persistence.
- Docker provides containerization.
- Kubernetes/K3s provides orchestration.
- Helm is planned for deployment packaging.
- GitHub Actions provides initial CI automation.

# 8. Project Development Strategy

Development shall follow incremental milestones:

1. Requirements and architecture.
2. Backend foundation.
3. Docker analysis.
4. Kubernetes analysis.
5. Policy Engine.
6. Decision Engine.
7. Reporting.
8. Dashboard.
9. Testing and CI integration.
10. Containerization and Kubernetes deployment.

Each milestone shall include implementation,
testing, and documentation.
