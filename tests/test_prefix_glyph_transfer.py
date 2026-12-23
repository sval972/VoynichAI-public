import unittest,math
from collections import defaultdict
from fractions import Fraction as F
from src.statistics.prefix_glyph_transfer import PrefixGlyph,split_prefix,score,summarize,decision
from src.statistics.productive_q_words import START,EOS

class Tiny:
    glyphs=('a','b');first={'a':F(1,2),'b':F(1,2)}
    def row(self,h):return {'a':F(1,2),'b':F(1,2)} if h[-1]==' ' else {'a':F(1,4),'b':F(1,4),' ':F(1,4),EOS:F(1,4)}

class PrefixTests(unittest.TestCase):
    def test_exact_rows_class_mass_and_unseen_identity(self):
        law=Tiny();m=PrefixGlyph(law,'aaa aaa ')
        for h in ((START,'a'),('a','a'),('a',' '),('b','b')):
            p=law.row(h);q=m.row(h);self.assertEqual(sum(q.values()),1);self.assertEqual(q.get(' '),p.get(' '));self.assertEqual(q.get(EOS),p.get(EOS));self.assertEqual(sum(q[u] for u in m.glyphs),sum(p[u] for u in m.glyphs))
        self.assertEqual(m.row(('b','b')),law.row(('b','b')))

    def test_prefix_stopping_history_and_target_noninput(self):
        a,b=split_prefix('aa b aaba');self.assertEqual((a,b),('aa b ','aaba'))
        x=score(Tiny(),'aaa aaa aaaa');y=score(Tiny(),'aaa aaa bbbb');self.assertEqual(x['prefix_parameters'],y['prefix_parameters']);self.assertEqual(x['provided_prefix'],y['provided_prefix']);self.assertGreater(x['gain_nats'],0);self.assertLess(y['gain_nats'],0)
        m=PrefixGlyph(Tiny(),a);before=m.snapshot();m.row(('a','a'));m.row(('b','b'));self.assertEqual(before,m.snapshot())

    def test_independent_prior_event_occurrence_formula(self):
        prefix='aaa ab ';m=PrefixGlyph(Tiny(),prefix);occ=[];h=(START,prefix[0])
        for u in prefix[1:]:
            if u!=' ':occ.append((h,u))
            h=(h[-1],u)
        for h in ((START,'a'),('a','a'),('a','b'),('a',' '),('b',' ')):
            p=Tiny().row(h);g=sum(p[u] for u in ('a','b'));n=sum(x==h for x,u in occ)
            for u in ('a','b'):
                c=sum(x==h and z==u for x,z in occ);self.assertEqual(m.row(h)[u],g*(20*(p[u]/g)+c)/(20+n))

    def test_full_prefix_suffix_accounting(self):
        line='aaa aaa aab bb';law=Tiny();x=score(law,line);h=(START,line[0]);terms=[math.log(float(law.first[line[0]]))]
        for u in [*line[1:],EOS]:terms.append(math.log(float(law.row(h)[u])));h=(h[-1],u)
        self.assertAlmostEqual(math.fsum(terms),x['GLOBAL_prefix_log_probability']+x['GLOBAL_suffix_log_probability'],places=12);self.assertEqual(x['nonglyph_gain_nats'],0)

    def test_proper_suffix_mass_and_uniform_tail_bound(self):
        m=PrefixGlyph(Tiny(),'aaa aaa ');alive={m.start_context:F(1)};ended=F(0)
        for t in range(1,17):
            nxt=defaultdict(F)
            for h,p in alive.items():
                for u,q in m.row(h).items():
                    if u==EOS:ended+=p*q
                    else:nxt[h[-1],u]+=p*q
            alive=nxt;self.assertEqual(ended+sum(alive.values()),1);self.assertLessEqual(sum(alive.values()),F(3,4)**(t//2))

    def test_invalid_givens_and_fixed_paired_decision(self):
        for s in ('a b',' a b c','a  b c','a b c '):
            with self.assertRaises(ValueError):split_prefix(s)
        for s in ('a ','a b c ',' a b '):
            with self.assertRaises(ValueError):PrefixGlyph(Tiny(),s)
        gs=[dict(group=str(i),suffix_glyphs=100,gain_bits=2) for i in range(4)];b=summarize(gs,1138);self.assertAlmostEqual(b['summary']['mean'],.02);self.assertEqual(decision([b['summary']]*2),'PREFIX_GLYPH_TRANSFER_SUPPORTED');self.assertEqual(decision([dict(mean=.01,low=.01)]*2),'PREFIX_CRITERION_NOT_MET')

if __name__=='__main__':unittest.main()
