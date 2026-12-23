import unittest
from collections import Counter
from itertools import product

from tools import reader_vote_model as frozen
from tools.reader_vote_replay import examine, panel, votes


class IndependentVoteAudit(unittest.TestCase):
    def test_whole_word_grades(self):
        for forms in (("cthar","ckhar"), ("pat","pot"), ("s","sh")):
            for reference in (*forms,"cphar","pit","po","s","tot",None):
                with self.subTest(forms=forms, reference=reference):
                    self.assertEqual(examine(*forms,reference)[2],
                                     frozen.compare_word(*forms,reference))

    def test_folds_and_decisions(self):
        forms = (("cthar","ckhar"), ("pat","pot"), ("s","sh"), ("alg","olg"))
        events, book = {}, {}
        for s,k in product(range(5),range(4)):
            sheet = str(s)
            it,zl = forms[k]
            pair,edge,_ = examine(it,zl,None)
            answer = ("IT","neither",None,"ZL","ZL")[(s+2*k)%5]
            events[f"{s}-{k}"] = dict(sheet=sheet,split="toy",pair=pair,edge=edge,
                                      IT=it,ZL=zl,grade=answer)
            book.setdefault(sheet,Counter())[forms[(k+s)%4][s%2]] += s+k
        for unanimous in (False,True):
            if unanimous:
                for r in events.values():
                    r["grade"] = "ZL"
            p = votes(events,book)
            for i,row in events.items():
                train = [(r,r["grade"]) for r in events.values() if r["sheet"] != row["sheet"]]
                self.assertEqual(p[i][1],frozen.predict(row,train,book))
            truth = {i:r["grade"] for i,r in events.items()}
            self.assertEqual(panel(events,p)[0],frozen.summarize(p,truth))

    def test_unavailable_and_both_wrong_remain_in_denominator(self):
        examples = [("a","IT",None),("a",None,"IT"),("b","neither","neither"),
                    ("b","IT","ZL"),("b",None,None)]
        events, predictions = {}, {}
        for i,(s,y,a) in enumerate(examples):
            events[i] = dict(sheet=s,pair=("s","t"),split="toy",grade=y)
            predictions[i] = [s,dict(call=a,class_tie=["IT","ZL"])]
        summary, strata, _ = panel(events,predictions)
        self.assertEqual(summary["total"], 5)
        self.assertEqual(set(strata["all"].values()), {1})
        self.assertEqual(len(strata["all"]),5)


if __name__ == "__main__":
    unittest.main()
