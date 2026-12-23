import copy
import unittest
from src.corpus.ivtff import parse_ivtff
from src.statistics.spacing import apply_policy,paired_difference,summarize,POLICIES


def row(text,identifier='f1r.1'):
    page=identifier.split('.')[0]
    return parse_ivtff(f'#=IVTFF Eva- 2.0 M 5\n<{page}>\n<{identifier},@P0> {text}', 'ZL','synthetic')[0][0]

class SpacingTests(unittest.TestCase):
    def test_split_join_hand_calculation_and_no_mutation(self):
        original=row('aa,b.ccc.dddd')
        before=copy.deepcopy(original)
        split=apply_policy(original,'uncertain-split-v1')
        join=apply_policy(original,'uncertain-join-v1')
        self.assertEqual(split['policy_tokens'],['aa','b','ccc','dddd'])
        self.assertEqual(join['policy_tokens'],['aab','ccc','dddd'])
        self.assertEqual(summarize([split])['mean_first_minus_interior'],0)
        self.assertEqual(summarize([split])['mean_last_minus_interior'],2)
        self.assertEqual(summarize([join])['mean_first_minus_interior'],0)
        self.assertEqual(summarize([join])['mean_last_minus_interior'],1)
        self.assertFalse(apply_policy(original,'strict-v1')['policy_eligible'])
        self.assertEqual(original,before)

    def test_annotations_adjacent_to_uncertain_boundaries(self):
        r=row('<%>aa<!note>,b.ccc.dddd<$>')
        self.assertEqual(apply_policy(r,'uncertain-join-v1')['policy_tokens'],['aab','ccc','dddd'])
        for text in ['aa,[b:c].ddd.eeee','aa,{b}.ddd.eeee','aa,@192;.ddd.eeee','aa,?.ddd.eeee','aa,b<->ddd.eeee','aa,b.ccc.dddd<!truncated>']:
            for policy in POLICIES:
                self.assertFalse(apply_policy(row(text),policy)['policy_eligible'],text)

    def test_count_recomputed_and_empty_segments_not_repaired(self):
        r=row('aa,b.ccc')
        self.assertTrue(apply_policy(r,'uncertain-split-v1')['policy_eligible'])
        self.assertFalse(apply_policy(r,'uncertain-join-v1')['policy_eligible'])
        self.assertFalse(apply_policy(row('aa,,b.ccc.ddd'),'uncertain-join-v1')['policy_eligible'])

    def test_strict_common_is_identical(self):
        r=row('aa.bbb.cccc')
        self.assertEqual([apply_policy(r,p)['policy_tokens'] for p in POLICIES],[['aa','bbb','cccc']]*3)
        paired,details=paired_difference([apply_policy(r,POLICIES[1])],[apply_policy(r,POLICIES[2])],100)
        self.assertEqual(paired['endpoints']['first_delta']['folio_bootstrap_95_interval'],[0,0])

    def test_paired_is_matched_not_positionally_zipped(self):
        a=row('aa,b.ccc.dddd','f1r.1')
        b=row('aa,b.ccc.dddd','f2r.1')
        # f1 and f2 are both explicitly train.
        left=[apply_policy(r,POLICIES[1]) for r in [a,b]]
        right=[apply_policy(r,POLICIES[2]) for r in [b,a]]
        result,details=paired_difference(left,right,100)
        self.assertEqual(result['loci'],2)
        self.assertEqual(result['endpoints']['last_delta']['mean'],1)
        self.assertEqual(result['endpoints']['last_delta']['folio_bootstrap_95_interval'],[1,1])

    def test_nonspacing_and_holdout_restrictions(self):
        r=row('aa,b.ccc.dddd')
        r['line_analysis_exclusions'].append('linked_fragment')
        self.assertFalse(apply_policy(r,POLICIES[1])['policy_eligible'])
        r=row('aa.bbb.cccc'); r['split']='test'
        with self.assertRaises(ValueError):
            paired_difference([apply_policy(r,POLICIES[1])],[apply_policy(r,POLICIES[2])],10)

if __name__=='__main__': unittest.main()
