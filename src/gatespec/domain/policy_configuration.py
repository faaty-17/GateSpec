from pydantic import BaseModel, ConfigDict, model_validator

from gatespec.domain.policy import Policy


class PolicyConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policies: list[Policy]

    @model_validator(mode="after")
    def validate_unique_policy_ids(self):
        policy_ids = [policy.id for policy in self.policies]

        if len(policy_ids) != len(set(policy_ids)):
            raise ValueError("Policy identifiers must be unique.")

        return self
