from pathlib import Path
def create(target,text):
    p=Path(target);assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8')
tests=Path('tests/test_finite_support_code_decision.py').read_text(encoding='utf8').replace('finite_support_code_decision import FiniteSupportModel','partial_support_code_decision import PartialSupportModel').replace('FiniteSupportModel','PartialSupportModel')
tests=tests.replace('self.assertEqual(m.width,1);self.assertEqual(m.effective_domain,2)','self.assertEqual(m.width,2);self.assertEqual(m.effective_domain,4)')
extra='''
    def test_aliases_allowed_with_extra_words(self):
        m=make([[0],[1],[2],[0,2]],['0','01','1'])
        self.assertFalse(m.closed_count)
        self.assertEqual(m.check([([1],'01'),([0,2],'01')])['status'],'POSSIBLE')
    def test_private_sentinel_not_other_units_value(self):
        m=make([[0],[1]],['0']);m.solver.add(m.variables[1]==m.sentinel_ids[0]);self.assertEqual(m.check()['status'],'IMPOSSIBLE')
    def test_sentinel_when_every_literal_value_in_pool(self):
        m=PartialSupportModel([[0,1,2,0],[3]],['00110'],[0,1,2,3],A)
        self.assertEqual(len(m.pool),m.domain)
        m.solver.add(m.variables[3]==m.sentinel_ids[3]);r=m.check([([0,1,2,0],'00110')])
        self.assertEqual(r['status'],'POSSIBLE');self.assertNotIn(3,dict(r['witness']['bindings']))
        self.assertEqual(r['witness']['full_completion_count'],6)
    def test_closed_count_implies_concrete_active_units(self):
        m=make([[0],[1]],['0','1']);self.assertTrue(m.closed_count)
        m.solver.add(m.variables[1]==m.sentinel_ids[1]);self.assertEqual(m.check()['status'],'IMPOSSIBLE')
    def test_count_refusal_certificate(self):
        m=make([[0]],['0','1']);self.assertEqual(m.check()['negative_certificate'],'MORE_RAW_TYPES_THAN_WORD_TYPES')
    def test_unused_inventory_not_forced_concrete(self):
        r=make([[0],[1]],['0','1']).check();self.assertEqual(r['status'],'POSSIBLE');self.assertIn(2,r['witness']['unassigned_units'])
    def test_no_observations_force_all_active_sentinels(self):
        m=make([[0],[1],[2]],[])
        for u in m.active:m.solver.add(m.variables[u]==m.sentinel_ids[u])
        r=m.check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],120)
    def test_equal_counts_do_not_require_unique_key(self):
        m=make([[0],[1]],['0','1'])
        self.assertEqual(m.check([([0],'0')])['status'],'POSSIBLE');self.assertEqual(m.check([([0],'1')])['status'],'POSSIBLE')
'''
tests=tests.replace("if __name__=='__main__':unittest.main()",extra+"\nif __name__=='__main__':unittest.main()")
create('tests/test_partial_support_code_decision.py',tests)
for old,new in [('prepare','prepare'),('run','run'),('freeze','freeze'),('verify','verify')]:
    s=Path('tools/'+old+'_E586_support_queries.py').read_text(encoding='utf8').replace('E586','E588').replace('finite_support_code_decision import FiniteSupportModel','partial_support_code_decision import PartialSupportModel').replace('FiniteSupportModel','PartialSupportModel').replace('test_finite_support_code_decision','test_partial_support_code_decision').replace('testsRun==25','testsRun==33').replace('Ran 25 tests','Ran 33 tests').replace('FINITE_SUPPORT','PARTIAL_SUPPORT').replace('finite_support','partial_support')
    if old=='verify':
        s=s.replace("assert compiled['literal_pool']==pool and c['effective_domain_size']==len(pool)+min(3,domain-len(pool)) and c['bit_width']==max(1,(c['effective_domain_size']-1).bit_length()) and compiled['base_smt2'] is not None", "assert c['representation']=='PRIVATE_UNASSIGNED_PARTIAL_EXISTENCE'\n            if c['status']=='COMPLETE' and not c['cardinality_impossible']:\n                assert compiled['literal_pool']==pool and c['effective_domain_size']==len(pool)+3 and c['bit_width']==max(1,(c['effective_domain_size']-1).bit_length()) and compiled['base_smt2'] is not None")
        s=s.replace("else:assert r['native_status']=='unsat' and r['negative_certificate']=='PARTIAL_SUPPORT_BV_UNSAT' and r['witness'] is None", "else:\n                assert r['witness'] is None\n                if c['cardinality_impossible']:assert r['native_status']=='NOT_RUN_FINITE_CERTIFICATE' and r['negative_certificate']=='MORE_RAW_TYPES_THAN_WORD_TYPES'\n                else:assert r['native_status']=='unsat' and r['negative_certificate']=='PARTIAL_SUPPORT_BV_UNSAT'")
    create('tools/'+new+'_E588_support_queries.py',s)
