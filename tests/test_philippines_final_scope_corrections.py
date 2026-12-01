"""Authoritative Philippine recurring-date corrections and immutable source indexes."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tool"))
from market_expansion import build_expansion_records, reviewed_philippines_date_corrections
from market_wave10 import load_wave10
from market_wave13 import load_wave13


class PhilippineScopeCorrectionsTest(unittest.TestCase):
    def test_exactly_two_authority_date_changes_without_mutating_sources(self):
        corrections = reviewed_philippines_date_corrections()
        self.assertEqual(len(corrections), 2)
        original = {x["id"]: x for x in [*load_wave10(), *load_wave13()]}
        built = {x["id"]: x for x in build_expansion_records()}
        for oid, correction in corrections.items():
            self.assertEqual(original[oid]["recurrenceRules"], [correction["originalRule"]])
            self.assertEqual(built[oid]["recurrenceRules"], [correction["correctedRule"]])
            self.assertTrue(any(
                item["url"] == correction["officialSourceUrl"]
                for item in built[oid]["sources"]
            ))
        self.assertEqual(
            built["ph-w10-philippine-department-of-education-founding-anniversary"]["recurrenceRules"],
            [{"kind": "FIXED_DATE", "month": 6, "day": 23}],
        )
        self.assertEqual(
            built["ph-w13-volunteerism-month-philippines"]["recurrenceRules"],
            [{"kind": "FIXED_RANGE", "startMonth": 12, "startDay": 1,
              "endMonth": 12, "endDay": 31}],
        )


if __name__ == "__main__":
    unittest.main()
