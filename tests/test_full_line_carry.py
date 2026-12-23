import unittest,math,itertools
from fractions import Fraction as F
from src.statistics.full_line_carry import count_table,score,frame
from src.statistics.word_budget_sampling import fixture_arrays,ConditionalWordSampler
from src.statistics.continuous_line import ContinuousLine
from src.statistics.eligible_line import FrozenRows
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1124_line_oracle import LineOracle
from tools.E1153_oracle import count_table as other_table,score as other_score,frame as other_frame
from src.statistics.productive_q_words import EOS

class IID:
    first={'a':F(1,2),'b':F(1,2)}
    def row(self,h):return self.first if h[-1]==' ' else {'a':F(3,10),'b':F(3,10),' ':F(3,10),EOS:F(1,10)}
class CarryTests(unittest.TestCase):
    def test_iid_identity_and_finite_word_mass(self):
        e=fixture_arrays();t=count_table(e);law=IID();ws=[''.join(xs) for n in (1,2) for xs in itertools.product('ab',repeat=n)];total=0.
        for parts in itertools.product(ws,repeat=3):
            line=' '.join(parts);a=score(law,t,line);b=score(law,t,line,'b');self.assertAlmostEqual(a['conditional_line_log_probability'],b['conditional_line_log_probability'],places=12);total+=math.exp(b['conditional_line_log_probability'])
        self.assertAlmostEqual(total,(1-.6**2)**3,places=11)
    def test_all_count_tables_and_asymmetric_full_density(self):
        snap=ContinuousLine(['ab ba a','b a bb','ab b a','b aa b'],('a','b')).lm.snapshot();a=count_table(ConditionalWordSampler(snap));b=other_table(SamplingOracle(snap));law=FrozenRows(snap);other=LineOracle(snap)
        for k in range(1,65):
            self.assertAlmostEqual(a['reset'][k],b['reset'][k],places=10)
            for u in ('a','b'):self.assertAlmostEqual(a['carry'][u][k],b['carry'][u][k],places=10)
        values=[]
        for prior in (None,'a','b'):
            x=score(law,a,'ab b a',prior);y=other_score(other,b,'ab b a',prior)
            for key in x:self.assertAlmostEqual(x[key],y[key],places=11)
            values.append(x['conditional_line_log_probability'])
        self.assertGreater(max(values)-min(values),.01)
    def test_original_frame_predecessor_and_zero_link_identity(self):
        slots=[]
        for j in (1,2):
            for i,w in enumerate(['ab','a','b']):slots.append(dict(locus_id=f'f1r.{j}',page='f1r',group='f1',fold=0,source_index=j,token_index=i,token=w))
        packet=dict(slots=slots,admitted_edges=[dict(locus='f1r.1',next_locus='f1r.2',page='f1r',group='f1',eligible=True)]);split={'f1':dict(split='train',pages=['f1r'])};a=frame(packet,split);self.assertEqual(a,other_frame(packet,split));self.assertEqual(a[0][1]['predecessor_locus'],'f1r.1');packet['admitted_edges']=[];self.assertEqual(frame(packet,split),other_frame(packet,split));self.assertTrue(all(r['predecessor_locus'] is None for r in frame(packet,split)[0]))
        packet['admitted_edges']=[dict(locus='f1r.2',next_locus='f1r.1',page='f1r',group='f1',eligible=True)]
        with self.assertRaises(ValueError):frame(packet,split)
        split['f1']['split']='validation'
        with self.assertRaises(ValueError):frame(packet,split)
    def test_invalid_count_alphabet_and_previous_refused(self):
        t=count_table(fixture_arrays())
        for line,prev in [('a b',None),('a  b a',None),('a b z',None),('a b a','z')]:
            with self.assertRaises(ValueError):score(IID(),t,line,prev)
