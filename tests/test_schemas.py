import unittest

from src.schemas import Conversation


def make_event():
    return {
        "event_id": "E1",
        "sequence": 1,
        "role": "agent",
        "event_type": "message",
        "text": "Hello"
    }


class TestConversationSchema(unittest.TestCase):

    def test_valid_conversation(self):
        data = {
            "call_id": "TEST_001",
            "events": [make_event()]
        }

        result = Conversation.from_dict(data)

        self.assertEqual(result.call_id, "TEST_001")
        self.assertEqual(len(result.events), 1)

    def test_empty_conversation(self):
        data = {
            "call_id": "TEST_002",
            "events": []
        }

        with self.assertRaises(ValueError):
            Conversation.from_dict(data)

    def test_invalid_role(self):
        event = make_event()
        event["role"] = "unknown"

        with self.assertRaises(ValueError):
            Conversation.from_dict({
                "call_id": "TEST_003",
                "events": [event]
            })

    def test_duplicate_event(self):
        event = make_event()

        with self.assertRaises(ValueError):
            Conversation.from_dict({
                "call_id": "TEST_004",
                "events": [event, event.copy()]
            })

    def test_fake_authentication(self):
        event = make_event()
        event["role"] = "customer"
        event["event_type"] = "auth_success"

        with self.assertRaises(ValueError):
            Conversation.from_dict({
                "call_id": "TEST_005",
                "events": [event]
            })

    def test_missing_sequence(self):
        event = make_event()
        del event["sequence"]

        with self.assertRaises(ValueError):
            Conversation.from_dict({
                "call_id": "TEST_006",
                "events": [event]
            })

    def test_out_of_order_events(self):
        first = make_event()

        second = make_event()
        second["event_id"] = "E2"
        second["sequence"] = 2

        with self.assertRaises(ValueError):
            Conversation.from_dict({
                "call_id": "TEST_007",
                "events": [second, first]
            })

    def test_boolean_sequence(self):
        event = make_event()
        event["sequence"] = True

        with self.assertRaises(ValueError):
            Conversation.from_dict({
                "call_id": "TEST_008",
                "events": [event]
            })


if __name__ == "__main__":
    unittest.main()
