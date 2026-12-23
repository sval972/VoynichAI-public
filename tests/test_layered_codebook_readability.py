import unittest,itertools
from src.statistics.layered_codebook_readability import required_key,render_key,diagnose,fresh_singleton_extension
class LayeredTests(unittest.TestCase):
    def test_projection_removes_incidental_values(self):self.assertEqual(required_key([[0,'0'],[1,'01'],[2,'1']],[[0,1]]),{0:'0',1:'01'})
    def test_projection_refuses_unbound(self):
        with self.assertRaises(ValueError):required_key([[0,'0']],[[1]])
    def test_reversal_composition(self):
        key={0:'ab',1:'c',2:'ba'};render={'a':'xy','b':'z','c':'q'};word=[0,1,2];raw=''.join(key[u] for u in word);converted=render_key(key,render,True);self.assertEqual(''.join(converted[u] for u in reversed(word)),''.join(render[c] for c in reversed(raw)));self.assertNotEqual(converted[0],render_key(key,render)[0][::-1])
    def test_render_aliases_are_explicit(self):
        rendered=render_key({0:'a',1:'bc'},{'a':'xy','b':'x','c':'y'});d=diagnose(rendered);self.assertFalse(d['uniquely_decodable']);self.assertEqual(d['alias_collisions'],[dict(value='xy',units=[0,1])])
    def test_formal_ud_can_render_nonud(self):
        key={0:'a',1:'b',2:'c'};self.assertTrue(diagnose(key)['uniquely_decodable']);self.assertFalse(diagnose(render_key(key,{'a':'0','b':'01','c':'1'}))['uniquely_decodable'])
    def test_all_small_fresh_extensions(self):
        values=['0','1','00','01','10','11'];n=0
        for v in itertools.permutations(values,3):
            key=dict(enumerate(v));r=fresh_singleton_extension(key,list(range(6)),list('01abc'))
            if diagnose(key)['uniquely_decodable']:self.assertEqual(r['status'],'CONCRETE_FORMAL_UD_EXTENSION');self.assertTrue(diagnose(dict(r['bindings']))['uniquely_decodable']);n+=1
            else:self.assertEqual(r['status'],'PARTIAL_CODE_NOT_PROVED_UD')
        self.assertGreater(n,0)
    def test_insufficient_fresh_atoms(self):self.assertEqual(fresh_singleton_extension({0:'0'},[0,1,2],list('01'))['status'],'INSUFFICIENT_FRESH_SINGLETONS')
    def test_preserves_original_bindings(self):
        key={0:'01',2:'1'};r=fresh_singleton_extension(key,[0,1,2],list('01a'));self.assertEqual(dict(r['bindings'])[0],'01');self.assertEqual(dict(r['bindings'])[1],'a');self.assertEqual(key,{0:'01',2:'1'})
if __name__=='__main__':unittest.main()
