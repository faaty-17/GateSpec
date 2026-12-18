# GateSpec — Core Engine Architecture

## 1. Purpose

This document defines the internal software architecture of the
GateSpec Core Engine.

The Core Engine contains the main security analysis workflow and
must operate independently of user interfaces such as FastAPI
and Streamlit.

## 2. Architectural Style

GateSpec will initially follow a Modular Monolith architecture.

The application will be implemented as a single Python application
organized into modules with clearly defined responsibilities.

Microservices are outside the initial scope.

The architecture separates business logic, application
orchestration, and technical integrations.

## 3. Architectural Layers

### 3.1 Domain Layer

The Domain Layer contains the core business concepts and rules.

It includes:

- Finding Model.
- Scanner Result Model.
- Policy Model.
- Policy Evaluation.
- Decision Model.
- Decision Rules.

Responsibilities:

- Define business entities and data structures.
- Enforce domain-level validation rules.
- Evaluate security policies.
- Determine final analysis decisions.

The Domain Layer must not depend on external scanners,
FastAPI, Streamlit, Docker, or database implementations.

### 3.2 Application Layer

The Application Layer coordinates the execution of security analyses.

It includes:

- Analysis Service.
- Project Discovery.
- Scan Orchestrator.
- Analysis Workflow.

Responsibilities:

- Coordinate the analysis lifecycle.
- Determine which scans must be executed.
- Coordinate scanner execution.
- Pass results through normalization and policy evaluation.
- Request the final decision.
- Return a consolidated analysis result.

The Application Layer must not contain scanner-specific
output parsing or user interface logic.

### 3.3 Infrastructure Layer

The Infrastructure Layer implements technical integrations.

It includes:

- Hadolint Adapter.
- Trivy Adapter.
- Kubeconform Adapter.
- YAML Policy Loader.
- External Process Execution.
- Future SQLite Repository.

Responsibilities:

- Execute external scanning tools safely.
- Parse scanner-specific output.
- Convert external data into application-compatible results.
- Load policy configuration.
- Provide persistence implementations when required.

Infrastructure components must respect the contracts
defined by the application and domain layers.

## 4. Dependency Rules

The architecture follows dependency inversion.

- The Domain Layer must remain independent.
- The Application Layer may depend on Domain abstractions.
- Infrastructure implements interfaces required by the Application
  and Domain layers.
- Infrastructure details must not leak into business rules.
- User interfaces must communicate with the Application Layer
  rather than implementing business logic themselves.

Dependencies must be explicit and testable.

## 5. Core Analysis Workflow

The initial analysis workflow follows these steps:

1. Receive an analysis request.
2. Validate the submitted project location.
3. Discover supported infrastructure files.
4. Determine applicable and required scanners.
5. Execute scanners through their adapters.
6. Collect scanner execution results.
7. Normalize detected findings.
8. Load and validate security policies.
9. Evaluate policies against normalized findings.
10. Generate the final decision.
11. Produce a consolidated analysis result.

An analysis must not receive PASS when required checks
are incomplete or unreliable.

## 6. Scanner Integration

Each external scanner must be integrated through a dedicated adapter.

The adapter is responsible for:

- Preparing the scanner command.
- Executing the external process safely.
- Enforcing execution timeouts.
- Capturing standard output and standard error.
- Interpreting scanner-specific exit codes.
- Parsing scanner-specific output.
- Producing the common scanner result structure.

The Scan Orchestrator coordinates adapters without
depending on their internal parsing implementations.

## 7. Component Boundaries

The following responsibilities must remain separated:

- Project Discovery identifies supported files.
- Scan Orchestrator coordinates scanner execution.
- Scanner Adapters integrate external tools.
- Finding Normalizer converts raw findings into the common model.
- Policy Engine evaluates configured security policies.
- Decision Engine determines PASS, FAIL, or ERROR.
- Reporting generates analysis reports.
- Database components manage persistence.

No component should silently take ownership of another
component's responsibilities.

## 8. Interface Independence

The Core Engine must be usable without FastAPI or Streamlit.

Future interfaces will call application services:

- FastAPI will expose analysis operations through REST endpoints.
- Streamlit will provide a user-facing dashboard.
- CLI integration will support automated CI/CD execution.

These interfaces must reuse the same Core Engine rather than
implementing separate security analysis workflows.

## 9. Testing Principles

The architecture must support testing at different levels.

- Domain logic must be testable without external tools.
- Application workflows must be testable with mocked adapters.
- Scanner adapters must be tested independently.
- Integration tests must validate interactions between components.
- End-to-end tests must validate complete analysis workflows.

External scanner availability must not be required for every
unit test.

## 10. Initial Implementation Scope

The initial implementation will prioritize:

1. Domain models and validation.
2. Project Discovery.
3. Scanner Adapter contracts.
4. Scanner execution and orchestration.
5. Finding Normalization.
6. Policy Engine.
7. Decision Engine.
8. Analysis Service.
9. Report generation.

FastAPI, Streamlit, and database persistence will be
introduced in later implementation stages.
