import unittest
from src.corpus.font_outline_identity import canonical,classify,simple_winansi_mapping,cid_mapping,cid_width
R=[('moveTo',((0,0),)),('lineTo',((2,3),)),('closePath',())]
def unit(record=R,em=1000,advance=500,lsb=10,width=500):return dict(mapping=dict(status='QUALIFIED'),canonical=canonical(record,em,advance,lsb,width))
class Tests(unittest.TestCase):
    def test_identical(self):self.assertEqual(classify(unit(),unit()),'QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS')
    def test_intrinsic_em_scaling(self):self.assertEqual(classify(unit(),unit([('moveTo',((0,0),)),('lineTo',((4,6),)),('closePath',())],2000,1000,20)), 'QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS')
    def test_no_fitted_translation(self):self.assertEqual(classify(unit(),unit([('moveTo',((1,0),)),('lineTo',((3,3),)),('closePath',())])),'OUTLINE_MISMATCH')
    def test_metrics(self):self.assertEqual(classify(unit(),unit(advance=501)),'METRICS_MISMATCH')
    def test_pdf_width(self):self.assertEqual(classify(unit(),unit(width=501)),'PDF_WIDTH_MISMATCH')
    def test_empty_not_alias(self):self.assertEqual(classify(unit([],advance=0),unit([],advance=0)),'EMPTY_OUTLINE_RETAINED')
    def test_component_not_silently_empty(self):
        with self.assertRaises(ValueError):canonical([('addComponent',('a',(1,0,0,1,0,0)))],1000,500,10,500)
    def test_none_quadratic_endpoint(self):self.assertIsNone(canonical([('qCurveTo',((1,2),None))],1000,500,0,500)['commands'][0][1][-1])
    def test_simple_uses_actual_cmap(self):self.assertEqual(simple_winansi_mapping('41',{65:'A'},[dict(platform_id=3,encoding_id=1,mapping={65:9})])['glyph_id'],9)
    def test_no_unicode_identity_without_map(self):self.assertNotEqual(simple_winansi_mapping('41',{65:'A'},[])['status'],'QUALIFIED')
    def test_conflicting_cmaps(self):self.assertNotEqual(simple_winansi_mapping('41',{65:'A'},[dict(platform_id=3,encoding_id=1,mapping={65:9}),dict(platform_id=3,encoding_id=1,mapping={65:10})])['status'],'QUALIFIED')
    def test_notdef(self):self.assertNotEqual(simple_winansi_mapping('41',{65:'A'},[dict(platform_id=3,encoding_id=1,mapping={65:0})])['status'],'QUALIFIED')
    def test_cid_identity(self):self.assertEqual(cid_mapping('0020',200)['glyph_id'],32)
    def test_cid_stream(self):self.assertEqual(cid_mapping('0001',20,b'\x00\x00\x00\x09')['glyph_id'],9)
    def test_cid_incomplete(self):self.assertNotEqual(cid_mapping('20',200)['status'],'QUALIFIED')
    def test_width_array_range_default(self):
        w=[3,[200,250],10,12,400];self.assertEqual([cid_width(c,w,500) for c in [3,4,10,11,13]],[200,250,400,400,500])
    def test_width_overlap_conflict(self):
        with self.assertRaises(ValueError):cid_width(3,[3,[200],3,3,300],500)
    def test_nonfinite(self):
        with self.assertRaises(ValueError):canonical([('moveTo',((float('nan'),0),))],1000,500,0,500)
if __name__=='__main__':unittest.main()
