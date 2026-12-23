import unittest,copy,math,itertools
from fractions import Fraction as F
from src.statistics.persistent_profiles import build_profiles,mixtures,bootstrap,decision,raw_score
from src.statistics.productive_q_words import StoppedUnits
from src.statistics.eligible_line import FrozenRows
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1142_metadata import project,classify_and_join,validate_versions,EXPECTED_SHA,KEYS
from tools.E1142_profile_oracle import fit_components,integrated

class ProfileTests(unittest.TestCase):
    def test_metadata_projection_exact_source_identity_and_unknown_support(self):
        row={k:None for k in KEYS};row.update(source='ZL',source_sha256='zsha',locus_id='l',transcriber='H',page='p',folio_group='g',fold=0,split='train',source_line=1,page_variables={'L':'A','H':'1'},effective_variables={'L':'A'},origins={'L':'page'},codes={'L':'A'},states={'L':'known'});p=project(row,{'ZL':'zsha'});self.assertEqual(p['code_L'],'A');self.assertNotIn('H',p);self.assertNotIn('page_header',p)
        for field,value in (('split','val'),('source_sha256','wrong'),('source','XX')):
            bad=copy.deepcopy(row);bad[field]=value
            with self.assertRaises(AssertionError):project(bad,{'ZL':'zsha'})
        bad=copy.deepcopy(row);bad['text']='FORBIDDEN'
        with self.assertRaises(AssertionError):project(bad,{'ZL':'zsha'})
        projected=[];rs=[]
        for c in ('A','B'):
            for i in range(10):
                g=f'{c}{i}';projected.append(dict(source='ZL',source_sha256='zsha',locus_id=g,transcriber=None,page=g,folio_group=g,fold=i%5,split='train',source_line=i,raw_L=c,effective_L=c,code_L=c,state_L='known',origin_L='page'));rs.append(dict(source_index=len(rs),locus=g,page=g,group=g,fold=i%5))
        z=classify_and_join(projected,{'ZL_EVA':rs});self.assertTrue(z['passes']);bad=copy.deepcopy(projected);bad.append(dict(bad[0],locus_id='unknown',code_L=None,state_L='missing',effective_L=None));z=classify_and_join(bad,{'ZL_EVA':rs});self.assertIsNone(z['teachers']['ZL']['A0']);wrong=copy.deepcopy(rs);wrong[0]['page']='wrong'
        with self.assertRaises(AssertionError):classify_and_join(projected,{'ZL_EVA':wrong})
        thin=[r for r in projected if not (r['code_L']=='A' and int(r['folio_group'][1:])>=5)];thinrows=[r for r in rs if r['group'] in {x['folio_group'] for x in thin}];self.assertFalse(classify_and_join(thin,{'ZL_EVA':thinrows})['passes'])

    def test_version_comparison_without_raw_or_processed_body(self):
        paths=('data/processed/loci.jsonl','data/metadata/folio_split.json');h={p:'same' for p in paths};h.update({'data/raw/transcriptions/ZL3b-n.txt':'zsha','data/raw/transcriptions/IT2a-n.txt':'isha'});a=dict(artifacts={'metadata_loci.jsonl.gz':EXPECTED_SHA},provenance=dict(hashes=h),metadata_loci=20);b=dict(provenance=dict(hashes={p:'same' for p in paths}));self.assertFalse(validate_versions(a,b,EXPECTED_SHA)['raw_or_processed_body_opened']);b['provenance']['hashes'][paths[0]]='other'
        with self.assertRaises(AssertionError):validate_versions(a,b,EXPECTED_SHA)

    def test_component_fit_common_lowerorder_unknown_and_target_noninput(self):
        rows=[dict(group='gA',original_line='aa ab ba'),dict(group='gB',original_line='b bb ab'),dict(group='gU',original_line='ab a bb')];s=StoppedUnits([(tuple(r['original_line']),'LINE') for r in rows],('a','b',' '),forbidden_first=' ').snapshot();x=build_profiles(s,rows,{'gA':'A','gB':'B','query':'A'});y=build_profiles(s,rows,{'gA':'A','gB':'B','query':'B'});self.assertEqual(x,y);self.assertEqual(x['unclassified_fit_groups'],['gU']);self.assertEqual(x['prior_A_exact'],'1/2')
        for c in ('A','B'):
            comp=x['models'][c];self.assertEqual(comp['c0'],s['c0']);self.assertEqual(comp['c1'],s['c1']);law=FrozenRows(comp);engine=ConditionalWordSampler(comp);oracle=SamplingOracle(comp)
            for K in (1,3,8):self.assertAlmostEqual(engine.word_log(K),oracle.word_log(K),places=11)
            for h in (('<START>','a'),('a','b'),('b',' ')):self.assertEqual(sum(law.row(h).values()),1);self.assertGreater(min(law.row(h).values()),0)
            self.assertLessEqual(raw_score(law,'aa ab ba')['raw_log_probability'],0)
        self.assertEqual(x,fit_components(s,rows,{'gA':'A','gB':'B','query':'A'}))

    def test_exact_finite_joint_normalization_marginal_singleton_and_before_update(self):
        p={'A':{'x':F(9,10),'y':F(1,10)},'B':{'x':F(1,10),'y':F(9,10)}};prior=F(2,3)
        for n in (1,2,3):
            shared=F(0);iid=F(0)
            for text in itertools.product('xy',repeat=n):
                a=math.prod(p['A'][u] for u in text);b=math.prod(p['B'][u] for u in text);sp=prior*a+(1-prior)*b;ip=math.prod(prior*p['A'][u]+(1-prior)*p['B'][u] for u in text);z=mixtures([{c:math.log(float(p[c][u])) for c in ('A','B')} for u in text],prior);self.assertAlmostEqual(z['GROUP_STYLE'],math.log(float(sp)),places=12);self.assertAlmostEqual(z['IID_STYLE'],math.log(float(ip)),places=12);shared+=sp;iid+=ip;posterior=prior;seq=F(1)
                for u in text:
                    pred=posterior*p['A'][u]+(1-posterior)*p['B'][u];seq*=pred;posterior=posterior*p['A'][u]/pred
                self.assertEqual(seq,sp)
                audit=integrated([{c:math.log(float(p[c][u])) for c in ('A','B')} for u in text],prior);self.assertAlmostEqual(audit['GROUP_STYLE'],z['GROUP_STYLE'],places=12);self.assertAlmostEqual(audit['IID_STYLE'],z['IID_STYLE'],places=12)
                swapped=mixtures([{'A':math.log(float(p['B'][u])),'B':math.log(float(p['A'][u]))} for u in text],1-prior);self.assertAlmostEqual(z['GROUP_STYLE'],swapped['GROUP_STYLE'],places=12);self.assertAlmostEqual(z['IID_STYLE'],swapped['IID_STYLE'],places=12)
                if n==1:self.assertEqual(z['GROUP_STYLE'],z['IID_STYLE'])
            self.assertEqual(shared,1);self.assertEqual(iid,1)

    def test_opposed_shared_iid_and_strict_strong_baseline_conjunction(self):
        lp=lambda text:[{'A':math.log(.9 if u=='x' else .1),'B':math.log(.1 if u=='x' else .9)} for u in text];same=mixtures(lp('xx'),F(1,2));mixed=mixtures(lp('xy'),F(1,2));self.assertGreater(same['GROUP_STYLE'],same['IID_STYLE']);self.assertLess(mixed['GROUP_STYLE'],mixed['IID_STYLE']);gs=[dict(group=str(i),glyphs=100,gains_bits=dict(GROUP_over_GLOBAL=2,GROUP_over_IID=1,IID_over_GLOBAL=1)) for i in range(4)];b=bootstrap(gs,1142);self.assertEqual(decision([b['summary']]*2),'PERSISTENT_PROFILE_PREDICTIVE_ADVANTAGE');bad=copy.deepcopy(b['summary']);bad['GROUP_over_GLOBAL']['mean']=-.001;self.assertEqual(decision([bad]*2),'PROFILE_CRITERION_NOT_MET')

if __name__=='__main__':unittest.main()
