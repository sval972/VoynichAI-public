import unittest
from src.corpus.source_control_views import spans,normalized,assign_groups
class SourceViewsTests(unittest.TestCase):
 def test_roundtrip(self):
  for s in ['',"abc d'ef—ghi\n",'x\u0301 <tag> 123','\u05d0\u05b8\u05d1']:
   r=spans(s,'EN');self.assertEqual(''.join(x['surface'] for x in r),s)
   for x in r:self.assertEqual(s[x['start']:x['end']],x['surface'])
 def test_ligatures(self):
  self.assertEqual(normalized('ÆŒ','LA'),('aeoe',None));self.assertEqual(normalized('Æ','EN'),('æ','outside_fixed_alphabet'))
 def test_apostrophe(self):
  r=spans("'don't' \u2019x\u2019 y\u2019s",'EN');self.assertEqual([x['target'] for x in r if x['kind']=='word'],['dont','x','ys'])
 def test_foreign(self):
  self.assertFalse(spans('abcα','LA')[0]['eligible']);self.assertFalse(spans('é','EN')[0]['eligible']);self.assertFalse(spans('x\u0301','EN')[0]['eligible'])
 def test_hebrew(self):
  self.assertEqual(normalized('מֶלֶךְ','HE'),('מלך',None));self.assertEqual(normalized('\u05b8','HE'),('','empty_after_mark_removal'));self.assertEqual(normalized('abc','HE')[1],'outside_fixed_alphabet')
 def test_hyphen(self):
  r=[x for x in spans('max-\nimus','LA') if x['kind']=='word'];self.assertEqual([x['target'] for x in r],['max','imus']);self.assertTrue(r[0]['hyphen_adjacent']);self.assertFalse(r[1]['hyphen_adjacent'])
 def test_no_inline_spaces(self):self.assertEqual(spans('ab','EN')[0]['target'],'ab')
 def test_groups(self):
  la=assign_groups('LA',[str(i) for i in range(2,38)]);self.assertEqual([list(la.values()).count(x) for x in ['fit','calibration','evaluation']],[22,7,7]);self.assertEqual(la,assign_groups('LA',list(reversed(la))))
  ids=['entry:'+str(i).zfill(3) for i in range(6,332)];en=assign_groups('EN',ids,ids[:2]);self.assertEqual([list(en.values()).count(x) for x in ['fit','calibration','evaluation']],[196,65,65]);self.assertEqual(en['entry:006'],'fit');self.assertEqual(en['entry:007'],'fit')
if __name__=='__main__':unittest.main()
