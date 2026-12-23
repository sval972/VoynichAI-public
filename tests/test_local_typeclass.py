import unittest,itertools,random,math
from collections import Counter
from fractions import Fraction
from src.statistics.local_typeclass import LocalTypeclass,determinant,event_counts
from tools.E1137_typeclass_oracle import TypeOracle,exact_det
from tools.E1124_line_oracle import LineOracle
from src.statistics.cross_line_collision import statistics

def strings(plan):
    counts=Counter((u,v,z) for u,v,z in plan.edges);out=set()
    def walk(state,rest,letters):
        if not sum(rest.values()):
            if state==plan.root:out.add(''.join(letters[:-1]))
            return
        for edge,n in list(rest.items()):
            u,v,z=edge
            if n and u==state:rest[edge]-=1;walk(v,rest,letters+[z]);rest[edge]+=1
    walk(plan.start,counts,[plan.line[0]]);return out

class TypeTests(unittest.TestCase):
    def test_tiny_all_labelled_trees_orders_and_string_multiplicities(self):
        for line in ('a','aaaaa','ababa','aabaacaa','ab ab','aba baba','abcabca'):
            p=LocalTypeclass(line);choices=[es for i,es in enumerate(p.out) if i!=p.root];vs=[i for i in range(len(p.out)) if i!=p.root];frequencies=Counter();trees=0
            for selected in itertools.product(*choices):
                tree=dict(zip(vs,selected));valid=True
                for v in vs:
                    seen=set()
                    while v!=p.root and v not in seen:seen.add(v);v=p.edges[tree[v]][1]
                    if v!=p.root:valid=False;break
                if not valid:continue
                trees+=1;perms=[list(itertools.permutations([e for e in p.out[v] if e!=tree[v]])) for v in vs]
                for orders in itertools.product(*perms):
                    qs=[[] for _ in p.out]
                    for v,o in zip(vs,orders):qs[v]=list(o)+[tree[v]]
                    frequencies[p.spell(qs)[0]]+=1
            self.assertEqual(trees,p.trees);self.assertEqual(set(frequencies),strings(p));self.assertEqual(len(frequencies),p.size);self.assertEqual(set(frequencies.values()),{p.lifts});self.assertEqual(sum(frequencies.values()),p.labelled)

    def test_independent_paths_rng_exact_counts_and_support(self):
        for line in ('a','aaaaa','aabaacaa','aabaacaa aabaacaa caa abaa','abcabc baac aaac aba'):
            p=LocalTypeclass(line);o=TypeOracle(line);self.assertEqual((p.trees,p.size,p.labelled),(o.trees,o.size,o.labelled));self.assertEqual(p.mobility(),o.support())
            for seed in range(30):
                a=random.Random(seed);b=random.Random(seed);x=p.sample(a);self.assertEqual(x,o.sample(b));self.assertEqual(a.getstate(),b.getstate());self.assertEqual(event_counts(x['line']),event_counts(line));self.assertEqual(Counter(x['line']),Counter(line))

    def test_exact_determinants_with_pivot_loops_and_multiple_primes(self):
        matrices=[[[0,1],[2,3]],[[3,-2],[-1,2]],[[10**13,1],[1,10**13]]]
        for a in matrices:
            d=determinant(a);expected=a[0][0]*a[1][1]-a[0][1]*a[1][0];self.assertEqual(d,expected)
            if d>0:self.assertEqual(exact_det(a,10**27),d)
        self.assertEqual(determinant([]),1);self.assertEqual(determinant([[0,0],[0,1]]),0)

    def test_nontrivial_uniform_strings_and_direct_local_probability(self):
        p=LocalTypeclass('aabaacaa');self.assertGreater(p.size,1)
        for s in strings(p):
            # Arbitrary context-specific rows: equality follows from identical events.
            def score(line):return math.fsum(n*math.log(.01+(sum(map(ord,''.join(state)))+sum(map(ord,z)))%17/20) for (state,z),n in event_counts(line).items())
            self.assertAlmostEqual(score(s),score(p.line),places=12)

    def test_counts_glyphs_collision_positive_negative_and_gate_definition(self):
        line='aabaacaa aabaacaa caa';p=LocalTypeclass(line)
        for i in range(12):
            s=p.sample(random.Random(i))['line'];self.assertEqual(len(s.split()),len(line.split()));self.assertEqual(sorted(s),sorted(line));self.assertFalse('  ' in s);self.assertFalse(s.startswith(' ') or s.endswith(' '))
        self.assertGreater(statistics(['aa bb cc','aa dd ee'])['C'],statistics(['aa bb cc','dd ee ff'])['C'])
        self.assertEqual(LocalTypeclass('abc').mobility()['bag_mobile'],False)

    def test_bad_line_and_hard_cap(self):
        for s in ('',' a','a ','a  b','a'*4097):
            with self.assertRaises(ValueError):LocalTypeclass(s)

if __name__=='__main__':unittest.main()
