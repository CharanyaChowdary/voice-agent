import json
from pathlib import Path

from src.schemas import Conversation


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "sample_calls.jsonl"


def main():
    print("=" * 60)
    print("VoiceGuard AI - Conversation Validation")
    print("=" * 60)

    valid_count = 0
    invalid_count = 0

    with DATA_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                data = json.loads(line)
                conversation = Conversation.from_dict(data)

                print(
                    f"[VALID] {conversation.call_id} | "
                    f"Events: {len(conversation.events)}"
                )

                valid_count += 1

            except (ValueError, TypeError) as error:
                print(
                    f"[INVALID] Line {line_number} | {error}"
                )

                invalid_count += 1

    print("-" * 60)
    print(f"Total calls: {valid_count + invalid_count}")
    print(f"Valid conversations: {valid_count}")
    print(f"Invalid conversations: {invalid_count}")


if __name__ == "__main__":
    main()
