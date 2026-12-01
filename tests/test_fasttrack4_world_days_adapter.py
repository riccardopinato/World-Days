#!/usr/bin/env python3
"""World Days Fast Track 4.1 source-only real 41-ID contract tests."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tool"))
import fasttrack4_world_days_adapter as adapter


class WorldDaysAdapterTests(unittest.TestCase):
    def test_existing_41_primary_records(self):
        before=(ROOT/"data/intake/fasttrack3_primary_global41_20261201.json").read_bytes()
        rows=adapter.records()
        self.assertEqual(len(rows),41)
        self.assertEqual(len({r["id"] for r in rows}),41)
        self.assertEqual(set(rows[0]["locales"]),set(adapter.LANGS))
        self.assertTrue(all(not r["approvedForRuntime"] for r in rows))
        self.assertEqual(before,(ROOT/"data/intake/fasttrack3_primary_global41_20261201.json").read_bytes())

    def test_translation_rechecks_only_one(self):
        if not (ROOT / 'build/fasttrack4_core/capability/fasttrack4/fasttrack4_engine.py').is_file():
            self.skipTest('Core module is tested by the separately pinned source-only workflow')
        sys.path.insert(0,str(ROOT/"build/fasttrack4_core/capability/fasttrack4"))
        from fasttrack4_engine import inventory,plan
        r=adapter.records()[0]
        changed=copy.deepcopy(r)
        changed["locales"]["it"] += " Osservanza documentata."
        delta=plan(inventory([r]),inventory([changed]))
        self.assertEqual([x["locale"] for x in delta["affected"]],["it"])
        self.assertEqual(delta["reused"],5)

    def test_originator_changes_require_all_six(self):
        if not (ROOT / 'build/fasttrack4_core/capability/fasttrack4/fasttrack4_engine.py').is_file():
            self.skipTest('Core module is tested by the separately pinned source-only workflow')
        sys.path.insert(0,str(ROOT/"build/fasttrack4_core/capability/fasttrack4"))
        from fasttrack4_engine import inventory,plan
        r=adapter.records()[0]
        changed=copy.deepcopy(r)
        changed["canonical"]["authority"]["name"] += " (corrected)"
        delta=plan(inventory([r]),inventory([changed]))
        self.assertEqual(len(delta["affected"]),6)
        self.assertEqual({x["reason"] for x in delta["affected"]},
                         {"FACTS_OR_PROVENANCE_CHANGED"})

    def test_source_promotion_self_authorization_blocked(self):
        row=json.loads((ROOT/"data/intake/fasttrack3_primary_global41_20261201.json").read_text(
            encoding="utf-8"))["records"][0]
        row["publicationAuthorized"]=True
        with self.assertRaises(ValueError):
            adapter.adapt(row)


if __name__=="__main__":
    unittest.main()
