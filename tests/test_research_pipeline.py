import itertools
import math
import unittest
from collections import Counter
from src.corpus.ivtff import parse_ivtff, folio_group, split_assignment, text_view
from src.statistics.baselines import fingerprint, position_test, line_contrasts, holm_two


def parse(body, alphabet='Eva-'):
    return parse_ivtff('#=IVTFF '+alphabet+' 2.0 M 5\n'+body, 'fixture', 'fixture-hash')[0]


def make_row(tokens, group='f1'):
    return {'strict_tokens': tokens, 'folio_group': group, 'page': group+'r', 'effective_variables': {},
            'paragraph_start': False, 'paragraph_end': False}


class CorpusTests(unittest.TestCase):
    def test_wrapping_and_raw_retention(self):
        rows=parse('<f1r> <! $L=A>\n<f1r.1,@P0> aa.bbb./\n/cccc.dd\n')
        self.assertEqual(rows[0]['strict_tokens'], ['aa','bbb','cccc','dd'])
        self.assertEqual(rows[0]['source_line_end'], 4)
        self.assertIn('/\n/', rows[0]['raw_source_lines'])

    def test_drawing_boundary_not_concatenation(self):
        value=text_view('aa<->bbb.ccc')
        self.assertEqual(value['segments'], ['aa','bbb','ccc'])
        self.assertIn('drawing_interruption', value['flags'])

    def test_uncertainty_preserved(self):
        value=text_view('a[b:c.d].e,f.{gh}.@192;.?')
        self.assertEqual(value['segments'][0], 'a[b:c.d]')
        self.assertEqual(value['alternatives'][0]['readings'], ['b','c.d'])
        self.assertIn('uncertain_space', value['flags'])
        self.assertIsNone(value['strict_tokens'])

    def test_metadata_inheritance_unset_and_page_reset(self):
        rows=parse('<f1r> <! $L=A $H=@>\n<f1r.1,@P0> <@H=2>aa.bbb.cccc\n<f1r.2,+P0> aa.bbb.cccc\n<f1r.3,+P0> <@H=@>aa.bbb.cccc\n<f1v> <! $L=B>\n<f1v.1,@P0> aa.bbb.cccc')
        self.assertEqual(rows[1]['effective_variables']['H'], '2')
        self.assertNotIn('H', rows[2]['effective_variables'])
        self.assertNotIn('H', rows[3]['effective_variables'])
        self.assertEqual(rows[3]['effective_variables']['L'],'B')

    def test_same_line_fragment_excludes_both(self):
        rows=parse('<f1r>\n<f1r.1,@P0> aa.bbb.cccc\n<f1r.2,=Pt> dd\n<f1r.3,+P0> aa.bbb.cccc')
        self.assertFalse(rows[0]['line_analysis_eligible'])
        self.assertIn('linked_fragment',rows[0]['line_analysis_exclusions'])
        self.assertTrue(rows[2]['line_analysis_eligible'])

    def test_truncation_and_invalid_loci(self):
        rows=parse('<f1r>\n<f1r.1,@P0> aa.bbb.cccc<!truncated>\n<f1r.2,!P0> aa.bbb.cccc')
        self.assertIn('truncated', rows[0]['line_analysis_exclusions'])
        self.assertTrue(rows[1]['invalid_locus'])
        self.assertFalse(rows[1]['line_analysis_eligible'])

    def test_native_v101_punctuation_not_stripped(self):
        rows=parse('<f1r>\n<f1r.1,@P0> !a.#b.+c.(d', 'v101')
        self.assertEqual(rows[0]['text_without_comments'], '!a.#b.+c.(d')
        self.assertFalse(rows[0]['line_analysis_eligible'])

    def test_explicit_basic_eva_inventory(self):
        self.assertIsNotNone(text_view('bjuz.v.x')['strict_tokens'])
        self.assertIsNone(text_view('w.a.b')['strict_tokens'])

    def test_fail_on_duplicate_and_bad_page(self):
        with self.assertRaises(ValueError):
            parse('<f1r>\n<f1r.1,@P0> aa.bbb.cccc\n<f1r.1,@P0> aa.bbb.cccc')
        with self.assertRaises(ValueError):
            parse('<f1r>\n<f2r.1,@P0> aa.bbb.cccc')

    def test_foldouts_and_exposure_split(self):
        self.assertEqual(folio_group('f85v2'), folio_group('fRos'))
        self.assertEqual(folio_group('f86r'), folio_group('fRos'))
        self.assertEqual(folio_group('f72r1'),folio_group('f72v3'))
        self.assertEqual(split_assignment('f1')['split'],'train')
        self.assertIsNotNone(split_assignment('f1')['override'])


class StatisticsTests(unittest.TestCase):
    def test_constant_lines_have_exact_null(self):
        result=position_test([make_row(['aa','bb','cc']),make_row(['dd','ee','ff'],'f2')],99,bootstrap=100)
        for endpoint in result['endpoints'].values():
            self.assertEqual(endpoint['effect_eva_codepoints'],0)
            self.assertEqual(endpoint['p_two_sided'],1)
            self.assertEqual(endpoint['folio_bootstrap_95_interval'],[0,0])

    def test_optimized_endpoints_equal_full_permutation_distribution(self):
        x=(1,2,4,7)
        full=Counter(line_contrasts(p) for p in itertools.permutations(x))
        optimized=Counter()
        for i,j in itertools.permutations(range(len(x)),2):
            middle=(sum(x)-x[i]-x[j])/(len(x)-2)
            optimized[(x[i]-middle,x[j]-middle)]+=math.factorial(len(x)-2)
        self.assertEqual(full,optimized)

    def test_known_entropy_values_and_relabeling(self):
        rows=[make_row(['ab','ab','ba'])]
        value=fingerprint(rows)
        self.assertAlmostEqual(value['eva_codepoint_entropy_bits_plugin'],1.0)
        self.assertAlmostEqual(value['within_token_conditional_eva_entropy_bits_plugin'],0.0)
        relabeled=fingerprint([make_row(['xy','xy','yx'])])
        for key in ['eva_codepoint_entropy_bits_plugin','within_token_conditional_eva_entropy_bits_plugin','token_entropy_bits_plugin']:
            self.assertAlmostEqual(value[key],relabeled[key])

    def test_effect_sign_and_holm(self):
        self.assertEqual(line_contrasts([8,2,2,1]),(6,-1))
        self.assertEqual(holm_two([.01,.04]),[.02,.04])
        self.assertEqual(holm_two([.04,.01]),[.04,.02])

if __name__=='__main__': unittest.main()
