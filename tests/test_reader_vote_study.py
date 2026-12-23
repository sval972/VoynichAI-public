import unittest
from fractions import Fraction as F

from tools.reader_vote_model import compare_word,predict,summarize
from tools.reader_vote_address import locate

class HistoricalVote(unittest.TestCase):
    def test_known_grades(self):
        for word,label in [('pat','IT'),('pot','ZL'),('pit','neither'),('pop',None),('pt',None),(None,None)]:
            self.assertEqual(compare_word('pat','pot',word),label)

    def test_mask_and_nonunique_anchors(self):
        self.assertEqual(locate('a.X.o',1,3,'a','o'),'addressed')
        self.assertEqual(locate('a.7.o',1,3,'a','o'),'addressed')
        self.assertEqual(locate('a.7.o.a.8.o',1,6,'a','o'),'nonunique_flanks')
        self.assertEqual(locate('a.o',1,3,'a','o'),'word_count')
        self.assertEqual(locate('a.o.o',1,3,'o','o'),'unconfirmed_flanks')

    def test_context_and_paired_opacity(self):
        from collections import Counter
        train=[];book={}
        for i in range(16):
            a,b=('pat','pot') if i%2 else ('ak','ok')
            y='IT' if i%2 else 'ZL'
            train.append((dict(IT=a,ZL=b,sheet=str(i)),y))
            book[str(i)]=Counter({'pat':4,'ok':4})
        p=predict(dict(IT='pat',ZL='pot',sheet='held'),train,book)
        self.assertEqual(p['call'],'IT')
        self.assertEqual(set(p['class_tie']),{'IT','ZL'})
        book['held']=Counter({'pot':100000})
        self.assertEqual(predict(dict(IT='pat',ZL='pot',sheet='held'),train,book),p)
        with self.assertRaises(AssertionError):
            predict(dict(IT='pat',ZL='pot',sheet='1'),train,book)

    def test_unresolved_and_fractional_ties(self):
        p={'call':'IT','class_tie':['IT','ZL']}
        abstain={'call':None,'class_tie':['IT']}
        r=summarize({'a':('s',p),'b':('t',p),'c':('t',abstain)},{'a':'IT','b':None,'c':'ZL'})
        self.assertEqual((r['total'],r['calls'],r['usable']),(3,2,2))
        self.assertEqual(F(r['sheets']['s']['scores']['class']),F(1,2))
        self.assertEqual(r['decision'],'criterion_not_met')
if __name__=='__main__':
    unittest.main()

