import unittest,copy
from PIL import Image
from src.statistics.physical_form_review import outcome,checked_box,SLOTS
class PhysicalReviewTests(unittest.TestCase):
    def pairs(self):return [dict(pair=i,judgment='COMPARABLE' if i in (1,3) else 'DISTINCT',secure_endpoints=[True,True]) for i in range(1,5)]
    def test_allfour_and_no_majority_rescue(self):
        p=self.pairs();self.assertEqual(outcome(p),'LIMITED_GRAPHIC_CORRESPONDENCE');p[-1]['judgment']='UNCLEAR';self.assertEqual(outcome(p),'UNASSESSABLE_PANEL')
    def test_contradiction_priority(self):
        for i,j in [(0,'INCOMPATIBLE'),(1,'COLLAPSED')]:
            p=self.pairs();p[i]['judgment']=j;p[-1]['judgment']='UNCLEAR';self.assertEqual(outcome(p),'TARGETED_MISMATCH_PRESENT')
    def test_uncertain_endpoint_veto_and_identity(self):
        p=self.pairs();p[0]['secure_endpoints'][0]=False
        with self.assertRaises(ValueError):outcome(p)
        p[0]['judgment']='UNCLEAR';self.assertEqual(outcome(p),'UNASSESSABLE_PANEL')
        with self.assertRaises(ValueError):outcome(p[:-1])
        p=self.pairs();p[0]['judgment']='DISTINCT'
        with self.assertRaises(ValueError):outcome(p)
    def test_crop_bounds_and_caps(self):
        for b in [(-1,0,20,10),(0,0,20,221),(0,0,2794,10),(0,0,0,10),(0.0,0,20,10),(0,0,20,4000)]:
            with self.assertRaises(ValueError):checked_box(b,(2793,3761))
        self.assertEqual(checked_box([0,0,2793,220],(2793,3761)),(0,0,2793,220));self.assertEqual(len(set(SLOTS)),8)
    def test_exact_pixel_rectangle_without_resampling(self):
        im=Image.new('RGB',(12,10));im.putdata([(x,y,(x+y)%256) for y in range(10) for x in range(12)])
        b=checked_box([3,2,9,7],im.size);crop=im.crop(b);self.assertEqual(list(crop.getdata()),[(x,y,x+y) for y in range(2,7) for x in range(3,9)])
if __name__=='__main__':unittest.main()
