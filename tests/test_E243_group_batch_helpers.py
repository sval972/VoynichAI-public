import unittest,copy
from tools.E243_group_batch_helpers import selection,validate,unit_index,retained
def fixture():
    roles={l:dict(selected_probe_groups=[f'g{i}' for i in range(6)],context_fit=['context']) for l in ('LA','EN')};messages=[]
    for l in ('LA','EN'):
        for g in roles[l]['selected_probe_groups']:
            for kind in ('natural','shuffled'):messages.append(dict(message_id=l+'|'+g+'|p0',language=l,group=g,paragraph_id='p0',eligible_span_ids=['s0'],normalized_source_sha256='0'*64,prefix_start=0,prefix_end=120,truth='a'*120,kind=kind))
    return messages,roles
class GroupBatch(unittest.TestCase):
    def test_four_each(self):
        m,r=fixture();inv,s=selection(m,r,set());self.assertEqual(len(s),8);self.assertTrue(all(x['shortage']==0 for x in inv))
    def test_distinct(self):
        m,r=fixture();i,s=selection(m,r,set());self.assertEqual(len({(x['language'],x['group']) for x in s}),8)
    def test_excludes_whole_group(self):
        m,r=fixture();i,s=selection(m,r,{m[0]['message_id']});self.assertNotIn(('LA','g0'),{(x['language'],x['group']) for x in s})
    def test_context_rejected(self):
        m,r=fixture();r['LA']['context_fit'].append('g0')
        with self.assertRaises(ValueError):validate(m,r)
    def test_public_group_rejected(self):
        m,r=fixture();r['LA']['selected_probe_groups'].append('16');m[0]['group']='16'
        with self.assertRaises(ValueError):validate(m,r)
    def test_first_source_order(self):
        m,r=fixture();extra=copy.deepcopy(m[:2])
        for x in extra:x['message_id']+='later';x['paragraph_id']='p1'
        m+=extra;i,s=selection(m,r,set());self.assertTrue(all(x['natural_message_index']<24 for x in s))
    def test_deterministic(self):
        m,r=fixture();self.assertEqual(selection(m,r,set()),selection(copy.deepcopy(m),copy.deepcopy(r),set()))
    def test_unknown_source(self):
        m,r=fixture();m[0]['language']='HE'
        with self.assertRaises(ValueError):validate(m,r)
    def test_bad_kind(self):
        m,r=fixture();m[0]['kind']='test'
        with self.assertRaises(ValueError):validate(m,r)
    def test_duplicate_pair(self):
        m,r=fixture();m.append(copy.deepcopy(m[0]))
        with self.assertRaises(ValueError):validate(m,r)
    def test_orphan(self):
        m,r=fixture();m.pop(1)
        with self.assertRaises(ValueError):validate(m,r)
    def test_shuffle_changed_counts(self):
        m,r=fixture();m[1]['truth']='b'+'a'*119
        with self.assertRaises(ValueError):validate(m,r)
    def test_noncanonical(self):
        m,r=fixture();m[0]['truth']='w'+'a'*119
        with self.assertRaises(ValueError):validate(m,r)
    def test_short(self):
        m,r=fixture();m[0]['truth']='a'*119
        with self.assertRaises(ValueError):validate(m,r)
    def test_unit_index(self):self.assertEqual((unit_index(7,'0'),unit_index(7,'0.03')),(30,31))
    def test_unary_retained(self):self.assertTrue(retained(['x'],'a',{'x':['a','b']},'0'))
    def test_merged_rate_support(self):self.assertTrue(retained(['xx'],'aa',{'x':['a']},'0.03'));self.assertFalse(retained(['xx'],'aa',{'x':['a']},'0'))
    def test_empty_identity(self):self.assertTrue(retained([],'',{'x':['a']},'0'));self.assertFalse(retained([],'a',{'x':['a']},'0'))
    def test_unknown(self):self.assertFalse(retained(['z'],'a',{'x':['a']},'0.03'))
    def test_bad_token(self):
        with self.assertRaises(ValueError):retained([''],'a',{'x':['a']},'0')
if __name__=='__main__':unittest.main()
