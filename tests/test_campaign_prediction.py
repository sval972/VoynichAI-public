from copy import deepcopy
import sqlite3
import json
import unittest

from src.statistics.campaign_prediction import evaluate_fold, predict, section_divergence
from tools.campaign_development_layout import opening_coordinates


def invented():
    return [dict(group=str(g),fold=g%2,page=str(g),ordinal=i,words=["qaa","y","q","y"],
                 start=i==1,end=i==0,section=str(g%2),hand="1",**{"class":"AB"[g//2%2]})
            for g in range(8) for i in range(4)]


class PredictionTests(unittest.TestCase):
    def test_absence_and_known_symmetric_groups(self):
        rows = invented()
        values,support,_ = predict(rows)
        self.assertIsNone(values[14])
        self.assertEqual(values[16],0)
        self.assertAlmostEqual(values[17],0)
        self.assertAlmostEqual(values[18],0)
        self.assertGreater(values[19],0)
        self.assertEqual(support[19]["events"],64)
        self.assertEqual(support[25]["groups"],8)
        with self.assertRaises(ValueError):
            evaluate_fold(rows,rows)

    def test_no_comparable_hand_and_length_stratum(self):
        rows = deepcopy(invented())
        for r in rows:
            r["hand"]=r["section"]
        self.assertEqual(section_divergence(rows),(None,0))

    def test_opener_can_use_clear_word_on_otherwise_uncertain_line(self):
        db=sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE development(g,p,split)")
        db.execute("INSERT INTO development VALUES('f1','f1r','train')")
        db.execute("CREATE TABLE loci(folio_group,page,split,source_id,locus_type,record_json)")
        for i in range(4):
            r=dict(source_id="ZL",page="f1r",folio_group="f1",locus_number=i+1,locus_type="P0",locator="@",
                   invalid_locus=False,line_analysis_exclusions=["uncertain_space"],inline_annotations=["$"] if i==0 else [],
                   flags=["uncertain_space"],segments=["aaa","?","z"],boundaries=["certain","uncertain"])
            db.execute("INSERT INTO loci VALUES('f1','f1r','train','ZL','P0',?)",(json.dumps(r),))
        db.execute("INSERT INTO loci VALUES('f2','f2r','test','ZL','P0','invalid json')")
        self.assertEqual(len(opening_coordinates(db)),1)
