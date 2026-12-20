
# GateSpec — Policy Model Design

## 1. Purpose

The Policy Model defines how security policies are represented and configured in GateSpec.

It provides a declarative mechanism for expressing security requirements independently of scanner implementations.

## 2. Design Objectives

- Declarative policy configuration.
- Separation between policy definition and evaluation.
- Configurable blocking and warning actions.
- Consistent evaluation across different scanners.
- Extensibility for additional policy conditions.
- Validation of policy configurations before execution.
- Traceability of policy evaluation results.

## 3. Policy Structure

Each policy contains:

| Field | Type | Required | Description |
|---|---|---|---|
| id | String | Yes | Unique policy identifier. |
| name | String | Yes | Human-readable policy name. |
| description | String | No | Explanation of the policy. |
| enabled | Boolean | Yes | Indicates whether the policy is active. |
| category | Enum | Yes | Finding category targeted by the policy. |
| severity | Enum | No | Severity targeted by the policy. |
| action | Enum | Yes | Action applied when the policy matches. |

## 4. Supported Categories

Initial categories:

- VULNERABILITY
- MISCONFIGURATION
- SECRET
- LINT
- SCHEMA

## 5. Severity Levels

Policies may target:

- INFO
- LOW
- MEDIUM
- HIGH
- CRITICAL
- UNKNOWN

When severity is omitted, the policy applies to all severity levels within its category.

## 6. Policy Actions

Two actions are initially supported:

### BLOCK

A matching finding produces a blocking policy violation.

### WARN

A matching finding produces a non-blocking warning.

The Policy Engine reports these results but does not calculate the final analysis decision.

## 7. Policy Evaluation Rules

The Policy Engine evaluates each enabled policy against normalized findings.

Evaluation follows these principles:

1. Disabled policies are excluded from policy evaluation and enforcement. Their status must be recorded as `SKIPPED` in the evaluation results for traceability.
2. A policy is evaluated only against compatible finding categories.
3. If severity is specified, it must match the finding severity.
4. If all configured conditions match, the policy is considered violated.
5. BLOCK produces a blocking violation.
6. WARN produces a non-blocking warning.
7. A finding that matches no policy does not automatically create a violation.

The initial implementation uses exact category and severity matching.

More advanced operators and conditions may be introduced later.

## 8. Policy Configuration Format

Policies are defined using YAML.

Example:

```yaml
policies:
  - id: POL-001
    name: Block critical vulnerabilities
    description: Prevent deployment when critical vulnerabilities are detected.
    enabled: true
    category: VULNERABILITY
    severity: CRITICAL
    action: BLOCK

  - id: POL-002
    name: Warn on high vulnerabilities
    enabled: true
    category: VULNERABILITY
    severity: HIGH
    action: WARN

  - id: POL-003
    name: Block exposed secrets
    enabled: true
    category: SECRET
    action: BLOCK

  - id: POL-004
    name: Block invalid Kubernetes manifests
    enabled: true
    category: SCHEMA
    action: BLOCK
```

## 9. Policy Evaluation Result

Each evaluation result should identify:

- Policy identifier.
- Related finding identifier.
- Evaluation outcome.
- Applied action.
- Explanation of the result.

The evaluation outcome must distinguish between:

- VIOLATED: Policy conditions matched a finding.
- NOT_VIOLATED: Policy conditions did not match.
- SKIPPED: Policy was disabled or not applicable.

## 10. Validation Requirements

Before evaluation, GateSpec must validate policy configuration.

Validation must reject:

- Missing policy identifiers.
- Duplicate policy identifiers.
- Invalid categories.
- Invalid severity values.
- Invalid actions.
- Incorrect field types.
- Malformed YAML configuration.

Invalid policy configuration must produce an explicit error and must not silently disable security checks.

## 11. Policy Engine Responsibilities

The Policy Engine is responsible for:

1. Loading policy configurations.
2. Validating policy definitions.
3. Receiving normalized findings.
4. Evaluating enabled policies.
5. Producing structured evaluation results.
6. Reporting blocking violations and warnings.

It must remain independent of scanner-specific output formats.

## 12. Initial Scope

The initial implementation supports:

- YAML-based policy configuration.
- Category matching.
- Exact severity matching.
- BLOCK and WARN actions.
- Policy validation.
- Structured evaluation results.

Advanced conditions, custom expressions, exceptions, and policy inheritance are future extensions.
