import unittest,copy,itertools
from src.statistics.fixed_length_refutation_support import decide_fixed_length_tables
from src.statistics.length_cube_refutation import generalize_profile_negative
from src.statistics.length_cube_refutation_verifier import verify_length_cube

def make(groups,theta=(1,1,2),units=None,alphabet=None,L=2,**kw):
    units=list(range(len(theta))) if units is None else units;alphabet=list('abc') if alphabet is None else alphabet
    lm=dict(zip(units,theta));filtered=[[r for r in g if all(len(v)==lm[u] for u,v in r)] for g in groups]
    r=decide_fixed_length_tables(units,alphabet,filtered,list(theta),max_codeword_length=L,**kw)
    p=generalize_profile_negative(units,alphabet,groups,list(theta),r,max_codeword_length=L) if r['status']=='IMPOSSIBLE' else None
    return units,alphabet,r,p

class CubeTests(unittest.TestCase):
    def check(self,groups,theta=(1,1,2),**kw):
        u,a,r,p=make(groups,theta,**kw);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(p['status'],'GENERALIZED');self.assertEqual(verify_length_cube(u,a,groups,p['proof'],max_codeword_length=kw.get('L',2))['status'],'VERIFIED');return p['proof']
    def test_smaller_cube(self):
        p=self.check([[[[0,'aa']]]]);self.assertEqual(p['assumptions'],[[0,1]])
    def test_empty_factor_empty_cube(self):self.assertEqual(self.check([[]])['assumptions'],[])
    def test_duplicate_rows_first_index(self):
        g=[[[[0,'aa']],[[0,'aa']]],[[[0,'a']]]];p=self.check(g);self.assertEqual(verify_length_cube([0,1,2],list('abc'),g,p)['status'],'VERIFIED')
    def test_omitted_assumption_rejected(self):
        g=[[[[0,'aa']]]];p=self.check(g);p['assumptions']=[];self.assertEqual(verify_length_cube([0,1,2],list('abc'),g,p)['status'],'INVALID')
    def odd(self,n=3):return [[[[i,'a'],[(i+1)%n,'b']],[[i,'b'],[(i+1)%n,'a']]] for i in range(n)]
    def test_deep_empty_cube(self):
        n=17;a=[chr(0xe000+i) for i in range(2*n)];g=[]
        for i in range(n):
            j=(i+1)%n;g.append([[[i,a[2*i]],[j,a[2*j+1]]],[[i,a[2*i+1]],[j,a[2*j]]]])
        p=self.check(g,[1]*n,alphabet=a);self.assertGreater(len(p['nodes']),10);self.assertEqual(p['assumptions'],[])
    def test_missing_branch(self):
        g=self.odd();p=self.check(g,[1]*3);p['nodes'][p['root_id']]['children'].pop();self.assertEqual(verify_length_cube([0,1,2],list('abc'),g,p)['status'],'INVALID')
    def test_cycle_rejected(self):
        g=self.odd();p=self.check(g,[1]*3);p['nodes'][p['root_id']]['children'][0][1]=p['root_id'];self.assertEqual(verify_length_cube([0,1,2],list('abc'),g,p)['status'],'INVALID')
    def test_wrong_child_union(self):
        g=self.odd();p=self.check(g,[1]*3);p['nodes'][0]['bindings']=[];self.assertEqual(verify_length_cube([0,1,2],list('abc'),g,p)['status'],'INVALID')
    def test_digest_change(self):
        g=[[]];p=self.check(g);self.assertEqual(verify_length_cube([0,1,2],list('abc'),[[[[0,'a']]]],p)['status'],'INVALID')
    def test_malformed_assumptions(self):
        g=[[]];p=self.check(g)
        for bad in [[[0,True]],[[0,0]],[[0,3]],[[99,1]],[[0,1],[0,1]],None]:
            q=copy.deepcopy(p);q['assumptions']=bad;self.assertEqual(verify_length_cube([0,1,2],list('abc'),g,q)['status'],'INVALID')
    def test_length_capacity_unused_units(self):
        p=self.check([],theta=[1]*3,alphabet=list('ab'));self.assertEqual(p['kind'],'LENGTH_CAPACITY');p['assumptions'].pop();self.assertEqual(verify_length_cube([0,1,2],list('ab'),[],p)['status'],'INVALID')
    def test_common_capacity(self):
        p=self.check([],theta=[1]*7,alphabet=list('ab'));self.assertEqual(p['kind'],'COMMON_CAPACITY');self.assertEqual(p['assumptions'],[])
    def test_vacuous_positive_has_no_core(self):
        u,a,r,p=make([]);self.assertEqual(r['status'],'POSSIBLE');self.assertIsNone(p)
        with self.assertRaises(ValueError):generalize_profile_negative(u,a,[],[1,1,2],r)
    def test_unknown_has_no_core(self):
        u,a,r,p=make([[[[0,'a']]],[[[1,'b']]]],max_nodes=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertIsNone(p)
    def test_time_censors(self):
        g=[[[[0,'aa']]]];u,a,r,p=make(g);self.assertEqual(generalize_profile_negative(u,a,g,[1,1,2],r,max_seconds=1e-12)['status'],'UNKNOWN_CENSORED');self.assertEqual(verify_length_cube(u,a,g,p['proof'],max_seconds=1e-12)['status'],'UNKNOWN_CENSORED')
    def test_nonconsecutive_L1(self):
        p=self.check([[[[3,'a']]],[[[3,'b']]]],theta=[1,1],units=[3,9],alphabet=list('ab'),L=1);self.assertEqual(p['assumptions'],[])
    def test_all_extensions_of_smaller_cube(self):
        g=[[[[0,'aa']]]];p=self.check(g)
        pool=list('abc')+[''.join(t) for t in itertools.product('abc',repeat=2)]
        for v in itertools.permutations(pool,3):
            if len(v[0])==1:self.assertFalse(any(all(v[u]==code for u,code in r) for r in g[0]))
    def test_wrong_profile_trace_rejected(self):
        g=[[[[0,'aa']]]];u,a,r,p=make(g);r=copy.deepcopy(r);r['unit_lengths']=[2,1,2]
        with self.assertRaises(ValueError):generalize_profile_negative(u,a,g,[1,1,2],r)

if __name__=='__main__':unittest.main()
