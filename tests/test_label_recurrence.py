import unittest
from copy import deepcopy
from src.statistics.label_recurrence import count_recurrence,region
def label(locus='f88r.1',word='ab',page='f88r',group='f88'):
    return dict(locus_id=locus,word=word,page=page,folio_group=group,split='train',role='Lf',source_indices={'ZL':0,'IT':1})
def target(locus='f88r.2',words=None,page='f88r',group='f88'):
    return dict(locus_id=locus,tokens=words or ['ab'],page=page,folio_group=group,split='train',role='P0',source_indices={'ZL':2,'IT':3})
class LabelRecurrenceTests(unittest.TestCase):
    def test_whole_word(self):
        r=count_recurrence([label()],{'PAIRED_EQUAL':[target(words=['abc','a','b'])]});self.assertEqual(r['hits'],[]);self.assertFalse(r['summary']['R1_all_own_page_paired'])
    def test_repeated_tokens(self):
        r=count_recurrence([label()],{'PAIRED_EQUAL':[target(words=['ab','ab'])]});self.assertEqual([h['token_index'] for h in r['hits']],[0,1])
    def test_regions(self):
        l=label();self.assertEqual(region(l,target()),'OWN_PAGE');self.assertEqual(region(l,target(page='f88v')),'OTHER_FACE');self.assertEqual(region(l,target(page='f1r',group='f1')),'OTHER_TRAIN')
    def test_region_denominators(self):
        rr=[target(),target(locus='f88v.1',words=['cd','ef'],page='f88v'),target(locus='f1r.1',words=['ab','cd','ef'],page='f1r',group='f1')]
        r=count_recurrence([label()],{'PAIRED_EQUAL':rr});self.assertEqual([r['records'][0]['regions'][k]['opportunities']['tokens'] for k in ('OWN_PAGE','OTHER_FACE','OTHER_TRAIN')],[1,2,3])
    def test_duplicate_label_strings(self):
        r=count_recurrence([label(),label(locus='f88r.3')],{'PAIRED_EQUAL':[target()]});s=r['summary']['views']['PAIRED_EQUAL']['regions']['OWN_PAGE'];self.assertEqual((s['label_rows_with_hit'],s['distinct_label_spellings_with_hit'],s['label_weighted_matching_occurrences'],s['unique_matching_target_occurrences']),(2,1,2,1))
    def test_missing_targets(self):
        r=count_recurrence([label()],{'PAIRED_EQUAL':[],'ZL_PLAIN':[],'IT_PLAIN':[]});self.assertFalse(r['summary']['R1_all_own_page_paired']);self.assertFalse(r['summary']['R2_all_anywhere_each_witness'])
    def test_view_specific(self):
        r=count_recurrence([label()],{'PAIRED_EQUAL':[],'ZL_PLAIN':[target()],'IT_PLAIN':[]});self.assertEqual(r['summary']['views']['ZL_PLAIN']['label_rows_with_any_hit'],1);self.assertFalse(r['summary']['R2_all_anywhere_each_witness'])
    def test_no_cross_line(self):
        r=count_recurrence([label(word='abcd')],{'PAIRED_EQUAL':[target(words=['ab']),target(locus='f88r.3',words=['cd'])]});self.assertEqual(r['hits'],[])
    def test_protected_target(self):
        t=target();t['split']='test'
        with self.assertRaises(ValueError):count_recurrence([label()],{'PAIRED_EQUAL':[t]})
    def test_protected_label(self):
        l=label();l['split']='validation'
        with self.assertRaises(ValueError):count_recurrence([l],{'PAIRED_EQUAL':[target()]})
    def test_wrong_role(self):
        t=target();t['role']='Lf'
        with self.assertRaises(ValueError):count_recurrence([label()],{'PAIRED_EQUAL':[t]})
    def test_duplicate_target(self):
        with self.assertRaises(ValueError):count_recurrence([label()],{'PAIRED_EQUAL':[target(),target()]})
    def test_duplicate_label_id(self):
        with self.assertRaises(ValueError):count_recurrence([label(),label()],{'PAIRED_EQUAL':[]})
    def test_immutable(self):
        labels=[label()];targets={'PAIRED_EQUAL':[target()]};before=deepcopy((labels,targets));count_recurrence(labels,targets);self.assertEqual((labels,targets),before)
if __name__=='__main__':unittest.main()
