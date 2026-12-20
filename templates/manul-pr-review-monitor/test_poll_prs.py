import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import poll_prs


class UpdateIntentTest(unittest.TestCase):
    def test_complete_requires_intent_and_refuses_duplicate_task_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "poller-state.json"
            candidates_path = Path(directory) / "poller-candidates.json"
            candidate = {
                "key": "example/repo#7@head",
                "repository": "example/repo",
                "number": 7,
                "head": "head",
            }
            candidates_path.write_text(json.dumps({"candidates": [candidate]}))

            with patch.object(poll_prs, "POLLER_STATE_PATH", state_path), patch.object(
                poll_prs, "CANDIDATES_PATH", candidates_path
            ):
                with self.assertRaisesRegex(ValueError, "persisted intent"):
                    poll_prs.update_intent(candidate["key"], 11, 12)

                poll_prs.update_intent(candidate["key"])
                poll_prs.update_intent(candidate["key"], 11, 12)

                with self.assertRaisesRegex(ValueError, "already has task IDs"):
                    poll_prs.update_intent(candidate["key"], 13, 14)

                state = json.loads(state_path.read_text())
                intent = state["intents"][candidate["key"]]
                self.assertEqual(intent["rootTaskId"], 11)
                self.assertEqual(intent["childTaskId"], 12)


if __name__ == "__main__":
    unittest.main()
