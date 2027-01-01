import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import reproduce


class AggregateChecks(unittest.TestCase):
    def setUp(self):
        self.tables = reproduce.load(reproduce.DATA)
        self.scenarios, self.gaps, self.warnings = self.tables

    def test_release_and_primary_comparison(self):
        self.assertEqual(tuple(map(len, self.tables)), (51, 7, 42))
        reproduce.validate(*self.tables)
        text = io.StringIO()
        with redirect_stdout(text):
            reproduce.report(*self.tables)
        self.assertIn("| Affected vehicles | 311 | 182 | -129 |", text.getvalue())
        self.assertIn("| Mean balanced recall | 65.78% | 61.76% | -4.02 pp |", text.getvalue())
        self.assertIn("| 6 | 227698 | 1014 | 10064 | 218648 | -9050 |", text.getvalue())
        self.assertIn("| 12 | 217630 | 927 | 10256 | 208301 | -9329 |", text.getvalue())

    def test_lagged_setting_requires_lagged_reference(self):
        row = self.scenarios["hold4_lag3"]
        row["mean_change_pp"] = row["mean"] - self.scenarios["base"]["mean"]
        with self.assertRaisesRegex(ValueError, "hold4_lag3: mean recall change"):
            reproduce.validate(*self.tables)

    def test_vehicle_and_cell_transitions(self):
        for field in ("rescued", "resolved_zero"):
            with self.subTest(field=field):
                row = self.scenarios["hold4_6"]
                row[field] += 1
                with self.assertRaisesRegex(ValueError, "hold4_6: baseline"):
                    reproduce.validate(*self.tables)
                row[field] -= 1

    def test_missed_late_includes_overdue(self):
        self.scenarios["hold1_expiry"]["missed_late"] -= 1
        with self.assertRaisesRegex(ValueError, "late misses"):
            reproduce.validate(*self.tables)

    def test_common_overdue_denominator(self):
        self.scenarios["hold1_3"]["overdue_pct"] += 0.01
        with self.assertRaisesRegex(ValueError, "overdue percentage"):
            reproduce.validate(*self.tables)

    def test_gap_bound_across_tables(self):
        self.gaps[6]["forced_cells"] += 1
        with self.assertRaisesRegex(ValueError, "forced failures"):
            reproduce.validate(*self.tables)

    def test_warning_balance_and_percentage(self):
        row = self.warnings["paired_24", 12]
        row["lost"] += 1
        with self.assertRaisesRegex(ValueError, "warning changes"):
            reproduce.validate(*self.tables)
        row["timely"] -= 1
        with self.assertRaisesRegex(ValueError, "warning percentage"):
            reproduce.validate(*self.tables)

    def test_malformed_rows(self):
        for content, reason in (
            ("a,1\na,2", "duplicate row"),
            ("a,NaN", "invalid mean"),
            ("a,2,3", "wrong row width"),
            ("a", "wrong row width"),
        ):
            with self.subTest(content=content):
                csv_text = io.StringIO("setting,mean\n" + content)
                with patch.object(Path, "open", return_value=csv_text):
                    with self.assertRaisesRegex(ValueError, reason):
                        reproduce.read_table(Path("example.csv"), "setting mean", ("setting",))


if __name__ == "__main__":
    unittest.main()
