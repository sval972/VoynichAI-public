import json
import sqlite3
import unittest

from src.corpus.campaign_atlas import index_atlas
from tools.campaign_atlas_images import safe_label
from tools.campaign_atlas_repetitions import inventory


class AtlasTests(unittest.TestCase):
    def test_caption_repeats_need_two_distinct_leaves_and_clear_readings(self):
        pages = {"r": "one", "v": "one", "s": "two"}
        rows = []
        for page in pages:
            witnesses = [dict(source_id=w, strict_tokens=["o"], flags=[], alternatives=[],
                              invalid_locus=False) for w in ("ZL", "IT")]
            rows.append(dict(page=page, inscription_id=page, witnesses=witnesses))
        owners = {"r": "vessel1", "v": "vessel2"}
        result = inventory(rows, pages, owners, "agreed")
        self.assertEqual(result["cross_leaf_types"], 1)
        self.assertEqual(result["independent_owner_types"], 0)
        owners["s"] = "vessel3"
        self.assertEqual(inventory(rows, pages, owners, "agreed")["independent_owner_types"], 1)
        rows[-1]["witnesses"][0]["alternatives"] = ["a"]
        self.assertEqual(inventory(rows, pages, owners, "agreed")["cross_leaf_types"], 0)

    def test_spread_denied_if_any_side_sealed_or_unresolved(self):
        m = {"f1":{"split":"validation","pages":["f1r1","f1v"]},"f2":{"split":"test","pages":["f2r"]}}
        self.assertTrue(safe_label("1r (part) and 1v", m))
        self.assertFalse(safe_label("1v and 2r", m))
        self.assertFalse(safe_label("1v and unknown", m))

    def test_manifest_on_both_axes_and_witness_union(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE loci(folio_group,page,split,source_id,transcriber,locus_type,locus_id,record_json)")
        manifest = {"f1":{"split":"train","pages":["f1r","f1v"]},"f2":{"split":"test","pages":["f2r"]}}
        cols = ("source_sha256","transcriber","locator","raw_text","flags","invalid_locus","boundaries",
                "strict_tokens","alternatives","source_line_start","source_line_end")
        for src in ["ZL","IT"]:
            r = dict.fromkeys(cols)
            r.update(source_id=src,page="f1r",locus_type="Lz",locus_id="f1r.1",page_variables={"I":"Z"})
            db.execute("INSERT INTO loci VALUES(?,?,?,?,?,?,?,?)", ("f1","f1r","train",src,"","Lz","f1r.1",json.dumps(r)))
        for g,p,s in [("f2","f2r","test"),("f1","f2r","train"),("f1","f1r","test")]:
            db.execute("INSERT INTO loci VALUES(?,?,?,?,?,?,?,?)",(g,p,s,"ZL","","Lz","bad","invalid json"))
        pages, rows = index_atlas(db,manifest)
        self.assertEqual(len(pages),2)
        self.assertTrue(pages[1]["section_uncertain"])
        self.assertEqual(len(rows),1)
        self.assertEqual([w["source_id"] for w in rows[0]["witnesses"]],["IT","ZL"])
        self.assertIsNone(rows[0]["owner"])
