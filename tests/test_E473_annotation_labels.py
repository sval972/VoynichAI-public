import unittest
from tools.E473_annotation_labels import inventory,literal

def raw(token='ab',other='ab'):
    return dict(tokenVecs=[dict(tokenIdx=7,gallowId=1,token=token,source='manual',a=[1,2],e=[3,4])],
                gallows=[dict(id=1,tokenIdx=7,token=other,wordVec=[1,2,3,4])])

class LabelTests(unittest.TestCase):
    def test_agreement(self): self.assertEqual(inventory(raw())['exact_nonempty_agreements'],1)
    def test_mismatch(self): self.assertEqual(inventory(raw(other='ac'))['exact_nonempty_agreements'],0)
    def test_missing(self): self.assertEqual(literal(None),dict(state='missing',literal=None))
    def test_duplicate_keys(self):
        r=raw();r['tokenVecs']*=2
        self.assertEqual(inventory(r)['links'][0]['matching_vector_ordinals'],[0,1])
        self.assertEqual(inventory(r)['exact_nonempty_agreements'],0)
    def test_distinct_ordinals(self):
        r=raw();r['tokenVecs'].append(dict(tokenIdx=8,token='ab',a=[1,2],e=[3,4]))
        self.assertEqual([v['source_ordinal'] for v in inventory(r)['vectors']],[0,1])
    def test_empty(self): self.assertEqual(inventory(raw(token=''))['available_vector_tokens'],0)
    def test_non_string(self): self.assertEqual(literal(3)['state'],'non_string')
    def test_literal_not_normalized(self):
        self.assertEqual(inventory(raw(token='a b',other='ab'))['exact_nonempty_agreements'],0)

if __name__=='__main__':unittest.main()
