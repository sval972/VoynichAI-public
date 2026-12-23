import unittest,copy
from src.statistics.finite_support_table_refutation_decision import decide_tables
from src.statistics.finite_support_refutation_verifier import verify_refutation

def cycle(M,A):
    atoms=[chr(0xe800+i) for i in range(A)];values=atoms+[atoms[0]+a for a in atoms];colors={u:values[2*u:2*u+2] for u in range(M)};groups=[]
    for u in range(M):
        v=(u+1)%M;groups.append([[[u,colors[u][0]],[v,colors[v][1]]],[[u,colors[u][1]],[v,colors[v][0]]]])
    return dict(unit_inventory=list(range(M)),atom_alphabet=atoms,groups=groups,max_codeword_length=2)

class DeepRefutationTests(unittest.TestCase):
    def test_large_odd_cycles(self):
        for M in [23,27,37]:
            for A in [59,242]:
                s=cycle(M,A);r=decide_tables(**s);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(verify_refutation(**s,refutation=r['refutation'])['status'],'VERIFIED');depth=[]
                for n in r['refutation']['nodes']:depth.append(1+max([depth[c] for row,c in n['children']],default=0))
                self.assertGreaterEqual(depth[r['refutation']['root_id']],M-1)
    def test_even_cycle_positive(self):
        for A in [59,242]:
            s=cycle(26,A);r=decide_tables(**s);self.assertEqual(r['status'],'POSSIBLE');self.assertIsNone(r['refutation']);key=dict(r['witness']['bindings']);self.assertTrue(all(any(all(key[u]==v for u,v in row) for row in g) for g in s['groups']))
    def test_deep_censor_has_no_proof(self):
        r=decide_tables(**cycle(37,59),max_nodes=15);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertIsNone(r['refutation'])
    def test_deep_branch_corruption(self):
        s=cycle(37,242);r=decide_tables(**s);proof=copy.deepcopy(r['refutation']);node=next(n for n in proof['nodes'] if n['children']);node['children'].pop();self.assertEqual(verify_refutation(**s,refutation=proof)['status'],'INVALID')

if __name__=='__main__':unittest.main()
