from pathlib import Path

import yaml
from pydantic import ValidationError

from gatespec.domain.policy_configuration import PolicyConfiguration


class PolicyConfigurationError(Exception):
    """Raised when a policy configuration cannot be loaded or validated."""


def load_policy_configuration(
    file_path: str | Path,
) -> PolicyConfiguration:
    path = Path(file_path)

    if not path.exists():
        raise PolicyConfigurationError(
            f"Policy configuration file does not exist: {path}"
        )

    if not path.is_file():
        raise PolicyConfigurationError(
            f"Policy configuration path is not a regular file: {path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise PolicyConfigurationError(
            f"Unable to read or parse policy configuration: {path}"
        ) from exc

    try:
        return PolicyConfiguration.model_validate(data)

    except ValidationError as exc:
        raise PolicyConfigurationError(
            f"Invalid policy configuration: {path}"
        ) from exc
