import itertools,json,unittest
from src.corpus.page_scoped_json import page_prefix,selected_json
from src.statistics.q_prefix_validation import require_authorization,collect_validation
from src.statistics.q_prefix_conditioning import collect

class ValidationPreparationTests(unittest.TestCase):
    def test_excluded_body_not_parsed(self):
        lines=['{"source_id":"ZL","page":"f57v","body": BROKEN_AND_NOT_JSON',
               '{"source_id":"ZL","page":"f1r","body":"fixture"}']
        selected=list(selected_json(lines,{'f1r'},authorized=True))
        self.assertIsNone(selected[0][2])
        self.assertEqual(selected[1][2]['body'],'fixture')

    def test_quoted_page_and_nested_metadata_refused(self):
        value=json.dumps(dict(source_id='text with "page":"f1r"',page='f57v',body='excluded'))
        self.assertEqual(page_prefix(value),'f57v')
        for line in ('{"tokens":["fixture"],"page":"f1r"}',
                     '{"source_id":{"page":"f1r"},"page":"f57v"}',
                     '{"source_id":"ZL"}', '{"page":null}'):
            with self.assertRaises(ValueError):
                page_prefix(line)

    def test_duplicate_page_and_bad_body_allowed_page_refused(self):
        for line in ('{"page":"f1r","page":"f57v"}', '{"page":"f1r","page":"f1r"}', '{"page":"f1r","body":BAD}'):
            with self.assertRaises(ValueError):
                list(selected_json([line],{'f1r'},authorized=True))

    def test_absent_authorization_refuses_before_source_iteration(self):
        def prohibited_source():
            raise AssertionError('Source must not be entered')
            yield None
        with self.assertRaises(PermissionError):
            list(selected_json(prohibited_source(),{'f1r'}))

    def test_exact_approval_binding(self):
        prep=dict(bindings={'experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md':'protocol'},groups=['g1'],pages=['g1r'])
        approval=dict(status='APPROVED_BY_HUMAN',protocol_sha256='protocol',code_freeze_sha256='code',
                      groups=['g1'],pages=['g1r'],human_instruction='Authored test fixture approval only')
        self.assertTrue(require_authorization(prep,'code',approval))
        for altered in (None,{},dict(approval,pages=['g2r']),dict(approval,groups=['g1','g2']),
                        dict(approval,code_freeze_sha256='other'),dict(approval,human_instruction='')):
            with self.assertRaises(PermissionError):
                require_authorization(prep,'code',altered)

    def test_role_refusal(self):
        row=dict(split='train',tokens=['ay','qa','a'],units=[],page='f1r',folio_group='f1',locus_id='f1r.1')
        with self.assertRaises(ValueError):
            collect_validation([(0,row)],'EVA')

    def test_same_features_on_complete_authored_fixture_grid(self):
        words=[''.join(w) for n in range(1,4) for w in itertools.product('aqy',repeat=n)]
        for i,word in enumerate(words):
            row=dict(split='validation',tokens=['ay',word,'a','qa'],units=[],page='f1r',folio_group='f1',locus_id='f1r.1')
            new,newledger=collect_validation([(i,row)],'EVA')
            # Synthetic copies only: this asserts the feature definition, never changes a real role.
            old,oldledger=collect([(i,dict(row,split='train'))],'EVA')
            self.assertEqual(old,new)
            self.assertEqual(oldledger,[{k:v for k,v in r.items() if k!='analysis_role'} for r in newledger])

if __name__=='__main__':
    unittest.main()
