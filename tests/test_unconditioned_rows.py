import unittest,itertools,random,math,copy
from collections import Counter
from fractions import Fraction as F
from src.statistics import unconditioned_rows as u
from src.statistics import nonempty_train_rows as data
from tools.unconditioned_rows_oracle import OracleBase,GammaDensity,counts,validate_projection
from src.statistics.random_row_density import RisingDensity,combine,integrated

def finite_lines(alphabet,cap):
    out=[]
    for n in range(1,cap+1):
        for chars in itertools.product(alphabet,repeat=n):
            for gaps in itertools.product((False,True),repeat=n-1):
                line=chars[0]
                for j in range(1,n):line+=(' ' if gaps[j-1] else '')+chars[j]
                out.append(line)
    return out

def owned_source():
    raw=[];old={v:[] for v in ('ZL_EVA','IT_EVA')};split={};folds={}
    for source,total,N,G in [('ZL',2817,682,43),('IT',2647,1575,45)]:
        for i in range(total):
            g=f'OWNED{source}{i%G}';page=g+'r';split[g]=dict(split='train',pages=[page]);folds[g]=(i%G)%5
            eligible=i<N+10;short=N<=i<N+10;tokens=['a'] if short else ['a','b','c']
            reasons=[data.MIN3] if short else [] if i<N else ['not_P0_P1',data.MIN3]
            row=dict(source_id=source,locus_id=f'OWNED.{i}',folio_group=g,page=page,split='train',transcriber=None,line_analysis_exclusions=reasons,locus_type='P0' if eligible else 'L0',alphabet='Eva-',invalid_locus=False,flags=[],strict_tokens=tokens,boundaries=['certain']*(len(tokens)-1),inline_annotations=[],raw_text='OWNED_UNUSED_BODY')
            raw.append(row)
            if i<N:old[source+'_EVA'].append(dict(source_index=i*2+1,locus=row['locus_id'],page=page,group=g,fold=folds[g],line='a b c',K=3,glyphs=3))
    return raw,old,split,folds

