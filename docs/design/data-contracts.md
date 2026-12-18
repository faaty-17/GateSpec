à# Data Contracts Design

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

## 4. AnalysisResult

### 4.1 Purpose

`AnalysisResult` represents the consolidated output of a
GateSpec analysis.

It gathers scanner execution results, normalized findings,
policy evaluations, and the final security decision.

It is the main output contract returned by the application layer.

### 4.2 Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `analysis_id` | UUID | Yes | Unique identifier of the analysis. |
| `project_name` | String | Yes | Name of the analyzed project. |
| `started_at` | Datetime | Yes | Date and time when the analysis started. |
| `completed_at` | Datetime or None | No | Date and time when the analysis completed. |
| `scanner_results` | List[ScannerResult] | Yes | Results of the scanner executions. |
| `findings` | List[Finding] | Yes | Normalized security findings. |
| `policy_evaluations` | List[PolicyEvaluation] | Yes | Results of policy evaluations. |
| `decision` | DecisionResult | Yes | Final analysis decision. |

### 4.3 Design Rules

1. `analysis_id` must uniquely identify each analysis.
2. `project_name` must not expose the absolute project path.
3. `started_at` must be recorded when the analysis begins.
4. `completed_at` remains None while the analysis is running.
5. When an analysis is completed, `completed_at` must be set,
   including when its final decision is ERROR.
6. All scanner execution results must be preserved, including failures.
7. Findings must follow the normalized Finding model.
8. Policy evaluations must follow the Policy model.
9. The final decision must follow the DecisionResult model.
10. The final decision must not be duplicated in another status field.
11. Derived statistics should be calculated from the underlying results.

### 4.4 Incomplete Analysis Handling

An analysis may produce partial results when one or more scanner
executions fail or cannot complete.

Available scanner results and findings should be preserved
for diagnostic and reporting purposes.

The Decision Engine remains responsible for determining whether
the final analysis outcome is PASS, FAIL, or ERROR.

### 4.5 Responsibility Boundaries

- **Application layer:** assembles the consolidated analysis result.
- **Scanner infrastructure:** provides scanner execution results.
- **Normalization component:** produces normalized findings.
- **Policy Engine:** produces policy evaluations.
- **Decision Engine:** produces the final decision.
- **Reporting components:** consume AnalysisResult to generate reports.
