import json
from pathlib import Path

from src.schemas import Conversation
from src.policy_engine import PolicyEngine


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "sample_calls.jsonl"

POLICY_FILE = BASE_DIR / "config" / "policies.json"


def main():

    print("=" * 60)
    print("VoiceGuard AI - Safety Policy Engine")
    print("=" * 60)

    engine = PolicyEngine(POLICY_FILE)

    print(f"Policy version: {engine.version}")
    print(f"Active policies: {len(engine.policies)}")
    print("-" * 60)

    total_calls = 0
    flagged_calls = 0
    no_match_calls = 0
    invalid_calls = 0
    total_violations = 0

    with DATA_FILE.open("r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            total_calls += 1

            try:

                data = json.loads(line)

                conversation = Conversation.from_dict(data)

                violations = engine.evaluate_conversation(
                    conversation
                )

                if violations:

                    flagged_calls += 1
                    total_violations += len(violations)

                    print(
                        f"\n[FLAGGED] {conversation.call_id}"
                    )

                    for violation in violations:

                        print(
                            f"  Policy: {violation.policy_id}"
                        )

                        print(
                            f"  Severity: "
                            f"{violation.severity.value}"
                        )

                        print(
                            f"  Event: {violation.event_id}"
                        )

                        print(
                            f"  Reason: {violation.description}"
                        )

                else:

                    no_match_calls += 1

                    print(
                        f"\n[NO POLICY MATCH] "
                        f"{conversation.call_id}"
                    )

            except (ValueError, TypeError) as error:

                invalid_calls += 1

                print(
                    f"\n[INVALID] Line {line_number}: "
                    f"{error}"
                )

    print("\n" + "=" * 60)
    print("POLICY AUDIT SUMMARY")
    print("=" * 60)

    print(f"Total calls: {total_calls}")
    print(f"Flagged calls: {flagged_calls}")
    print(f"No policy match: {no_match_calls}")
    print(f"Invalid calls: {invalid_calls}")
    print(f"Total violations: {total_violations}")


if __name__ == "__main__":
    main()
