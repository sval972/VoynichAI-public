import unittest
from tools import quartet_measure as m, quartet_replay as a
from tools.quartet_native import complete,RID

def block():
    return [dict(locus_id=f"made.{i}",locus_number=i,locus_type="P0",invalid_locus=False,locator="+",alphabet="Eva-",line_analysis_exclusions=[],flags=[],inline_annotations=[],source_line_start=i,segments=[w],boundaries=[]) for i,w in enumerate(["ara","oto","era","ito","ora","ato","ura","eto"],1)]

class Fixtures(unittest.TestCase):
    def test_overlap_and_repeats(self):
        rows={(v,"g","p"):block() for v in ("IT","ZL")}
        x=m.windows(rows)
        self.assertEqual(x,a.scan(rows))
        self.assertEqual(len(x[0]["AGREE"]),5)
        for words in [("ara","oto","era","ito"),("ara",)*4]:
            self.assertEqual(m.tally(words)[1:4],[0,2,0] if len(set(words))>1 else [0,0,0])
        self.assertEqual(m.tally(("aaa",)*4)[7:10],[2,2,2])
    def test_barriers_and_disagreements(self):
        for change in ({"line_analysis_exclusions":["linked_fragment"]},{"segments":[]},{"boundaries":["uncertain"]},{"locus_type":"La"},{"flags":["drawing_interruption"]}):
            rows={(v,"g","p"):block() for v in ("IT","ZL")}
            rows["IT","g","p"][3].update(change)
            x=m.windows(rows)
            self.assertEqual(x,a.scan(rows))
            self.assertEqual(len(x[0]["AGREE"]),1)
        rows={(v,"g","p"):block() for v in ("IT","ZL")}
        rows["IT","g","p"][3]["segments"]=["aaa"]
        rows["ZL","g","p"][4]["inline_annotations"]=["%"]
        x=m.windows(rows)
        self.assertEqual(x,a.scan(rows)); self.assertEqual(len(x[0]["AGREE"]),1)
    def test_omission_and_audit(self):
        d={("g"+str(g),"p",(i,)):("ara","oto","era","ito") for g in range(12) for i in range(10)}
        sh={g:str(int(g[1:])//2) for g,_,_ in d}
        panels,verdict=m.analyze({"AGREE":d},sh)
        self.assertEqual(panels["AGREE"],a.evaluate(d,sh))
        scores=panels["AGREE"]["scores"]
        self.assertTrue(scores["all"]["passes"])
        self.assertFalse(scores["sheet/0"]["support"])
        self.assertEqual(verdict,"insufficient_support")
    def test_incomplete_release(self):
        text="PROCEED AS FROZEN\n"+RID+"\nMANDATORY CONDITIONS\nNONE"
        self.assertFalse(complete(text.encode()))
        self.assertTrue(complete((text+"\nEND OF COMPLETE REVIEW").encode()))
