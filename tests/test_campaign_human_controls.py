import unittest
from tools.campaign_human_controls import human_lines, matched, statistics


class EmpiricalControlTests(unittest.TestCase):
    def test_complete_line_only(self):
        rows,loss=human_lines(b"aaa b a\ntext ? aa\n___\n")
        self.assertEqual(len(rows),1)
        self.assertEqual(sum(loss.values()),2)
        s=statistics([r[1] for r in rows])
        self.assertEqual((s["first_minus_interior"],s["last_minus_interior"]),(2,0))

    def test_common_mask_and_no_reuse(self):
        doc=[(1,["a"]*4),(2,["a"]*3),(3,["a"]*4)]
        a={3:["one"],4:["two","three"]};b={4:["four"]}
        human,models,lost=matched(doc,{"a":a,"b":b},1)
        self.assertEqual(len(human),1)
        self.assertEqual(lost,[2,3])
        self.assertEqual(models["b"],["four"])
