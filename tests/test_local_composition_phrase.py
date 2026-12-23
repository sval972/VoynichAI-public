import unittest,tempfile,hashlib,gzip,json
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
from src.statistics import local_composition_phrase as u
from tools import E1173 as e
from tools import E1171 as io

class PhraseTests(unittest.TestCase):
    def test_pair_order_and_exact_opportunities(self):
        lines=['ab cd ab cd','ab cd ef'];a=u.statistics(lines);b=u.statistics(lines,True);self.assertEqual(a,b)
        self.assertEqual((a['equal_pairs'],a['all_pairs'],a['pair_windows']),(2,6,5));self.assertEqual(a['C2'],'1/3')
        self.assertEqual(u.statistics(['a b c','b a c'])['equal_pairs'],0)
    def test_overlap_singletons_and_no_join(self):
        a=u.statistics(['a a a','a a a']);self.assertEqual((a['equal_pairs'],a['all_pairs']),(4,4));self.assertEqual(a['C2'],'1')
        self.assertIsNone(u.statistics(['a b c'])['C2'])
        self.assertEqual(u.statistics(['a b c','c a b'])['equal_pairs'],1)
        result=u.cohort(dict(single=['a b c'],many=['a b c','a b d']));self.assertEqual(result['single_line_groups'],1);self.assertEqual(result['primary_groups'],1);self.assertEqual(result['C2'],'1/4')
    def test_word_collision_not_phrase_collision(self):
        a=['a b c','a b d'];b=['a c b','a d b'];self.assertEqual(sorted(' '.join(a).split()),sorted(' '.join(b).split()))
        self.assertEqual(u.statistics(a)['equal_pairs'],1);self.assertEqual(u.statistics(b)['equal_pairs'],0)
        for lines in (a,b):self.assertEqual(u.statistics(lines),u.statistics(lines,True))
    def test_context_validation_without_D_or_C(self):
        a='abcyz abdyz abeyz abfyz';b='abcyz abeyz abdyz abfyz';self.assertTrue(u.validate(a,b));self.assertTrue(u.validate(a,b,True))
        with self.assertRaises(AssertionError):u.validate(a,'abcyz abeyz abxzy abfyz')
        with self.assertRaises(AssertionError):u.validate(a,'xbdyz abeyz abcyz abfyz')
    def test_support_quantile_and_joint_flags(self):
        cohorts=[]
        for r in range(39):cohorts.append(dict(groups=[dict(group=str(g),all_pairs=200,pair_windows=100,C2=str(F((r+g)%2,200))) for g in range(10)],C2=str(F(r,1000000))))
        self.assertTrue(u.support(cohorts)['ready']);cohorts[0]['groups'][0]['all_pairs']=1
        with self.assertRaises(AssertionError):u.support(cohorts)
        self.assertEqual(u.q([F(0),F(1),F(2)],F(1,40)),F(1,20))
        refs=[dict(C2='0')]*39;self.assertEqual(u.compare(dict(C2='1/10000'),refs)['flag'],'NOT_FLAGGED');self.assertEqual(u.compare(dict(C2='1/9999'),refs)['flag'],'UNDER')
        self.assertEqual(u.decision(dict(a=dict(flag='UNDER'),b=dict(flag='OVER'))),'NO_SAME_DIRECTION_PHRASE_MISMATCH')
        self.assertEqual(u.decision(dict(a=dict(flag='UNDER'),b=dict(flag='UNDER'))),'LOCAL_COMPOSITION_PHRASE_MISMATCH_UNDER')
    def test_source_scope_and_real_one_pass(self):
        with tempfile.TemporaryDirectory(dir=e.R/'tmp') as folder:
            root=Path(folder)
            with patch.object(e,'R',root),patch.object(io,'R',root):
                sources={f'results/E1137/v1/{v}/fold{f}/cohort_{r}.json.gz':'0'*64 for v in ('ZL_EVA','IT_EVA') for f in range(5) for r in range(39)}|{f'results/E1165/v1/{v}/frame.json.gz':'0'*64 for v in ('ZL_EVA','IT_EVA')}
                p=next(iter(sources));dest=root/p;dest.parent.mkdir(parents=True);body=gzip.compress(b'{"owned":true}',mtime=0);dest.write_bytes(body);sources[p]=hashlib.sha256(body).hexdigest();e.sources_valid(sources)
                e.write(e.LIST,dict(sources=sources));reader=e.Reader('producer',dict(sources=sources));self.assertEqual(reader.read(p),dict(owned=True))
                with self.assertRaises(PermissionError):reader.read(p)
                with self.assertRaises(PermissionError):reader.read('data/raw/forbidden.json.gz')
                with self.assertRaises(FileExistsError):e.Reader('producer',dict(sources=sources))
                sources['data/raw/forbidden']='0'*64
                with self.assertRaises(AssertionError):e.sources_valid(sources)

if __name__=='__main__':unittest.main()
