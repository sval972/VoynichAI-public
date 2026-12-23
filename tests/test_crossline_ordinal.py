import unittest,itertools,copy,random
from fractions import Fraction as F
from collections import defaultdict
from src.statistics.crossline_ordinal import frame,score,interpret
from src.statistics.literal_pair_allocation import allocated_indices,buckets
def fixture(reverse=False):
    rows=[];ledger=[]
    for i in range(4):
        ws=['s','aa','bb','t']
        if reverse and i%2:ws=['s','bb','aa','t']
        s=''.join(ws);cuts=[1,3,5];rows.append(dict(source_index=i,locus=f'f1r.{i+1}',page='f1r',group='f1',fold=0,stream=list(s),cuts=cuts,original_prediction_path=f'fixture/p{i}',original_evaluation_path=f'fixture/e{i}'));ledger.append(dict(page='f1r',group='f1',locus=f'f1r.{i+1}',next_locus=f'f1r.{i+2}' if i<3 else None,eligible=i<3,reason=None if i<3 else 'no_eligible_consecutive_next'))
    return rows,ledger,{'f1':dict(split='train',pages=['f1r'])}
class CrosslineOrdinalTests(unittest.TestCase):
    def test_independent_complete_frame_and_unequal_length_probability(self):
        from tools.E1134_ordinal_oracle import rebuild
        for rev in (False,True):
            r,e,s=fixture(rev);self.assertEqual(frame(r,e,s),rebuild(r,e,s))
        r,e,s=fixture();r[1]['stream']=list('sabbt');r[1]['cuts']=[1,2,4];f=frame(r,e,s);self.assertEqual(f['pairs'][0]['expected_probability'],'0');self.assertEqual(f,rebuild(r,e,s))
    def test_native_readiness_requires_fixed_variability_and_groups(self):
        rows=[];ledger=[];split={}
        for i in range(20):
            r,e,s=fixture();g=f'f{i+1}';page=g+'r';split[g]=dict(split='train',pages=[page])
            for q in r:q.update(group=g,page=page,locus=q['locus'].replace('f1r',page),source_index=q['source_index']+10*i)
            for q in e:
                q.update(group=g,page=page,locus=q['locus'].replace('f1r',page));q['next_locus']=q['next_locus'].replace('f1r',page) if q['next_locus'] else None
            rows.extend(r);ledger.extend(e)
        self.assertTrue(frame(rows,ledger,split)['readiness']['ready']);self.assertFalse(frame(rows[:4],ledger[:4],split)['readiness']['ready'])
    def test_tiny_all_allocations_exact_mean_and_labeled_mass(self):
        f=frame(*fixture());self.assertEqual(len(f['pairs']),6);values=[]
        for flags in itertools.product((0,1),repeat=4):
            ids=list(range(16))
            for i,flip in enumerate(flags):
                if flip:ids[i*4+1],ids[i*4+2]=ids[i*4+2],ids[i*4+1]
            values.append(F(score(f,ids)['rate']))
        expected=sum((F(p['expected_probability']) for p in f['pairs']),F(0))/6;self.assertEqual(sum(values,F(0))/16,expected);self.assertEqual(expected,F(1,2));self.assertEqual(F(score(f)['rate']),1);self.assertEqual(F(score(frame(*fixture(True)))['rate']),0)
    def test_qualified_allocation_keeps_every_line_length_role_inventory(self):
        f=frame(*fixture());ids=allocated_indices(f['slots'],'line',random.Random(1134));self.assertEqual(sorted(ids),list(range(16)))
        for i,j in enumerate(ids):
            for k in ('locus_id','length','role'):self.assertEqual(f['slots'][i][k],f['slots'][j][k])
    def test_barriers_and_source_membership(self):
        for key,value in [('next_locus','f1r.9'),('page','f2r'),('group','f2')]:
            r,e,s=fixture();e[0][key]=value
            with self.assertRaises((ValueError,KeyError)):frame(r,e,s)
        r,e,s=fixture();r[1]['fold']=1
        with self.assertRaises(ValueError):frame(r,e,s)
        r,e,s=fixture();s['f1']['split']='val'
        with self.assertRaises(ValueError):frame(r,e,s)
        r,e,s=fixture();e[0]['eligible']=False;e[0]['reason']='paragraph_boundary';self.assertEqual(len(frame(r,e,s)['pairs']),4)
    def test_immobile_unequal_length_and_readiness_not_effect(self):
        r,e,s=fixture();f=frame(r,e,s);self.assertFalse(f['readiness']['ready']);self.assertEqual(f['readiness']['variable_pairs'],6)
        for row in r:row['stream']=list('saaa at'.replace(' ',''));row['cuts']=[1,3,5]
        f=frame(r,e,s);self.assertTrue(all(not p['variable'] for p in f['pairs']));self.assertEqual(f['readiness']['variable_pairs'],0)
    def test_exact_tail_ties_and_group_deletion_conjunction(self):
        f=dict(groups=[dict(group='a',pairs=10,expected_matches='1'),dict(group='b',pairs=10,expected_matches='1')]);obs=dict(group_matches={'a':3,'b':3},rate='3/10');null=[dict(rate='1/10') for _ in range(999)];z=interpret(f,obs,null);self.assertTrue(z['passed']);self.assertEqual(z['upper_tail'],'1/1000');null[0]={'rate':'3/10'};self.assertEqual(interpret(f,obs,null)['upper_tail'],'1/500');obs=dict(group_matches={'a':0,'b':6},rate='3/10');self.assertFalse(interpret(f,obs,null)['passed'])
if __name__=='__main__':unittest.main()
