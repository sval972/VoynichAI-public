import unittest,copy,io
from PIL import Image
from src.statistics.physical_wrap_feasibility import assess

def panel():
    return dict(source_page='f103r',split='TRAIN',eligible_paragraph=True,rows=[dict(id=f'P{i}',left=[100,106],right=[r,r+6],first_word_width=[80,86],endpoint_secure=True,paragraph_secure=True,first_word_secure=True) for i,r in enumerate((700,700,1000,1000,1000),1)])

class PhysicalWrapTests(unittest.TestCase):
    def test_two_conservative_counterexamples(self):
        z=assess(panel());self.assertEqual(z['outcome'],'COMMON_MARGIN_GREEDY_WRAP_CONTRADICTED');self.assertEqual(z['clear_fits'],2);self.assertEqual((z['gap_allowance'],z['spare_margin']),(46,10))
    def test_uncertainty_only_weakens_clear_fit(self):
        p=panel();p['rows'][0]['right'][1]=950;self.assertEqual(assess(p)['clear_fits'],1);p['rows'][1]['first_word_width'][1]=300;self.assertEqual(assess(p)['outcome'],'NOT_CONTRADICTED_BY_THIS_PANEL')
    def test_unresolved_and_primary_eligibility(self):
        p=panel();p['rows'][4]['first_word_secure']=False;self.assertEqual(assess(p)['outcome'],'COMMON_MARGIN_GREEDY_WRAP_CONTRADICTED');p['rows'][1]['first_word_secure']=False;self.assertEqual(assess(p)['outcome'],'UNASSESSABLE_PANEL');p['eligible_paragraph']=False;self.assertEqual(assess(p)['transitions'],[])
    def test_refuse_wrong_source_or_false_precision(self):
        p=panel();p['source_page']='f105r'
        with self.assertRaises(ValueError):assess(p)
        p=panel();p['rows'][0]['left']=[100,100]
        with self.assertRaises(ValueError):assess(p)
    def test_original_pixel_crop_roundtrip(self):
        im=Image.new('RGB',(23,17));im.putdata([(i%256,(i*7)%256,(i*11)%256) for i in range(391)]);box=(2,3,19,15);crop=im.crop(box);b=io.BytesIO();crop.save(b,format='PNG');b.seek(0);self.assertEqual(Image.open(b).tobytes(),crop.tobytes());self.assertEqual(crop.size,(17,12))
    def test_exact_source_attempt_lifetime_and_independent_interval(self):
        from tools.E1146_io import attempt_allowed
        from tools.audit_E1146 import independent
        attempt_allowed(1,False);attempt_allowed(2,False,dict(success=False,retry_eligible=True))
        for n,received,previous in ((3,False,None),(1,True,None),(2,False,dict(success=True,retry_eligible=False)),(2,False,dict(success=False,retry_eligible=False))):
            with self.assertRaises(ValueError):attempt_allowed(n,received,previous)
        for p in (panel(),dict(panel(),eligible_paragraph=False)):
            self.assertEqual(assess(p),independent(p))
