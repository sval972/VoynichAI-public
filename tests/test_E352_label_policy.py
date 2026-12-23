import unittest
from tools.E352_label_policy import readiness,CLOCK
from tests.test_E351_label_readiness import LabelReadiness
class Policy(unittest.TestCase):
    def row(self,text='abc',loc='@'): return LabelReadiness().row(text,loc=loc)
    def test_spatial_codes_not_uncertainty(self):
        for loc in ('@','+','*','=','&','~','/'): self.assertTrue(readiness(self.row(loc=loc))['plain'])
    def test_clock_range(self):
        for c in ('!1:00','!01:00','!12:59','!10:00'): self.assertIsNotNone(CLOCK.fullmatch(c))
        for c in ('!0:00','!00:00','!13:00','!12:60','!1:0','!10:00x','!10:00 uncertain'): self.assertIsNone(CLOCK.fullmatch(c))
    def test_clock_note_retained(self):
        r=self.row('<!10:00>abc'); p=readiness(r); self.assertTrue(p['single_token']); self.assertEqual(r['raw_text'],'<!10:00>abc'); self.assertEqual(p['clock_like_comments'],['!10:00'])
    def test_other_comments_refused(self):
        for text in ('<!uncertain>abc','<%>abc','abc<$>'): self.assertFalse(readiness(self.row(text))['plain'])
    def test_multiple_tokens_not_single(self):
        p=readiness(self.row('<!10:00>abc.def')); self.assertTrue(p['plain']); self.assertFalse(p['single_token'])
    def test_uncertain_boundary(self): self.assertFalse(readiness(self.row('abc,def'))['plain'])
    def test_alternative(self): self.assertFalse(readiness(self.row('[abc:abd]'))['plain'])
    def test_invalid_locator(self): self.assertFalse(readiness(self.row(loc='!'))['plain'])
    def test_unknown_locator(self): self.assertFalse(readiness(self.row(loc='?'))['plain'])
    def test_protected(self):
        r=self.row(); r['split']='test'
        with self.assertRaises(ValueError): readiness(r)
    def test_unselected(self):
        r=self.row(); r['page']='f15v'
        with self.assertRaises(ValueError): readiness(r)
    def test_alphabet(self):
        r=self.row(); r['alphabet']='STA1'; self.assertFalse(readiness(r)['plain'])
