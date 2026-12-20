# Data Contracts Design

## 1. Purpose

This document defines the data structures exchanged between
GateSpec components.

Data contracts establish clear boundaries between the API,
application services, scanning infrastructure, policy engine,
and decision engine.

They help ensure consistent data validation, serialization, and
communication throughout the system.

## 2. AnalysisRequest

### 2.1 Purpose

`AnalysisRequest` represents a request to analyze a local
project.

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

When a custom policy path is provided, GateSpec validates that
configuration before evaluating policies.

### 2.5 Responsibility Boundaries

- **Data validation:** checks that request fields have valid
  types and expected structure.
- **Application layer:** verifies filesystem conditions,
  resolves paths, and coordinates the analysis workflow.
- **Infrastructure layer:** handles filesystem access and
  policy-file loading.
- **Policy Engine:** evaluates findings against validated
  policies.

The request contract does not determine which scanners must run.
Scanner applicability and execution are handled by project
discovery and the scan orchestration process.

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

It is the main output contract returned by the application
layer.

### 4.2 Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `analysis_id` | UUID | Yes | Unique identifier of the analysis. |
| `project_name` | String | Yes | Name of the analyzed project. |
| `started_at` | Datetime | Yes | Date and time when the analysis started. |
| `completed_at` | Datetime or None | No | Date and time when the analysis completed. |
| `scanner_results` | List[ScanResult] | Yes | Results of the scanner executions. |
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

Available scanner results and findings should be preserved for
diagnostic and reporting purposes.

The Decision Engine remains responsible for determining whether
the final analysis outcome is PASS, FAIL, or ERROR.

### 4.5 Responsibility Boundaries

- **Application layer:** assembles the consolidated analysis result.
- **Scanner infrastructure:** provides scanner execution results.
- **Normalization component:** produces normalized findings.
- **Policy Engine:** produces policy evaluations.
- **Decision Engine:** produces the final decision.
- **Reporting components:** consume `AnalysisResult` to generate reports.

## 5. ScanResult

### Purpose

The `ScanResult` contract represents the execution result of a
security scanner. It provides a normalized structure
independently of the scanner implementation or its output
format.

### Fields

| Field | Type | Description |
|---|---|---|
| `scanner` | String | Scanner identifier |
| `status` | Enum | Scanner execution status |
| `findings` | List of Finding | Normalized findings |
| `exit_code` | Integer or null | External process exit code, when available |
| `duration_ms` | Integer | Execution duration in milliseconds |
| `error_message` | String or null | Execution error description |
| `metadata` | Object | Additional execution information |

### Execution statuses

The status must be one of the following values:

- `SUCCESS`: Scanner execution completed and results were collected.
  Findings may be empty or non-empty.
- `FAILED`: Scanner execution failed.
- `TIMEOUT`: Scanner execution exceeded its configured timeout.
- `PARTIAL`: Scanner execution produced incomplete or unreliable results.
- `SKIPPED`: Scanner execution was intentionally or unexpectedly
  omitted. Applicability and execution requirements are determined
  separately by the Scan Orchestrator.

### Validation rules

1. `findings` must always be a list, even when no findings are available.
2. An empty findings list must not be used to represent a failed execution.
3. `exit_code` must be null when no external process exit code is available.
4. `duration_ms` must be non-negative.
5. `error_message` must be null when no execution error occurred.
6. `metadata` may contain supplementary execution information but must not
   expose secrets or uncontrolled amounts of raw scanner output.
7. `SUCCESS` describes successful scanner execution, not the security
   approval of the analyzed project.
8. A `SKIPPED` result does not automatically indicate an analysis error.
   The Scan Orchestrator must provide the applicability and execution
   requirement context needed by the Decision Engine.
9. A non-applicable scanner may be skipped without causing an analysis error.
10. A required and applicable scanner that is unexpectedly skipped
    must cause an ERROR decision.

### Responsibility boundaries

- Scanner adapters produce `ScanResult` objects.
- The orchestrator collects and coordinates scanner results.
- The normalization layer provides standardized `Finding` objects.
- The Policy Engine evaluates findings against configured policies.
- The Decision Engine determines the final analysis decision.

`ScanResult` must not contain policy evaluations or the final
analysis decision. These responsibilities belong to separate
components.

## 6. PolicyEvaluation

### Purpose

The `PolicyEvaluation` contract represents the result of
evaluating a security policy against normalized findings.

It provides a structured explanation of whether a policy was
violated, not violated, or skipped.

The Policy Engine produces these results, and the Decision
Engine uses them to determine the final analysis decision.

### Fields

| Field | Type | Description |
|---|---|---|
| `policy_id` | String | Identifier of the evaluated policy. |
| `finding_id` | String or null | Identifier of the related finding, when applicable. |
| `outcome` | Enum | Evaluation outcome: VIOLATED, NOT_VIOLATED, or SKIPPED. |
| `action` | Enum | Configured policy action: BLOCK or WARN. |
| `reason` | String | Explanation of the evaluation outcome. |

### Evaluation outcomes

The outcome must be one of the following values:

- `VIOLATED`: The finding matches the policy conditions.
- `NOT_VIOLATED`: The policy was evaluated but its conditions
  were not satisfied.
- `SKIPPED`: The policy was not evaluated, for example because
  it is disabled or not applicable.

### Evaluation rules

1. Each result must reference an existing policy through `policy_id`.
2. When `finding_id` is not null, it must reference an existing finding.
3. A `VIOLATED` result must reference a finding.
4. A `NOT_VIOLATED` result may reference a finding or use null
   when no finding belongs to the policy category.
5. A `SKIPPED` result must explain why the evaluation was omitted.
6. The `action` must match the action configured in the referenced policy.
7. The configured action only has an effect when the outcome is `VIOLATED`.
8. The `reason` must provide a meaningful explanation of the result.
9. Incomplete or unreliable scanner results must not be interpreted
   as successful policy evaluation.

### Evaluation scope

- Each enabled policy is evaluated only against findings
  belonging to its configured category.
- When a severity is configured, the finding severity must also match
  for the policy to be violated.
- A category-matching finding with a different severity produces
  a `NOT_VIOLATED` result.
- When no finding belongs to the policy category, one
  `NOT_VIOLATED` result with a null `finding_id` may be produced,
  provided the required scanner inputs completed successfully.
- Disabled policies produce a `SKIPPED` result.
- If required scanner inputs are incomplete or unreliable,
  the policy evaluation must not be considered successful.
  The affected evaluation must be marked as `SKIPPED` with
  an explicit reason.
- The Decision Engine must produce an `ERROR` decision when
  required scanner execution is incomplete or unreliable.

### Responsibility boundaries

- The Policy Engine produces `PolicyEvaluation` objects.
- The Decision Engine consumes these results to determine
  the final analysis decision.
- The Reporting component uses them to explain policy outcomes.

`PolicyEvaluation` must not contain the final analysis decision.
That responsibility belongs to the Decision Engine.
