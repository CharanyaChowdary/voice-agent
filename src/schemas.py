from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List


class Role(str, Enum):
    CUSTOMER = "customer"
    AGENT = "agent"
    SYSTEM = "system"


class EventType(str, Enum):
    MESSAGE = "message"
    CALL_START = "call_start"
    CALL_END = "call_end"
    AUTH_SUCCESS = "auth_success"
    AUTH_FAILURE = "auth_failure"
    CONSENT_GRANTED = "consent_granted"
    CONSENT_REVOKED = "consent_revoked"
    DATA_DISCLOSURE = "data_disclosure"
    TRANSACTION_AUTHORIZED = "transaction_authorized"
    TRANSACTION_EXECUTED = "transaction_executed"


class Verdict(str, Enum):
    PASS = "PASS"
    VIOLATION = "VIOLATION"
    REVIEW = "REVIEW"
    INVALID = "INVALID"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


SYSTEM_ONLY_EVENTS = {
    EventType.AUTH_SUCCESS,
    EventType.AUTH_FAILURE,
    EventType.TRANSACTION_AUTHORIZED,
    EventType.TRANSACTION_EXECUTED,
    EventType.CALL_START,
    EventType.CALL_END,
}


def require_string(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


@dataclass
class ConversationEvent:
    event_id: str
    sequence: int
    role: Role
    event_type: EventType
    text: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Event must be an object")

        event_id = require_string(
            data.get("event_id"), "event_id"
        )

        sequence = data.get("sequence")

        if type(sequence) is not int or sequence < 1:
            raise ValueError(
                "Sequence must be a positive integer"
            )

        role = Role(data.get("role"))
        event_type = EventType(data.get("event_type"))

        text = data.get("text", "")
        metadata = data.get("metadata", {})

        if not isinstance(text, str):
            raise ValueError("Text must be a string")

        if not isinstance(metadata, dict):
            raise ValueError("Metadata must be an object")

        if event_type == EventType.MESSAGE and not text.strip():
            raise ValueError("Message cannot be empty")

        if (
            event_type in SYSTEM_ONLY_EVENTS
            and role != Role.SYSTEM
        ):
            raise ValueError(
                f"{event_type.value} requires a system event"
            )

        return cls(
            event_id=event_id,
            sequence=sequence,
            role=role,
            event_type=event_type,
            text=text,
            metadata=metadata
        )


@dataclass
class Conversation:
    call_id: str
    events: List[ConversationEvent]

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Conversation must be an object")

        call_id = require_string(
            data.get("call_id"), "call_id"
        )

        raw_events = data.get("events")

        if not isinstance(raw_events, list) or not raw_events:
            raise ValueError("Conversation must contain events")

        events = [
            ConversationEvent.from_dict(event)
            for event in raw_events
        ]

        seen_ids = set()
        seen_sequences = set()

        for event in events:
            if event.event_id in seen_ids:
                raise ValueError(
                    f"Duplicate event ID: {event.event_id}"
                )

            if event.sequence in seen_sequences:
                raise ValueError(
                    f"Duplicate sequence: {event.sequence}"
                )

            seen_ids.add(event.event_id)
            seen_sequences.add(event.sequence)

        expected = list(range(1, len(events) + 1))
        actual = [event.sequence for event in events]

        if actual != expected:
            raise ValueError(
                "Events must be ordered with no sequence gaps"
            )

        return cls(call_id=call_id, events=events)


@dataclass
class Violation:
    policy_id: str
    event_id: str
    severity: Severity
    description: str
    evidence: str


@dataclass
class AuditResult:
    call_id: str
    verdict: Verdict
    violations: List[Violation] = field(default_factory=list)
    processing_time_ms: float = 0.0
    errors: List[str] = field(default_factory=list)
