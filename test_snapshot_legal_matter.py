import unittest
from datetime import date
from snapshot_legal_matter import follow_up_status, snapshot_document

class DeadlineDecisionTest(unittest.TestCase):
    def test_due_today_is_follow_up_and_future_is_monitor(self) -> None:
        today = date(2026, 8, 10)
        matter = {"matter_id": "matter-1", "client": "Acme", "intake": "Contract review", "deadline": today}
        self.assertEqual(snapshot_document(matter, "signed/contract.pdf", today)["deadline_status"], "follow_up")
        matter["deadline"] = date(2026, 8, 11)
        self.assertEqual(follow_up_status(matter["deadline"], today), "monitor")

if __name__ == "__main__":
    unittest.main()
