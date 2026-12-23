import unittest,itertools,tempfile
from pathlib import Path
from unittest.mock import patch
from fractions import Fraction
import numpy as np
from PIL import Image
from src.statistics import illustration_capacity as u
from tools import E1170 as io

class CapacityTests(unittest.TestCase):
    def test_conservative_width_and_refusal(self):
        r=dict(status='ASSESSABLE',left=[100,128],right=[400,428],left_kind='ILLUSTRATION_CONTOUR',right_kind='FIXED_PAGE_REFERENCE',left_reason='plant',right_reason='fixed')
        self.assertEqual(u.width(r),[272,328]);r['left']=[72,156];self.assertEqual(u.width(r),[244,356]);r['left_kind']='TEXT_ENDPOINT'
        with self.assertRaises(AssertionError):u.width(r)
    def test_pairs_matching_exhaustive(self):
        for ws in itertools.product(((1,2),(2,4),(5,6)),repeat=6):
            rows=[dict(width=w) for w in ws];pp=u.certain_pairs(rows)
            self.assertEqual(u.matching3(6,pp),u.oracle_matching3(6,pp))
            self.assertTrue(all(rows[a]['width'][1]<rows[b]['width'][0] for a,b in pp))
    def test_exact_score_and_occurrences(self):
        ps=[dict(rows=[dict(K=k,width=w) for k,w in zip([3,3,9],[[1,2],[4,5],[7,8]])],pairs=[(0,1),(0,2),(1,2)]),dict(rows=[dict(K=7,width=[1,2])],pairs=[])]
        self.assertEqual(u.score(ps),Fraction(2));a=u.reference(ps,17);b=u.reference(ps,17,True);self.assertEqual(a,b)
        self.assertTrue(any(d['donors'][0]==[1,0,2] for d in a['draws']))
        self.assertEqual(a['T'],'2');self.assertEqual(len(a['draws']),1999)
    def test_support_and_alignment(self):
        ps=[dict(rows=[{}]*10,matching3=3),dict(rows=[{}]*10,matching3=3)]
        self.assertTrue(u.support(ps)['ready']);ps[0]['rows'].pop();self.assertFalse(u.support(ps)['ready'])
        g=dict(pages={p:dict(ordinal_alignment_secure=True,rows=[dict(ordinal=1,status='UNASSESSABLE',reason='ambiguous'),dict(ordinal=2,status='UNASSESSABLE',reason='ambiguous')]) for p in u.PAGES},counts_not_opened=True)
        f={v:dict(rows=[dict(page=p,locus=p+'.1',source_index=0),dict(page=p,locus=p+'.2',source_index=1)] if p=='f36r' else []) for v,p in [('ZL_EVA','f36r'),('IT_EVA','f36r')]}
        pages,logs=u.align(f,g);self.assertTrue(logs[0]['aligned']);self.assertFalse(logs[1]['aligned']);self.assertEqual(len(pages['ZL_EVA']),1)
        f['IT_EVA']['rows'][0]['locus']='f36r.1a';self.assertFalse(u.align(f,g)[1][0]['aligned'])
    def test_pixel_quadrants(self):
        a=np.arange(15*17*3,dtype=np.uint8).reshape(15,17,3);im=Image.fromarray(a)
        # Native geometry large enough for the fixed40pixel overlap.
        im=im.resize((170,150));a=np.asarray(im)
        for b in io.boxes(170,150):self.assertTrue(np.array_equal(np.asarray(im.crop(b)),a[b[1]:b[3],b[0]:b[2]]))
    def test_real_one_pass_marker(self):
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as folder:
            root=Path(folder)
            with patch.object(io,'R',root):
                io.write('marker.json',dict(pass_count=1))
                with self.assertRaises(FileExistsError):io.write('marker.json',dict(pass_count=2))
                with self.assertRaises(FileNotFoundError):io.authorize()
    def test_real_metadata_roundtrip_and_present_authorization(self):
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as folder:
            root=Path(folder)
            with patch.object(io,'R',root):
                io.write('plain.json',dict(value=3));self.assertEqual(io.load('plain.json'),dict(value=3))
                (root/'bom.json').write_text('{"value":4}',encoding='utf-8-sig');self.assertEqual(io.load('bom.json'),dict(value=4))
                io.write(io.REG,dict(bindings={'plain.json':io.sha('plain.json')},count_sources={v:list(s) for v,s in io.SOURCES.items()}))
                self.assertTrue(io.authorize())

if __name__=='__main__':unittest.main()
