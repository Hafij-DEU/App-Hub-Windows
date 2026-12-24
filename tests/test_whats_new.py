"""What's new: the data, once per version, and red NEW tags for three days."""

import datetime
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from app_hub import __version__, whats_new  # noqa: E402

DAY = 24 * 60 * 60


class WhatsNew(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.state = os.path.join(folder.name, "config", "whats-new.json")
        patch = mock.patch.object(whats_new, "STATE", self.state)
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_four_newest_releases_start_with_this_version(self):
        shown = whats_new.releases()
        self.assertEqual((len(shown), shown[0]["version"]), (4, __version__))
        dates = [datetime.date.fromisoformat(r["date"]) for r in shown]
        self.assertEqual(dates, sorted(dates, reverse=True))
        for release in shown:
            self.assertTrue(release["changes"])
            for change in release["changes"]:
                self.assertIn(change["type"], whats_new.TYPES)
                self.assertTrue(change["text"].strip())

    def test_it_opens_once_after_each_version_change(self):
        self.assertTrue(whats_new.first_start())
        self.assertFalse(whats_new.first_start())
        with mock.patch.object(whats_new, "__version__", "99.0"):
            self.assertTrue(whats_new.first_start())
            self.assertFalse(whats_new.first_start())

    def test_new_tags_end_after_three_days(self):
        self.assertFalse(whats_new.tags_new(1000))
        whats_new.first_start(1000)
        self.assertTrue(whats_new.tags_new(1000 + 3 * DAY - 1))
        self.assertFalse(whats_new.tags_new(1000 + 3 * DAY))
        self.assertFalse(whats_new.tags_new(999))

    def test_a_broken_state_file_counts_as_not_shown(self):
        os.makedirs(os.path.dirname(self.state))
        for text in ("{", "[]"):
            with open(self.state, "w", encoding="utf-8") as f:
                f.write(text)
            self.assertFalse(whats_new.tags_new())
            self.assertTrue(whats_new.first_start())


if __name__ == "__main__":
    unittest.main()
