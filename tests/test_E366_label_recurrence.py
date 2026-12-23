import unittest
from tools.E366_label_recurrence import hits,corroborated
def row(text='oteos.arar',source='ZL',**kw):
    r=dict(split='train',segments=text.replace(',','.').split('.'),strict_tokens=None if ',' in text else text.split('.'),flags=['uncertain_space'] if ',' in text else [],invalid_locus=False,boundaries=['uncertain' if ',' in text else 'certain']*(len(text.replace(',','.').split('.'))-1),source_id=source,locus_id='f71r.2',page='f71r',folio_group='f71',locus_type='Lz',locator='@',text_without_comments=text,raw_text=text,source_line_start=1,source_line_end=1,inline_annotations=[]);r.update(kw);return r
class Check(unittest.TestCase):
    def test_exact(self):self.assertEqual([h['kind'] for h in hits(row())],['oteos','complete_pair','arar'])
    def test_substrings(self):self.assertEqual(hits(row('xoteos.arary')),[])
    def test_repeated(self):self.assertEqual(sum(h['kind']=='arar' for h in hits(row('arar.arar'))),2)
    def test_uncertain(self):self.assertTrue(all(not h['qualified'] for h in hits(row('oteos,arar'))))
    def test_flags_invalid(self):
        for r in (row(flags=['truncated']),row(invalid_locus=True)):self.assertTrue(all(not h['qualified'] for h in hits(r)))
    def test_protected(self):
        with self.assertRaises(ValueError):hits(row(split='validation'))
    def test_locality(self):self.assertEqual(sum(h['kind']=='complete_pair' for h in hits(row('oteos'))+hits(row('arar',locus_id='f71r.3'))),0)
    def test_pairing(self):
        self.assertTrue(all(p['corroborated'] for p in corroborated(hits(row())+hits(row(source='IT')))))
        self.assertFalse(any(p['corroborated'] for p in corroborated(hits(row())+hits(row('oteos.arar.daiin',source='IT')))))
if __name__=='__main__':unittest.main()
