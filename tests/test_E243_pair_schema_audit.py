import unittest,copy
from hashlib import sha256
from tools.E243_pair_schema_audit import check_pair
from tests.test_E243_group_batch_helpers import fixture

class PairSchema(unittest.TestCase):
    def pair(self):return copy.deepcopy(fixture()[0][:2])
    def test_original_pair_without_optional_hash(self):check_pair(*self.pair())
    def test_original_hash(self):
        a,b=self.pair();b['natural_truth_sha256']=sha256(a['truth'].encode()).hexdigest();check_pair(a,b);check_pair(b,a)
    def test_wrong_hash(self):
        a,b=self.pair();b['natural_truth_sha256']='f'*64
        with self.assertRaises(AssertionError):check_pair(a,b)
    def test_hash_on_natural(self):
        a,b=self.pair();a['natural_truth_sha256']=sha256(a['truth'].encode()).hexdigest()
        with self.assertRaises(AssertionError):check_pair(a,b)
    def test_changed_provenance(self):
        a,b=self.pair();b['group']='different'
        with self.assertRaises(AssertionError):check_pair(a,b)
    def test_changed_counts(self):
        a,b=self.pair();b['truth']='b'+'a'*119
        with self.assertRaises(AssertionError):check_pair(a,b)
    def test_unknown_field(self):
        a,b=self.pair();b['unexpected']='x'
        with self.assertRaises(AssertionError):check_pair(a,b)
if __name__=='__main__':unittest.main()
