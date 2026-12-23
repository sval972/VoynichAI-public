import unittest,copy,inspect
from src.corpus.supplied_reader_job import validate_job,build_source_job,evaluate_source_job,VIEW,ROLE
def inputs(codes=['a']):
    key={'a':[dict(kind='LETTER_OR_CHUNK',value='T')]};cfg=dict(answer_view=VIEW,expected_relation_role=ROLE,expected_key_codes=1,body_rows=1);manifest=dict(role=ROLE,source_work='AUTHENTIC_CIPHER_CONTROL_DEVELOPMENT_ENTIRE_WORK',not_recovered_key_or_reader_evaluation=True);pair=dict(pair_index=0,pair_role='BODY_FORMAT_CORRESPONDENCE_CANDIDATE',cipher_v1_line_index=0);line=dict(line_index=0,line_kind='BODY',start_byte=0,end_byte=2,raw_utf8_text='a\n',candidate_fields=[dict(text=c) for c in codes]);doc=dict(status='COMPLETE',source_role='CIPHER_INPUT_DEVELOPMENT',lines=[line]);return cfg,manifest,key,[pair],doc
class Tests(unittest.TestCase):
    def source(self,codes=['a']):
        c,m,k,p,d=inputs(codes);return c,build_source_job(c,k,p,d)
    def target(self,source,text='t'):return [dict(row_index=0,parent_pair=source['rows'][0]['parent_pair'],answer_views={VIEW:dict(projected_text=text)})]
    def test_explicit_valid(self):c,m,k,p,d=inputs();self.assertTrue(validate_job(c,m,k))
    def test_missing_view_no_default(self):
        c,m,k,p,d=inputs();del c['answer_view']
        with self.assertRaises(ValueError):validate_job(c,m,k)
    def test_wrong_role(self):
        c,m,k,p,d=inputs();m['role']='UNCONDITIONAL'
        with self.assertRaises(ValueError):validate_job(c,m,k)
    def test_key_count(self):
        c,m,k,p,d=inputs();c['expected_key_codes']=2
        with self.assertRaises(ValueError):validate_job(c,m,k)
    def test_source_no_answer_argument(self):self.assertNotIn('targets',inspect.signature(build_source_job).parameters)
    def test_literal(self):c,s=self.source();self.assertEqual(s['rows'][0]['source_projected_summary']['witness_projected_strings'],['t'])
    def test_source_case(self):c,s=self.source(['A']);self.assertTrue(s['rows'][0]['lattice']['any_reachable_unknown'])
    def test_unknown_abstains(self):
        c,s=self.source(['u']);self.assertEqual(evaluate_source_job(c,s['rows'],self.target(s))['rows'][0]['result']['status'],'ABSTAIN_PARTIAL')
    def test_exact_match(self):
        c,s=self.source();self.assertTrue(evaluate_source_job(c,s['rows'],self.target(s))['rows'][0]['source_only_singleton_equals_target'])
    def test_wrong_target(self):
        c,s=self.source();self.assertFalse(evaluate_source_job(c,s['rows'],self.target(s,'x'))['rows'][0]['source_only_singleton_equals_target'])
    def test_pair_mismatch(self):
        c,s=self.source();targets=self.target(s);targets[0]['parent_pair']=dict(pair_index=1)
        with self.assertRaises(ValueError):evaluate_source_job(c,s['rows'],targets)
    def test_source_role(self):
        c,m,k,p,d=inputs();d['source_role']='TRUTH_ONLY_DEVELOPMENT'
        with self.assertRaises(ValueError):build_source_job(c,k,p,d)
    def test_nonbody_pair(self):
        c,m,k,p,d=inputs();p[0]['pair_role']='CATCHWORD_FORMAT_CORRESPONDENCE_CANDIDATE'
        with self.assertRaises(ValueError):build_source_job(c,k,p,d)
    def test_censor_prefix(self):
        c,m,k,p,d=inputs();s=build_source_job(c,k,p,d,lambda:True);self.assertEqual(s['summary']['status'],'CENSORED');self.assertEqual(s['summary']['unprocessed_parent_pair_indices'],[0])
    def test_target_censor(self):
        c,s=self.source();e=evaluate_source_job(c,s['rows'],self.target(s),lambda:True);self.assertEqual(e['summary']['status'],'CENSORED');self.assertEqual(e['summary']['unprocessed_source_rows'],[0])
    def test_inputs_immutable(self):
        c,m,k,p,d=inputs();before=copy.deepcopy((c,m,k,p,d));build_source_job(c,k,p,d);self.assertEqual((c,m,k,p,d),before)
if __name__=='__main__':unittest.main()
