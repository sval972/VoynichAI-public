import json
import sqlite3
import unittest
from tools.campaign_native_comparison import collect


class NativeGuardTests(unittest.TestCase):
    def test_partial_openers_and_unreadable_sealed_row(self):
        db=sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE loci(folio_group,page,split,source_id,locus_type,record_json)")
        manifest={"f1":{"split":"train","pages":["f1r"]},"f2":{"split":"test","pages":["f2r"]}}
        schema=dict(locus_type="P0",locator="+",invalid_locus=False,line_analysis_exclusions=[],inline_annotations=[],
                    flags=[],boundaries=["certain"],segments=["aa"],line_analysis_eligible=False,strict_tokens=None)
        for i in range(1,4):
            r=dict(schema,page="f1r",locus_number=i)
            if i==1:
                r.update(strict_tokens=["aa","y","da"],line_analysis_eligible=True)
            db.execute("INSERT INTO loci VALUES('f1','f1r','train','ZL','P0',?)",(json.dumps(r),))
        db.execute("INSERT INTO loci VALUES('f2','f2r','test','ZL','P0','not valid JSON')")
        req=[dict(page="f1r",ordinal=1,witness="ZL",words=3)]
        book=collect(db,manifest,req,[dict(witness="ZL",page="f1r",anchor=0)],"ZL")
        self.assertEqual(book,{("f1r",1):["aa","y","da"],("f1r",2):["aa"],("f1r",3):["aa"]})
