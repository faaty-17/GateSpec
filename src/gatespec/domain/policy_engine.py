from gatespec.domain.finding import Finding
from gatespec.domain.policy import Policy
from gatespec.domain.policy_configuration import PolicyConfiguration
from gatespec.domain.policy_evaluation import (
    EvaluationOutcome,
    PolicyEvaluation,
)


class PolicyEngine:
    """Evaluates security policies against normalized findings."""

    def evaluate(
        self,
        configuration: PolicyConfiguration,
        findings: list[Finding],
    ) -> list[PolicyEvaluation]:
        evaluations = []

        for policy in configuration.policies:

            if not policy.enabled:
                evaluations.append(
                    PolicyEvaluation(
                        policy_id=policy.id,
                        finding_id=None,
                        outcome=EvaluationOutcome.SKIPPED,
                        action=policy.action,
                        reason="Policy is disabled and was not evaluated.",
                    )
                )
                continue

            matching_findings = [
                finding
                for finding in findings
                if self._matches(policy, finding)
            ]

            if not matching_findings:
                evaluations.append(
                    PolicyEvaluation(
                        policy_id=policy.id,
                        finding_id=None,
                        outcome=EvaluationOutcome.NOT_VIOLATED,
                        action=policy.action,
                        reason=(
                            "No finding matched the policy category "
                            "and severity criteria."
                        ),
                    )
                )
                continue

            for finding in matching_findings:
                evaluations.append(
                    PolicyEvaluation(
                        policy_id=policy.id,
                        finding_id=finding.id,
                        outcome=EvaluationOutcome.VIOLATED,
                        action=policy.action,
                        reason=(
                            "Finding matches the policy category "
                            "and severity criteria."
                        ),
                    )
                )

        return evaluations

    @staticmethod
    def _matches(policy: Policy, finding: Finding) -> bool:
        if policy.category != finding.category:
            return False

        if (
            policy.severity is not None
            and policy.severity != finding.severity
        ):
            return False

        return True
