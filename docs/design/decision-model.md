# GateSpec — Decision Model Design

## 1. Purpose

The Decision Engine determines the final security validation status of an
analysis by combining scanner execution results, normalized findings,
policy evaluation results, and analysis integrity information.

Its purpose is to provide a reliable and deterministic decision before
deployment.

The Decision Engine does not execute scanners, parse scanner-specific
output, or evaluate policy rules itself.

## 2. Design Objectives

The Decision Engine shall:

- Produce a deterministic final analysis status.
- Consider the completion of all required security checks.
- Distinguish blocking policy violations from warnings.
- Prevent incomplete analyses from receiving a PASS status.
- Preserve detected violations even when the final status is ERROR.
- Provide clear reasons explaining the final decision.
- Produce a structured result suitable for reports, APIs, and CI/CD.

## 3. Final Decision Statuses

GateSpec supports three final decision statuses.

### PASS

The analysis is considered successful when:

- All required and applicable scanners completed successfully.
- The policy configuration is valid.
- Policy evaluation completed successfully.
- No policy violation with the BLOCK action exists.
- No critical analysis integrity error occurred.

Warnings do not prevent a PASS decision.

### FAIL

The analysis receives FAIL when:

- All required checks completed successfully.
- Policy evaluation completed successfully.
- At least one enabled policy with the BLOCK action was violated.

The analysis is technically complete, but the project does not satisfy
the configured security requirements.

### ERROR

The analysis receives ERROR when GateSpec cannot produce a reliable
security assessment.

Examples include:

- A required scanner failed or timed out.
- A required scan was unexpectedly skipped.
- A required scanner returned an incomplete result.
- The policy configuration is invalid.
- Policy evaluation failed.
- Finding normalization failed.
- An expected scan result is missing.
- Another critical analysis integrity error occurred.

Detected findings and policy violations must remain available in the
analysis report even when the final status is ERROR.

## 4. Decision Priority

The Decision Engine applies the following priority:

1. ERROR
2. FAIL
3. PASS

ERROR has the highest priority because an incomplete analysis cannot
guarantee that all required security checks were performed.

FAIL is returned only when the analysis is sufficiently complete to
support a reliable blocking decision.

PASS is returned only when all required conditions are satisfied.

## 5. Decision Inputs

The Decision Engine receives the following logical inputs.

### 5.1 Scanner Execution Results

The results produced by the Scan Orchestrator and Scanner Adapters.

Each scanner result includes its execution status and relevant metadata.

The Decision Engine must know which scanners were expected and which
were required for the current analysis.

### 5.2 Normalized Findings

The collection of findings produced by the Finding Normalizer.

Findings provide standardized information such as severity, category,
scanner, file path, and remediation guidance.

The Decision Engine does not independently decide whether a finding
is blocking. That responsibility belongs to the Policy Engine.

### 5.3 Policy Evaluation Results

The results produced by the Policy Engine.

They identify violated policies, their configured actions, and any
evaluation errors.

The Decision Engine uses these results to determine whether blocking
violations exist.

### 5.4 Analysis Integrity Information

Information indicating whether all required analysis operations
completed reliably.

This includes missing results, normalization failures, invalid
configuration, and other critical execution errors.

## 6. Scanner Completion Rules

Scanner execution status must be interpreted together with scanner
applicability and requirement information.

- SUCCESS: the scanner completed successfully.
- FAILED: the scanner execution failed.
- TIMEOUT: the scanner exceeded its execution time limit.
- PARTIAL: the scanner produced an incomplete result.
- SKIPPED: the scanner was not executed.

A scanner marked as not applicable may be skipped without causing ERROR.

A required and applicable scanner that is unexpectedly skipped must
cause ERROR.

A failed, timed-out, or partial required scan must cause ERROR.

A scanner that is optional and not executed does not automatically
prevent PASS, provided all required checks are complete.

Scanner-specific exit codes must be interpreted by the corresponding
Scanner Adapter. A non-zero process exit code must not automatically
be treated as an execution failure because some scanners use exit
codes to indicate detected findings.

## 7. Policy Evaluation Rules

The Decision Engine uses the policy evaluation results as follows:

- A violated BLOCK policy contributes to a FAIL decision.
- A violated WARN policy contributes a warning but does not block.
- A policy that is not violated does not affect the final status.
- A skipped policy must be handled according to its evaluation reason.
- An invalid policy configuration or critical evaluation failure
  contributes to an ERROR decision.

The Decision Engine must not treat every detected finding as a
blocking violation.

Only policy evaluation results determine whether a finding violates
a BLOCK or WARN policy.

## 8. Decision Algorithm

The initial decision algorithm follows this order:

1. Validate the integrity of the analysis inputs.
2. Check whether all required and applicable scanner results exist.
3. Check whether required scanner executions completed reliably.
4. Verify that policy evaluation completed successfully.
5. If any critical condition prevents a reliable assessment, return ERROR.
6. Otherwise, check for at least one violated BLOCK policy.
7. If a blocking violation exists, return FAIL.
8. Otherwise, return PASS.

This order ensures that incomplete analysis results cannot produce
a misleading PASS decision.

## 9. Decision Result Structure

The Decision Engine produces a structured result containing:

- analysis_id: unique identifier of the analysis.
- status: PASS, FAIL, or ERROR.
- blocking_violations: violated policies with BLOCK action.
- warnings: violated policies with WARN action.
- scanner_results: scanner execution statuses and relevant details.
- reasons: explanations for the final decision.
- evaluated_policies: summary of policy evaluation outcomes.
- created_at: timestamp of the decision.

The result must preserve enough information to explain and reproduce
the decision.

## 10. CI/CD Exit Codes

GateSpec exposes process exit codes for CI/CD integration.

| Exit code | Meaning |
|---|---|
| 0 | PASS |
| 1 | FAIL |
| 2 | ERROR |

CI/CD pipelines can use these exit codes to determine whether a
deployment stage may continue.

A PASS result allows the pipeline to continue to the next stage.
A FAIL result blocks deployment because of policy violations.
An ERROR result blocks deployment because the analysis is incomplete
or unreliable.

## 11. Responsibilities and Boundaries

The Decision Engine is responsible for:

- Combining scanner and policy evaluation results.
- Applying the final decision rules.
- Determining the final analysis status.
- Collecting decision reasons.
- Producing the structured decision result.

The Decision Engine is not responsible for:

- Executing external security tools.
- Parsing scanner-specific output.
- Normalizing raw scanner findings.
- Defining or modifying security policies.
- Deploying applications or infrastructure.
- Replacing CI/CD pipeline orchestration.

These responsibilities remain assigned to their respective components.

## 12. Initial Scope

The initial implementation will support:

- PASS, FAIL, and ERROR final statuses.
- Required and optional scanner handling.
- Applicable and non-applicable scanner handling.
- BLOCK and WARN policy actions.
- Deterministic decision rules.
- Structured decision results.
- CI/CD exit codes.

Advanced decision customization, risk scoring, and configurable
decision profiles are outside the initial implementation scope.
