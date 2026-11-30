"""Research-only WHO/UNESCO source registry safety contract."""
import copy
import importlib.util
import json
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tool" / "validate_pr71_pr72_source_recovery.py"
spec = importlib.util.spec_from_file_location("source_recovery", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class InstitutionalRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.who = json.loads(mod.WHO.read_text(encoding="utf-8"))
        self.unesco = json.loads(mod.UNESCO.read_text(encoding="utf-8"))

    def test_exact_source_only_census(self):
        self.assertEqual(len(mod.validate(self.who, "WHO", 5)), 5)
        self.assertEqual(len(mod.validate(self.unesco, "UNESCO", 2)), 2)
        self.assertEqual({row["status"] for row in self.who["records"] + self.unesco["records"]},
                         {"SOURCE_DATE_AUTHENTICATED_NOT_MERGED"})
        self.assertIn("product_merge", self.who["notCertified"])

    def test_institutional_monthly_and_weekday_rules(self):
        who_last = next(row for row in self.who["records"] if row["rule"] == "LAST_WEEKDAY")
        unesco_first = next(row for row in self.unesco["records"] if row["rule"] == "NTH_WEEKDAY")
        self.assertEqual([mod.occurrence(who_last, y) for y in (2026, 2027, 2028)],
                         [date(2026, 1, 25), date(2027, 1, 31), date(2028, 1, 30)])
        self.assertEqual([mod.occurrence(unesco_first, y) for y in (2026, 2027, 2028)],
                         [date(2026, 11, 5), date(2027, 11, 4), date(2028, 11, 2)])

    def test_staged_registry_cannot_claim_publication_or_certificate(self):
        doc = copy.deepcopy(self.who)
        doc["records"][0]["status"] = "PUBLISHED"
        with self.assertRaisesRegex(ValueError, "no release"):
            mod.validate(doc, "WHO", 5)
        doc = copy.deepcopy(self.who)
        doc["notCertified"] = ["human_review"]
        with self.assertRaisesRegex(ValueError, "contract"):
            mod.validate(doc, "WHO", 5)

    def test_source_domain_and_duplicate_names_fail_closed(self):
        doc = copy.deepcopy(self.unesco)
        doc["records"][0]["source"] = "https://www.unesco.org.attacker.invalid/research"
        with self.assertRaisesRegex(ValueError, "HTTPS source"):
            mod.validate(doc, "UNESCO", 2)
        doc = copy.deepcopy(self.unesco)
        doc["records"][1]["name"] = doc["records"][0]["name"]
        with self.assertRaisesRegex(ValueError, "count/identity"):
            mod.validate(doc, "UNESCO", 2)

    def test_wrong_recurring_rule_is_not_inferred(self):
        row = copy.deepcopy(next(x for x in self.unesco["records"] if x["rule"] == "NTH_WEEKDAY"))
        row["day"] = 6
        with self.assertRaisesRegex(ValueError, "unexpected first-weekday"):
            mod.occurrence(row, 2026)


if __name__ == "__main__":
    unittest.main()
