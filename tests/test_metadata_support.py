import unittest
from src.statistics.metadata_support import *
from src.corpus.ivtff import parse_ivtff
class MetadataSupportTests(unittest.TestCase):
    def parsed(self,text):return parse_ivtff(text,'toy','hash')[0],text.splitlines()
    def test_raw_replay_reset_inheritance_and_clear(self):
        text='#=IVTFF Eva- 2.0 M\n<f1r> <! $H=@ $L=A $I=H>\n<f1r.1,@P0> a.b.c\n<f1r.2,+P0> <@H=1>a.b.c\n<f1r.3,+P0> a.b.c\n<f1r.4,+P0> <@H=@>a.b.c\n<f2r> <! $I=T>\n<f2r.1,@P0> a.b.c'
        rows,raw=self.parsed(text);out,changes=replay(rows,raw,{'f1':0,'f2':1})
        self.assertEqual([r['codes']['H'] for r in out],['<unset>','1','1','<unset>','<missing>'])
        self.assertEqual(out[2]['origins']['H'],'tag:4');self.assertEqual(len(changes),2)
    def test_comments_and_invalid_declarations(self):
        self.assertEqual(tags('<! fake <@H=2> <@L=A>'),{'L':'A'})
        with self.assertRaises(ValueError):tags('<@H=1><@H=2>')
        with self.assertRaises(ValueError):declarations('$H=1 $H=2',r'\$([A-Z])=(.)')
    def test_disagreement_and_nontrain_rejected(self):
        rows,raw=self.parsed('#=IVTFF Eva- 2.0 M\n<f1r> <! $H=1>\n<f1r.1,@P0> a.b.c')
        rows[0]['effective_variables']['H']='2'
        with self.assertRaises(AssertionError):replay(rows,raw,{'f1':0})
        rows[0]['split']='test'
        with self.assertRaises(ValueError):replay(rows,raw,{'f1':0})
        with self.assertRaises(ValueError):support(rows)
    def test_one_folio_is_not_many_loci(self):
        rs=[{'split':'train','folio_group':'f1','page':'f1r','fold':0,'tokens':3,'characters':9} for _ in range(10)]
        s=support(rs);self.assertEqual((s['loci'],s['folio_groups'],s['tokens']),(10,1,30))
    def test_empty_cube_and_unknown_categories(self):
        self.assertEqual(len(cube([])),80);self.assertEqual(len(comparisons(cube([]))),480)
        self.assertFalse(any(c['passes_gate'] for c in comparisons(cube([]))))
        r={'split':'train','folio_group':'f1','page':'f1r','fold':0,'codes':{'H':'<missing>','L':'A','I':'H'}}
        cells=cube([r]);self.assertEqual(sum(c['loci'] for c in cells),1)
        self.assertEqual(state('H',{}, {'H':'9'},{}),('<undocumented:9>','undocumented'))
    def test_gate_exact_thresholds_and_overlap(self):
        def cell(prefix,folds):return support([{'split':'train','folio_group':prefix+str(i),'page':prefix+str(i),'fold':f} for i,f in enumerate(folds)])
        a=cell('a',[0,0,1,1,2]);b=cell('b',[0,0,1,1,2])
        self.assertTrue(compare_support(a,b)['passes_gate'])
        self.assertFalse(compare_support(a,cell('b',[0,0,1,1]))['passes_gate'])
        self.assertFalse(compare_support(a,cell('b',[0,0,1,1,1]))['passes_gate'])
        self.assertFalse(compare_support(a,a)['passes_gate']);self.assertEqual(compare_support(a,a)['left_support']['folio_groups'],0)
if __name__=='__main__':unittest.main()
