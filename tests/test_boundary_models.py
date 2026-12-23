import itertools,math,random,unittest
from src.statistics.boundary_models import BoundaryModels,KINDS,context_key
from src.statistics.development_models import partition

class ToyMap:
    def encode(self,word):
        units=[];i=0
        while i<len(word):
            if word[i:i+2]=='aa':units.append('AA');i+=2
            else:units.append(word[i]);i+=1
        return units,None

class BoundaryTests(unittest.TestCase):
    def model(self):return BoundaryModels([['aa','ab','b'],['b','aa','ab'],['ab','b','aa']],ToyMap(),alphabet='ab',strength=2)
    def test_full_locus_mass(self):
        m=self.model()
        for lengths in [(1,1),(1,2,1),(2,1,2)]:
            choices=[[''.join(s) for s in itertools.product('ab',repeat=n)] for n in lengths]
            for kind in KINDS:
                mass=0.
                for line in itertools.product(*choices):
                    bits=sum(m.score(w,kind,line[j-1] if j else None,j,len(line))[0] for j,w in enumerate(line));mass+=2**-bits
                self.assertAlmostEqual(mass,1.,places=12)
    def test_hierarchy_by_hand(self):
        m=self.model();key=context_key('aa',2,1,3);base=m.first('M2P','aa',2,1,3)[0];counts=m.tables['CTX'][key]
        q0=m.first('CTX','aa',2,1,3)[0]
        for c,p,b in zip(m.alphabet,q0,base):self.assertAlmostEqual(p,(counts[c]+2*b)/(sum(counts.values())+2))
        for kind,edge in [('EDGE_EVA','a'),('EDGE_STA','AA')]:
            counts=m.tables[kind][(*key,edge)];ps,_=m.first(kind,'aa',2,1,3)
            for c,p,b in zip(m.alphabet,ps,q0):self.assertAlmostEqual(p,(counts[c]+2*b)/(sum(counts.values())+2))
    def test_baseline_and_inside_unchanged(self):
        m=self.model()
        for kind in KINDS:
            for j,prev in [(0,None),(1,'ba')]:
                bits,d=m.score('aba',kind,prev,j,3);old,dd=m.base.score('aba','M2P')
                self.assertEqual(d['probabilities'][1:],dd['character_probabilities'][1:])
                if j==0 or kind=='M2P':self.assertAlmostEqual(bits,old)
                self.assertAlmostEqual(bits,-sum(math.log2(p) for p in d['probabilities']))
    def test_context_bins_and_no_current_content(self):
        self.assertEqual(context_key('aaaaa',5,1,2),(3,3,'second'))
        self.assertEqual(context_key('a',2,2,4),(1,2,'middle'))
        self.assertEqual(context_key('aa',1,3,4),(2,1,'last'))
        m=self.model()
        self.assertEqual(m.first('CTX','ab',3,2,4),m.first('CTX','ba',8,2,4))
    def test_unseen_exact_backoff(self):
        m=self.model()
        for kind in ['CTX','EDGE_EVA','EDGE_STA']:
            p,d=m.first(kind,'bbb',7,2,5);self.assertTrue(d['backoff'])
            self.assertEqual(p,m.first('M2P','bbb',7,2,5)[0])
    def test_no_cross_locus_counts(self):
        m=BoundaryModels([['aa','b'],['ab','a']],ToyMap(),alphabet='ab')
        for table in m.tables.values():self.assertEqual(sum(sum(c.values()) for c in table.values()),2)
        self.assertNotIn((1,2,'second','b'),m.tables['EDGE_EVA'])
    def test_own_history_generation_replay(self):
        m=self.model()
        for kind in KINDS:
            r=random.Random(91);check=random.Random(91);line=[]
            for j,n in enumerate([2,1,3]):
                prev=line[-1] if line else None;word=m.generate(n,kind,prev,j,3,r);expected=''
                for i in range(n):
                    if i==0:ps=m.first(kind,prev,n,j,3)[0]
                    else:
                        from src.statistics.joint_models import joint_context
                        ps=m.base.probabilities('M2P',joint_context(expected,n))
                    u=check.random();acc=0.
                    for c,p in zip(m.alphabet,ps):
                        acc+=p
                        if u<acc:expected+=c;break
                self.assertEqual(word,expected);line.append(word)
    def test_fit_fold_and_invalid_context(self):
        rows=[{'split':'train','folio_group':'f1','tokens':['aa','ab']},{'split':'train','folio_group':'f2','tokens':['bb','bb']}]
        fit,_=partition(rows,{'f1':0,'f2':1},1);m=BoundaryModels([r['tokens'] for r in fit],ToyMap(),alphabet='ab')
        self.assertNotIn('bb',m.base.vocabulary)
        with self.assertRaises(ValueError):m.first('CTX','aa',2,0,2)
        with self.assertRaises(ValueError):m.first('CTX',None,2,1,2)
        with self.assertRaises(ValueError):m.first('bogus',None,1,0,2)
        with self.assertRaises(ValueError):BoundaryModels([],ToyMap(),alphabet='ab')
