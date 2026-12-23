from PIL import Image,ImageDraw
import unittest
from tools.campaign_conditional_controls import arrange
from tools.campaign_copy_bounds import measure
from tools.campaign_specimens import feature
from tools.campaign_finite_support import admitted,VOCAB
from tools.campaign_recovery_report import interval


class DiagnosticTests(unittest.TestCase):
    def test_exact_language_constraints_and_small_trial_interval(self):
        self.assertEqual(len(VOCAB),664)
        self.assertTrue(admitted("oo","coordinate"))
        self.assertFalse(admitted("yy","coordinate"))
        self.assertFalse(admitted("v","abbreviate"))
        self.assertAlmostEqual(interval(10,10)[0],.025**.1)
    def test_conditioned_schedule_checks_all_output(self):
        schedule=[("p","A",2),("q","B",1),("p","A",1)]
        self.assertEqual(arrange(["a","b","c","d"],["A","A","A","B"],schedule),
                         [("p",["a","b"]),("q",["d"]),("p",["c"])])
        with self.assertRaises(ValueError):
            arrange(["a"],["A"],schedule)

    def test_omitted_starts_and_disjoint_line_pairs(self):
        rows=[dict(group="g",page="p",ordinal=i,words=["start","a","b","c","d"]) for i in (1,2,3)]
        report=measure(rows)
        self.assertEqual((report["pairs"],report["targets"]),(1,4))
        self.assertEqual(report["summary"]["ordered_one_edit"]["mean"],1.)

    def test_blank_image_and_filled_leaf_shape(self):
        im=Image.new("RGB",(120,120),"white")
        self.assertIsNone(feature(im))
        ImageDraw.Draw(im).ellipse((23,20,80,89),fill="green")
        self.assertEqual(len(feature(im)),11)
