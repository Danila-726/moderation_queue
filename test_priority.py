import unittest
from datetime import datetime, timezone

from priority import Complaint, prioritize_complaints


class PrioritizationTests(unittest.TestCase):
    def test_groups_complaints_and_uses_highest_priority(self):
        early = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
        late = datetime(2026, 11, 29, 9, 10, tzinfo=timezone.utc)
        complaints = [
            Complaint(1, 101, 2, "spam", early),
            Complaint(2, 102, 3, "insult", early),
            Complaint(3, 101, 3, "personal_data", late),
        ]

        cards = prioritize_complaints(complaints)
        actual = [
            (card.publication_id, card.priority, card.complaint_count)
            for card in cards
        ]

        self.assertEqual(actual, [(101, "P1", 2), (102, "P2", 1)])
        self.assertEqual(cards[0].first_submitted_at, early)
        self.assertIn("персональных данных", cards[0].explanation)

    def test_equal_priority_sorts_by_time_then_publication_id(self):
        early = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
        late = datetime(2026, 11, 29, 9, 10, tzinfo=timezone.utc)
        complaints = [
            Complaint(1, 101, 2, "spam", late),
            Complaint(2, 103, 3, "spam", early),
            Complaint(3, 102, 3, "other", early),
        ]

        cards = prioritize_complaints(complaints)

        self.assertEqual([card.publication_id for card in cards], [102, 103, 101])

    def test_empty_input_returns_empty_queue(self):
        self.assertEqual(prioritize_complaints([]), [])

    def test_rejects_unknown_category(self):
        submitted_at = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
        complaint = Complaint(1, 101, 2, "unknown", submitted_at)

        with self.assertRaisesRegex(ValueError, "Неизвестная категория"):
            prioritize_complaints([complaint])

    def test_rejects_timestamp_without_timezone(self):
        complaint = Complaint(1, 101, 2, "spam", datetime(2026, 11, 29, 9, 0))

        with self.assertRaisesRegex(ValueError, "без часового пояса"):
            prioritize_complaints([complaint])