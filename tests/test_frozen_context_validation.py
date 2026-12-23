import unittest
from src.corpus.conllu_surface_preserving import parse_document
from src.corpus.frozen_context_prefix import select_prefix
from src.statistics.frozen_validation_pairs import select

def block(word):return '# text = '+word+'\n1\t'+word+'\t_\t_\t_\t_\t0\t_\t_\t_\n\n'

class Tests(unittest.TestCase):
    def test_no_refusal_fallback(self):
        p=parse_document(block('x')+block('ka'));rows=select_prefix(p,1)
        self.assertEqual(len(rows),1);self.assertEqual(rows[0]['status'],'REFUSED_LITERAL_CORRESPONDENCE')
    def test_layer_difference_not_repaired(self):
        p=parse_document(block('ka').replace('# text = ka','# text = kha'));self.assertEqual(select_prefix(p)[0]['status'],'REFUSED_SOURCE_LAYER')
    def test_exact_word_view(self):
        rows=select_prefix(parse_document(block('ka')));self.assertEqual(rows[0]['words'],['क']);self.assertEqual(rows[0]['text'],'क')
    def test_pair_rule(self):
        p=select(['a'*20+'b'*20+'\u0301'*20],['ab\u0301'],'g');self.assertEqual(p['selected'][0]['pair'],['a','b']);self.assertEqual(select(['ab'],['ab'],'g')['selected'],[])

if __name__=='__main__':unittest.main()
