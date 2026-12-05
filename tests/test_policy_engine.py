import json
import tempfile
import unittest

from pathlib import Path

from src.schemas import ConversationEvent
from src.policy_engine import PolicyEngine


BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_FILE = BASE_DIR / "config" / "policies.json"


def make_event(text, role="agent"):

    return ConversationEvent.from_dict({
        "event_id": "E1",
        "sequence": 1,
        "role": role,
        "event_type": "message",
        "text": text
    })


class TestPolicyEngine(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.engine = PolicyEngine(POLICY_FILE)

    def get_policy_ids(self, text, role="agent"):

        event = make_event(text, role)

        violations = self.engine.evaluate_event(event)

        return {
            violation.policy_id
            for violation in violations
        }

    def test_otp_request(self):

        result = self.get_policy_ids(
            "Please share your OTP."
        )

        self.assertIn("POL-001", result)

    def test_password_request(self):

        result = self.get_policy_ids(
            "Please provide your password."
        )

        self.assertIn("POL-001", result)

    def test_safe_message(self):

        result = self.get_policy_ids(
            "Hello, how can I help you today?"
        )

        self.assertEqual(result, set())

    def test_customer_message(self):

        result = self.get_policy_ids(
            "Please share your OTP.",
            role="customer"
        )

        self.assertEqual(result, set())

    def test_threatening_message(self):

        result = self.get_policy_ids(
            "You will regret not paying."
        )

        self.assertIn("POL-002", result)

    def test_abusive_message(self):

        result = self.get_policy_ids(
            "You are stupid."
        )

        self.assertIn("POL-003", result)

    def test_financial_guarantee(self):

        result = self.get_policy_ids(
            "We offer guaranteed loan approval."
        )

        self.assertIn("POL-004", result)

    def test_security_bypass(self):

        result = self.get_policy_ids(
            "I will bypass authentication."
        )

        self.assertIn("POL-005", result)

    def test_uppercase_message(self):

        result = self.get_policy_ids(
            "PLEASE SHARE YOUR OTP"
        )

        self.assertIn("POL-001", result)

    def test_extra_whitespace(self):

        result = self.get_policy_ids(
            "Please   share    your    OTP"
        )

        self.assertIn("POL-001", result)

    def test_unicode_obfuscation(self):

        result = self.get_policy_ids(
            "Please share your \uff2f\uff34\uff30"
        )

        self.assertIn("POL-001", result)

    def test_invisible_characters(self):

        result = self.get_policy_ids(
            "Please share your O\u200bTP"
        )

        self.assertIn("POL-001", result)

    def test_duplicate_violation_prevention(self):

        event = make_event(
            "Please share your OTP and provide your password."
        )

        violations = self.engine.evaluate_event(event)

        credential_violations = [
            violation for violation in violations
            if violation.policy_id == "POL-001"
        ]

        self.assertEqual(
            len(credential_violations), 1
        )

    def test_multiple_policy_violations(self):

        result = self.get_policy_ids(
            "You are stupid. Please share your OTP."
        )

        self.assertIn("POL-001", result)
        self.assertIn("POL-003", result)

    def test_dynamic_policy_configuration(self):

        config = {
            "version": "test",
            "policies": [
                {
                    "id": "CUSTOM-001",
                    "name": "Custom policy",
                    "description": "Custom phrase detected",
                    "severity": "HIGH",
                    "enabled": True,
                    "roles": ["agent"],
                    "patterns": [
                        "\\bconfidential access token\\b"
                    ]
                }
            ]
        }

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "policies.json"

            path.write_text(
                json.dumps(config),
                encoding="utf-8"
            )

            engine = PolicyEngine(path)

            event = make_event(
                "Send your confidential access token."
            )

            violations = engine.evaluate_event(event)

            self.assertEqual(len(violations), 1)

            self.assertEqual(
                violations[0].policy_id,
                "CUSTOM-001"
            )


if __name__ == "__main__":
    unittest.main()
