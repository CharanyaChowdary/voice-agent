import json
import re
import unicodedata

from dataclasses import dataclass
from pathlib import Path
from typing import List, Pattern, Set

from src.schemas import (
    Conversation,
    ConversationEvent,
    Role,
    Severity,
    Violation
)


@dataclass
class Policy:
    policy_id: str
    name: str
    description: str
    severity: Severity
    roles: Set[Role]
    patterns: List[Pattern]


def normalize_text(text: str) -> str:
    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Remove invisible formatting characters
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Cf"
    )

    # Convert to lowercase
    text = text.casefold()

    # Remove unnecessary whitespace
    text = " ".join(text.split())

    return text


class PolicyEngine:

    def __init__(self, policy_path):
        self.policy_path = Path(policy_path)
        self.version = ""
        self.policies = self.load_policies()

    def load_policies(self) -> List[Policy]:

        with self.policy_path.open(
            "r", encoding="utf-8"
        ) as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Invalid policy configuration")

        self.version = config["version"]

        raw_policies = config["policies"]

        if not isinstance(raw_policies, list):
            raise ValueError("Policies must be a list")

        policies = []
        seen_ids = set()

        for item in raw_policies:

            policy_id = item["id"]

            if policy_id in seen_ids:
                raise ValueError(
                    f"Duplicate policy ID: {policy_id}"
                )

            seen_ids.add(policy_id)

            if type(item["enabled"]) is not bool:
                raise ValueError(
                    f"Invalid enabled value: {policy_id}"
                )

            if not item["enabled"]:
                continue

            if not item["patterns"]:
                raise ValueError(
                    f"No patterns defined: {policy_id}"
                )

            roles = {Role(role) for role in item["roles"]}

            if not roles:
                raise ValueError(
                    f"No roles defined: {policy_id}"
                )

            compiled_patterns = [
                re.compile(pattern)
                for pattern in item["patterns"]
            ]

            policy = Policy(
                policy_id=policy_id,
                name=item["name"],
                description=item["description"],
                severity=Severity(item["severity"]),
                roles=roles,
                patterns=compiled_patterns
            )

            policies.append(policy)

        return policies

    def evaluate_event(
        self, event: ConversationEvent
    ) -> List[Violation]:

        violations = []

        if not event.text.strip():
            return violations

        normalized_text = normalize_text(event.text)

        for policy in self.policies:

            if event.role not in policy.roles:
                continue

            for pattern in policy.patterns:

                match = pattern.search(normalized_text)

                if match:

                    violation = Violation(
                        policy_id=policy.policy_id,
                        event_id=event.event_id,
                        severity=policy.severity,
                        description=policy.description,
                        evidence=(
                            f"Matched policy "
                            f"{policy.policy_id} "
                            f"in event {event.event_id}"
                        )
                    )

                    violations.append(violation)

                    # One violation per policy per event
                    break

        return violations

    def evaluate_conversation(
        self, conversation: Conversation
    ) -> List[Violation]:

        violations = []

        for event in conversation.events:

            event_violations = self.evaluate_event(event)

            violations.extend(event_violations)

        return violations
