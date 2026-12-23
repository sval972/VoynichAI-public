import unittest,itertools,random
from fractions import Fraction as F
from collections import Counter
from src.statistics.free_positional_adequacy import position,permute,cohort,compare,decision

class PositionTests(unittest.TestCase):
    def test_complete_exchangeable_mean_zero_with_duplicate_occurrences(self):
        for words in (['a','bb','ccc'],['a','bb','a','dddd'],['a','bb','ccc','dd','a']):
            values=[]
            for order in itertools.permutations(range(len(words))):
                line=' '.join(words[i] for i in order);r=position(line);values.append(F(r['numerator'],r['denominator']));self.assertEqual(Counter(line.split(' ')),Counter(words))
            self.assertEqual(sum(values,F(0)),0)

    def test_withinline_interior_not_last_pooled_or_lineweighted(self):
        a=position('aaaaa bb c');self.assertEqual(a['D'],3);b=position('a bbbb cccc ddddddddd');self.assertEqual(b['D'],-3);c=cohort({'g1':[a,a,a],'g2':[b]});self.assertEqual(c['D'],0);self.assertEqual(position('a bb ccc dddd')['D'],-1.5)
        for bad in ('a b',' a b c','a b c ','a  b c'):
            with self.assertRaises(ValueError):position(bad)

    def test_uniform_shuffle_replay_inventory_counts_and_validity(self):
        line='aaaaa bb c dd a';words=line.split(' ');r=random.Random(1141);rr=random.Random(1141)
        for _ in range(40):
            new,indices=permute(line,r);order=list(range(len(words)))
            for n in range(len(order),1,-1):j=rr.randrange(n);order[j],order[n-1]=order[n-1],order[j]
            self.assertEqual(indices,order);self.assertEqual(new,' '.join(words[i] for i in order));self.assertEqual(r.getstate(),rr.getstate());self.assertEqual(Counter(new.split(' ')),Counter(words));self.assertEqual(position(new)['glyphs'],position(line)['glyphs'])

    def test_signed_strict_margin_and_both_witness_joint_rule(self):
        def c(x):return dict(D=x)
        base=compare(c(1),[c(1)]*39);sym=compare(c(1),[c(0)]*39);self.assertEqual(base['flag'],'NOT_FLAGGED_BY_THIS_CHECK');self.assertEqual(sym['flag'],'UNDER');self.assertEqual(decision([dict(BASE=base,SYM=sym)]*2),'LOCAL_CONTEXT_ONSET_CHECK_SUPPORTED');self.assertEqual(compare(c(.1),[c(0)]*39)['flag'],'NOT_FLAGGED_BY_THIS_CHECK');self.assertEqual(compare(c(-1),[c(0)]*39)['flag'],'OVER');self.assertEqual(decision([dict(BASE=sym,SYM=sym)]*2),'POSITIONAL_CRITERION_NOT_MET')

if __name__=='__main__':unittest.main()
