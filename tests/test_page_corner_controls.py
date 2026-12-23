import unittest
from PIL import Image
import numpy as np
from src.imaging.page_corner_controls import corner_boxes,check_annotation

class PageCornerTests(unittest.TestCase):
    def test_source_coordinates(self):
        boxes=corner_boxes(801,603);self.assertEqual(boxes,[('top_left',[0,0,192,192]),('top_right',[609,0,801,192]),('bottom_left',[0,411,192,603]),('bottom_right',[609,411,801,603])])

    def test_exact_corner_pixels(self):
        a=np.random.default_rng(175003).integers(0,256,(227,315,3),dtype=np.uint8);im=Image.fromarray(a)
        for name,(x0,y0,x1,y1) in corner_boxes(315,227):np.testing.assert_array_equal(np.asarray(im.crop((x0,y0,x1,y1))),a[y0:y1,x0:x1])

    def test_exact_minimum_duplicates_retained(self):
        boxes=corner_boxes(192,192);self.assertEqual(len(boxes),4);self.assertEqual([b for name,b in boxes],[[0,0,192,192]]*4)

    def test_invalid_size(self):
        for w,h,s in ((191,192,192),(192,191,192),(20001,192,192),(192,192,0),(192,192,2049),(192.,192,192),(True,192,1)):
            with self.assertRaises(ValueError):corner_boxes(w,h,s)

    def record(self):return dict(visible_writing_or_marks=False,edge_binding_or_outside_paper=False,faint_or_undecidable=False,apparently_writing_free_paper=True,rationale='Provisional visual review only.',independent_adjudication=False)

    def test_uncertainty_cannot_be_blank(self):
        for key in ('visible_writing_or_marks','edge_binding_or_outside_paper','faint_or_undecidable'):
            a=self.record();a[key]=True
            with self.assertRaises(ValueError):check_annotation(a)

    def test_overlapping_uncertainty_preserved(self):
        a=self.record();a.update(apparently_writing_free_paper=False,visible_writing_or_marks=True,faint_or_undecidable=True);self.assertEqual(check_annotation(a),a)

    def test_gold_claim_rejected(self):
        a=self.record();a['independent_adjudication']=True
        with self.assertRaises(ValueError):check_annotation(a)

    def test_incomplete_record_rejected(self):
        a=self.record();a.pop('faint_or_undecidable')
        with self.assertRaises(ValueError):check_annotation(a)

    def test_unqualified_record_rejected(self):
        a=self.record();a['apparently_writing_free_paper']=False
        with self.assertRaises(ValueError):check_annotation(a)

    def test_no_mutation(self):
        a=self.record();old=a.copy();b=check_annotation(a);b['rationale']='Changed copy';self.assertEqual(a,old)

if __name__=='__main__':unittest.main()
