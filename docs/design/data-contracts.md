# Data Contracts Design

## 1. Purpose

This document defines the data structures exchanged between
GateSpec components.

Data contracts establish clear boundaries between the API,
application services, scanning infrastructure, policy engine,
and decision engine.

They help ensure consistent data validation, serialization,
and communication throughout the system.

## 2. AnalysisRequest

### 2.1 Purpose

`AnalysisRequest` represents a request to analyze a local project.

It is the input contract received by the application layer
before the analysis workflow begins.

### 2.2 Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `project_path` | Path | Yes | Path to the project directory to analyze. |
| `policy_path` | Path or None | No | Optional path to a custom policy configuration file. |

### 2.3 Validation Rules

The following rules apply:

1. `project_path` must be provided.
2. The project path must resolve to an existing directory.
3. The resolved project path must be validated before analysis.
4. `policy_path`, when provided, must resolve to an existing regular file.
5. The custom policy file must be readable and validated before use.
6. The analysis must remain restricted to the submitted project files.
7. GateSpec must never execute code from the submitted project.

### 2.4 Default Behavior

When `policy_path` is not provided, GateSpec uses its default
policy configuration.

When a custom policy path is provided, GateSpec validates
that configuration before evaluating policies.

### 2.5 Responsibility Boundaries

- **Data validation:** checks that request fields have valid types
  and expected structure.
- **Application layer:** verifies filesystem conditions, resolves
  paths, and coordinates the analysis workflow.
- **Infrastructure layer:** handles filesystem access and
  policy-file loading.
- **Policy Engine:** evaluates findings against validated policies.

The request contract does not determine which scanners must run.
Scanner applicability and execution are handled by project discovery
and the scan orchestration process.

## 3. Design Principles

- Keep request contracts explicit and predictable.
- Separate structural validation from business logic.
- Avoid coupling the domain model to API-specific details.
- Validate filesystem paths before accessing project content.
- Do not execute submitted project code.
