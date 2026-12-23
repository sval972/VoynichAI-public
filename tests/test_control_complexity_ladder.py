import unittest,copy
from src.statistics.control_complexity_ladder import make_ladder_control,STYLES
from tools.E626_independent_literals import ud

def source():
    units=list(range(18));atoms=[chr(0xe000+i) for i in range(23)]
    selected=[[u] for u in units]+[[u,(u+1)%18] for u in units]+[[u,(u+1)%18,(u+2)%18] for u in range(6)]
    raws=[''.join(atoms[u] for u in w) for w in selected];groups=[[r] if i<6 else [r,(atoms[0] if r[0]!=atoms[0] else atoms[1])+r[1:]] for i,r in enumerate(raws)]
    return dict(unit_inventory=units,atom_alphabet=atoms,plaintext_words=selected,observed_option_groups=groups,max_codeword_length=1),selected

class LadderTests(unittest.TestCase):
    def make(self,k=4,style=STYLES[0],**kw):
        s,w=source();args=dict(template=s,selected_words=w,expanded_order=list(range(8)),head_unit=8,tail_units=list(range(9,17)),k=k,style=style);args.update(kw);return make_ladder_control(**args)
    def test_full_injection_and_lengths(self):
        for style in STYLES:
            for k in [1,2,4,8]:
                s,t=self.make(k,style);key=dict(t['actual_key']);self.assertEqual(len(key),len(set(key.values())));self.assertEqual(sum(len(v)==2 for v in key.values()),k);self.assertEqual(s['max_codeword_length'],2)
    def test_nested_preserved_assignments(self):
        for style in STYLES:
            previous=None
            for k in [1,2,4,8]:
                s,t=self.make(k,style);key=dict(t['actual_key'])
                if previous is not None:self.assertTrue(all(key[u]==v for u,v in previous.items() if u not in range(k) or len(v)==2))
                previous=key
    def test_declared_global_UD_classes(self):
        for style in STYLES:
            for k in [1,2,4,8]:s,t=self.make(k,style);self.assertEqual(ud([v for u,v in t['actual_key']]),style==STYLES[0])
    def test_literal_words_and_decoys(self):
        s,t=self.make();key=dict(t['actual_key'])
        for i,(w,raw,g) in enumerate(zip(t['intended_words'],t['true_raws'],s['observed_option_groups'])):
            self.assertEqual(''.join(key[u] for u in w),raw);self.assertEqual(g[0],raw)
            if i>=6:self.assertNotEqual(g[0][0],g[1][0]);self.assertEqual(g[0][1:],g[1][1:])
    def test_missing_or_duplicate_word_refused(self):
        s,w=source()
        for words in [w[:-1],w[:-1]+[w[0]],w[:-1]+[[0,0,0,0]]]:
            with self.assertRaises(ValueError):self.make(selected_words=words)
    def test_invalid_expansion_order_refused(self):
        for order in [[0]*8,list(range(7))+[99]]:
            with self.assertRaises(ValueError):self.make(expanded_order=order)
    def test_head_tail_overlap_refused(self):
        with self.assertRaises(ValueError):self.make(head_unit=0)
        with self.assertRaises(ValueError):self.make(tail_units=[9]*8)
    def test_original_template_unchanged(self):
        s,w=source();before=copy.deepcopy(s);model,t=self.make(template=s);self.assertEqual(s,before);model['plaintext_words'][0][0]=99;self.assertEqual(s,before)

if __name__=='__main__':unittest.main()