class RawRowsTests(unittest.TestCase):
    def base(self,cap=2):return u.Base(['a','b','a b','ba'],alphabet=('a','b'),cap=cap)
    def test_rows_positive_snapshot_and_forced_no_update(self):
        base=self.base();other=u.Base.from_snapshot(base.snapshot());self.assertEqual(other.snapshot(),base.snapshot())
        oracle=OracleBase(['a','b','a b','ba'],alphabet=('a','b'),cap=2);self.assertEqual(oracle.snapshot(),base.snapshot())
        for h in [(u.START,'a'),('a','b'),('a',' '),(' ','b')]:
            options,ps=base.row(h);self.assertEqual(sum(ps),1);self.assertTrue(min(ps)>0);self.assertEqual((options,ps),other.row(h))
            self.assertEqual((options,ps),oracle.row(h))
            if h[-1]==' ':self.assertNotIn(u.EOS,options)
        self.assertFalse(u.extract('a',2)['forced']);self.assertEqual(sum(map(sum,(c.values() for c in u.extract('a b',2)['counts'].values()))),2)
        self.assertTrue(u.extract('a b',2)['forced'])
        for bad in ('',' a','a ','a  b'):
            with self.assertRaises(AssertionError):u.extract(bad,2)
    def test_full_finite_mass_exact(self):
        base=self.base();lines=finite_lines(base.alphabet,2);self.assertEqual(len(lines),10)
        for mode in u.MODES:
            self.assertEqual(sum((u.probability(base,{'g':[line]},mode,True) for line in lines),F(0)),1)
        self.assertEqual(sum((u.probability(base,{'g':[a,b]},'GROUP',True) for a in lines for b in lines),F(0)),1)
    def test_entire_leaf_marginal_and_line_marginals(self):
        base=self.base();lines=finite_lines(base.alphabet,2)
        for line in lines:
            self.assertEqual(u.probability(base,{'g':[line]},'LINE',True),u.probability(base,{'g':[line]},'COHORT',True))
        for a,b in itertools.product(lines[:4],repeat=2):
            expected=u.probability(base,{'a':[a,b]},'GROUP',True)
            marginal=sum((u.probability(base,{'a':[a,b],'b':[c]},'COHORT',True) for c in lines),F(0));self.assertEqual(marginal,expected)
    def test_prequential_vs_rising_group_resets(self):
        base=self.base();groups={'a':['a b','a','ba'],'b':['b','aa']}
        for mode in u.MODES:
            urn=u.Urn(base,mode);terms=[]
            for _,lines in groups.items():
                if mode=='GROUP':urn.reset()
                terms.extend(urn.score(line) for line in lines)
            expected=u.probability(base,groups,mode,True);self.assertAlmostEqual(math.fsum(terms),math.log(float(expected)),12);self.assertAlmostEqual(u.probability(base,groups,mode),math.log(float(expected)),12)
    def test_exact_ticket_and_seeded_sample_replay(self):
        base=self.base(cap=12)
        for mode in u.MODES:
            a,b=u.Urn(base,mode),u.Urn(base,mode);ra,rb=random.Random(1174),random.Random(1174)
            for i in range(100):
                if mode=='GROUP' and i%10==0:a.reset();b.reset()
                x,y=a.sample(ra),b.sample(rb,True);self.assertEqual(x,y);self.assertFalse(x['line'].endswith(' '));self.assertLessEqual(x['glyphs'],12)
            self.assertEqual(ra.getstate(),rb.getstate())
        urn=u.Urn(base,'GROUP');h=('a','b');urn.observe(h,'a');urn.observe(h,'a');urn.observe(h,'b')
        options,prior=base.row(h)
        for unit,p in zip(options,prior):self.assertEqual(urn.predictive(h,unit),(20*p+(2 if unit=='a' else 1 if unit=='b' else 0))/23)
        # All empirical ticket memberships plus the twenty prior tickets reproduce the posterior exactly.
        for unit,p in zip(options,prior):self.assertEqual((20*p+urn.history[h].count(unit))/23,urn.predictive(h,unit))
    def test_projection_sole_exemption_and_literal_subset(self):
        raw,old,split,folds=owned_source();p=data.project(raw,old,split,folds);self.assertTrue(p['ready']);self.assertEqual(len(p['dispositions']),5464)
        self.assertTrue(validate_projection(raw,old,split,folds,p))
        for v in old:self.assertEqual(p['support'][v]['short_lines'],10);self.assertTrue(p['support'][v]['old_subset_exact'])
        raw[682]['line_analysis_exclusions'].append('uncertain_space');raw[682]['flags'].append('uncertain_space');p=data.project(raw,old,split,folds);self.assertTrue(p['ready']);self.assertEqual(p['support']['ZL_EVA']['short_lines'],9);self.assertNotIn(682,{r['source_index'] for r in p['frames']['ZL_EVA']})
        for r in raw:
            if data.MIN3 in r['line_analysis_exclusions']:r['line_analysis_exclusions'].append('linked_fragment')
        p=data.project(raw,old,split,folds);self.assertTrue(p['ready']);self.assertEqual(p['support']['ZL_EVA']['short_lines'],0);self.assertEqual(p['support']['IT_EVA']['short_lines'],0)
        raw,old,split,folds=owned_source();old['ZL_EVA'][0]['line']='a b d'
        with self.assertRaises(AssertionError):data.project(raw,old,split,folds)
    def test_grouped_density_large_counts_and_duplicate_instances(self):
        base=self.base(cap=4096);oracle=OracleBase(['a','b','a b','ba'],alphabet=('a','b'),cap=4096);a=RisingDensity(base);b=GammaDensity(oracle)
        for n in (0,1,2,17,1000,20000):
            c=Counter({'a':n,'b':n//2,u.EOS:n//3})
            self.assertAlmostEqual(a.moment(('a','b'),c),b.moment(('a','b'),c),7)
        rr=[u.extract('a b a',4096),u.extract('ba a',4096)];self.assertEqual(rr,[counts('a b a',4096),counts('ba a',4096)])
        x=combine([(rr[0]['counts'],2),(rr[1]['counts'],0)]);self.assertEqual(x,combine([(rr[0]['counts'],1),(rr[0]['counts'],1)]))
        self.assertAlmostEqual(integrated(a,x),integrated(b,x),10)
    def test_metadata_first_and_no_raw_field_feature(self):
        raw,old,split,folds=owned_source()
        class Trap(dict):
            def __getitem__(self,k):
                if k in ('strict_tokens','flags','raw_text'):raise RuntimeError('Body touched before TRAINgate')
                return super().__getitem__(k)
        raw[0]=Trap(raw[0]);raw[0]['split']='validation'
        with self.assertRaises(AssertionError):data.project(raw,old,split,folds)
        raw,old,split,folds=owned_source();raw[0]['raw_text']=object();self.assertTrue(data.project(raw,old,split,folds)['ready'])
        raw[1]['locus_id']=raw[0]['locus_id']
        with self.assertRaises(AssertionError):data.project(raw,old,split,folds)

if __name__=='__main__':unittest.main()
