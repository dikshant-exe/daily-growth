import tempfile
import unittest
from datetime import date
from pathlib import Path

import daily_runner


class DailyRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.daily = self.root / "daily"
        self.daily.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_creates_two_to_four_projects_for_each_missing_day(self):
        created = daily_runner.create_backlog(
            self.root, date(2027, 1, 3), lookback_days=3
        )
        by_day = {}
        for day, name in created:
            by_day.setdefault(day, set()).add(name)

        self.assertEqual(
            set(by_day), {"2027-01-01", "2027-01-02", "2027-01-03"}
        )
        for names in by_day.values():
            self.assertGreaterEqual(len(names), 2)
            self.assertLessEqual(len(names), 4)

        ordered_days = sorted(by_day)
        for index, day in enumerate(ordered_days):
            recent = set()
            for previous_day in ordered_days[max(0, index - 3):index]:
                recent.update(by_day[previous_day])
            self.assertFalse(by_day[day] & recent)

    def test_repeated_run_is_idempotent(self):
        first = daily_runner.create_backlog(
            self.root, date(2027, 1, 2), lookback_days=2
        )
        second = daily_runner.create_backlog(
            self.root, date(2027, 1, 2), lookback_days=2
        )
        self.assertGreater(len(first), 0)
        self.assertEqual(second, [])

    def test_repairs_a_partial_project_without_overwriting_existing_source(self):
        day = self.daily / "2027-01-02"
        existing_name = sorted(daily_runner.PROJECTS)[0]
        project = day / existing_name
        project.mkdir(parents=True)
        source = project / "main.py"
        source.write_text("# keep this exact file\n", encoding="utf-8")

        daily_runner.create_backlog(self.root, date(2027, 1, 2), lookback_days=1)

        self.assertEqual(
            source.read_text(encoding="utf-8"), "# keep this exact file\n"
        )
        self.assertTrue((project / "README.md").is_file())
        self.assertEqual(
            len(daily_runner.project_names_for_day(self.daily, date(2027, 1, 2))),
            daily_runner.random.Random("2027-01-02").randint(2, 4),
        )

    def test_uses_first_tracked_date_not_an_arbitrary_old_history(self):
        (self.daily / "2026-12-03.md").write_text("Original starting note\n")
        created = daily_runner.create_backlog(
            self.root, date(2027, 1, 2), lookback_days=90
        )
        days = {day for day, _name in created}
        self.assertIn("2026-12-03", days)
        self.assertIn("2027-01-02", days)
        self.assertNotIn("2026-10-05", days)

    def test_manifest_contains_only_new_entries(self):
        manifest = self.root / "generated.tsv"
        created = daily_runner.create_backlog(
            self.root, date(2027, 1, 2), lookback_days=1, manifest_path=manifest
        )
        rows = manifest.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(rows), len(created))
        for row, (day, name) in zip(rows, created):
            self.assertEqual(row, f"{day}\t{name}")


if __name__ == "__main__":
    unittest.main()
