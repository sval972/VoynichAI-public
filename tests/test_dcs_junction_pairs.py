import unittest
from copy import deepcopy
from src.corpus.dcs_junction_pairs import misc_layer,source_pairs,summarize

def projection(misc1='Unsandhied=ab',misc2='Unsandhied=cd',form='abcd',status='ACCEPTED_STRUCTURAL_FORM'):
    def row(kind,ids,line,form,misc):return dict(kind=kind,ids=ids,line_ordinal=line,fields=['',form,'','','','','','','',misc])
    return dict(blocks=[dict(block_ordinal=0,status=status,source_line_ordinals=[1,2,3],comment_vs_reconstruction='EXACT_SOURCE_LAYER_AGREEMENT',
        records=[row('MWT',[1,2],1,form,'_'),row('TOKEN',[1],2,'ab',misc1),row('TOKEN',[2],3,'cd',misc2)],surface_tokens=[dict(source_line_ordinal=1,kind='MWT',token_ids=[1,2],FORM=form)])])
def run(p):return source_pairs(p,0,'source','hash','group','PRIOR_TRAIN')
class DCSJunctionPairTests(unittest.TestCase):
    def test_missing(self):self.assertEqual(misc_layer('_')['unsandhied_state'],'MISSING_KEY')
    def test_empty_field_distinct(self):self.assertEqual(misc_layer('')['raw'],'')
    def test_empty_value(self):self.assertEqual(misc_layer('Unsandhied=')['unsandhied_state'],'EMPTY_VALUE')
    def test_underscore_value(self):self.assertEqual(misc_layer('Unsandhied=_')['unsandhied_state'],'UNDERSCORE_VALUE')
    def test_duplicate(self):self.assertEqual(misc_layer('Unsandhied=a|Unsandhied=b')['unsandhied_state'],'DUPLICATE_KEY')
    def test_bare_entry(self):self.assertEqual(misc_layer('Unsandhied=a|bare')['unsandhied_state'],'MALFORMED_MISC')
    def test_empty_entry(self):self.assertEqual(misc_layer('Unsandhied=a||X=y')['unsandhied_state'],'MALFORMED_MISC')
    def test_value_equals_preserved(self):self.assertEqual(misc_layer('Unsandhied=a=b')['usable_unsandhied'],'a=b')
    def test_unicode_no_normalization(self):
        a=misc_layer('Unsandhied=a\u0304');self.assertEqual(a['usable_unsandhied'],'a\u0304');self.assertNotEqual(a['usable_unsandhied'],'ā')
    def test_false_marker_still_unknown(self):
        a=misc_layer('Unsandhied=a|UnsandhiedReconstructed=False');self.assertTrue(a['reconstruction_key_present']);self.assertEqual(a['reconstruction_semantics'],'UNKNOWN_NOT_HARDENED')
    def test_complete_join(self):
        p=run(projection())['pairs'][0];self.assertEqual(p['status'],'COMPLETE_UNFLAGGED');self.assertEqual(p['derived_concatenated_unsandhied'],'abcd')
    def test_missing_child_value_kept(self):
        p=run(projection(misc2='_'))['pairs'][0];self.assertEqual(p['status'],'INCOMPLETE');self.assertEqual(p['child_unsandhied_values'],['ab',None]);self.assertIsNone(p['FORM_equals_concatenated_unsandhied'])
    def test_actual_missing_child_rejected(self):
        p=projection();p['blocks'][0]['records'].pop()
        with self.assertRaises(ValueError):run(p)
    def test_parent_flag(self):
        p=projection();p['blocks'][0]['records'][0]['fields'][9]='UnsandhiedReconstructed=False';self.assertEqual(run(p)['pairs'][0]['status'],'COMPLETE_RECONSTRUCTION_KEY_PRESENT')
    def test_changed_form_no_causal_inference(self):
        p=run(projection(form='axd'))['pairs'][0];self.assertFalse(p['FORM_equals_concatenated_unsandhied']);self.assertFalse(p['original_orthography_or_phonology_certified'])
    def test_refused_preserved(self):
        r=run(projection(status='REFUSED_SCHEMA'));self.assertEqual(r['pairs'],[]);self.assertEqual(r['dispositions'][0]['status'],'REFUSED_SCHEMA')
    def test_empty_source(self):
        r=run(dict(blocks=[dict(block_ordinal=0,status='DOCUMENTARY_ONLY',source_line_ordinals=[1]) ]));self.assertEqual(r['words'],[]);self.assertEqual(summarize(**r)['source_files'],1)
    def test_protected_role(self):
        with self.assertRaises(ValueError):source_pairs(projection(),0,'s','h','g','PRIOR_VAL')
    def test_immutable(self):
        p=projection();q=deepcopy(p);run(p);self.assertEqual(p,q)
    def test_singleton(self):
        p=projection();b=p['blocks'][0];b['records']=b['records'][1:2];b['surface_tokens']=[dict(source_line_ordinal=2,kind='TOKEN',token_ids=[1],FORM='ab')]
        self.assertEqual(run(p)['pairs'][0]['surface_kind'],'TOKEN')
if __name__=='__main__':unittest.main()
