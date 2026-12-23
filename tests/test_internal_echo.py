import unittest,itertools,tempfile,hashlib,gzip,json
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
from collections import defaultdict
from src.statistics import internal_echo as u
from src.statistics.local_composition_position import transitions
from tools import E1175 as e,E1171 as io

class EchoTests(unittest.TestCase):
    def test_exhaustive_binary_words_independent_algorithms(self):
        for n in range(12):
            for cs in itertools.product('ab',repeat=n):
                w=''.join(cs);truth=any(w[i:i+h]==w[i+h:i+2*h] and len(set(w[i:i+h]))>=2 for h in range(3,n//2+1) for i in range(n-2*h+1))
                self.assertEqual(u.hit(w),truth,w);self.assertEqual(u.hit(w,True),truth,w)
    def test_offsets_longer_halves_constant_runs_no_word_join(self):
        for w in ('abcabc','xabcabcy','abcdabcd','abababab','abcabcabc'):self.assertTrue(u.hit(w));self.assertTrue(u.hit(w,True))
        for w in ('','abcab','aaaaaa','a'*100,'abcabx','abab'):self.assertFalse(u.hit(w));self.assertFalse(u.hit(w,True))
        g=dict(a=[dict(source_index=0,line='abc abc abc'),dict(source_index=1,line='abcabc abcabcabc abcdabcd')])
        a=u.cohort(g);self.assertEqual(a,u.cohort(g,True));self.assertEqual((a['groups'][0]['hits'],a['groups'][0]['words']),(3,6))
        self.assertEqual(a['groups'][0]['lines'][0]['word_hits'],[False]*3)
    def test_allword_equalgroup_singleton_and_negative_weights(self):
        g=dict(a=[dict(source_index=0,line='abcabc a b')],b=[dict(source_index=1,line='a b c d e f')]);x=u.cohort(g)
        self.assertEqual(x,u.cohort(g,True));self.assertEqual(x['T'],'1/6');self.assertEqual((x['pooled_hits'],x['pooled_words']),(1,9));self.assertEqual(len(x['groups']),2)
    def test_same_local_composition_can_differ_in_internal_echo(self):
        seen={};found=None
        for tail in itertools.product('ab',repeat=10):
            line='a'+''.join(tail)+' c d';key=tuple(sorted(transitions(line).items()));hit=u.hit(line.split()[0])
            if key in seen and hit!=seen[key][1]:found=(line,seen[key][0]);break
            seen[key]=(line,hit)
        self.assertIsNotNone(found);a,b=found;self.assertTrue(u.validate(a,b));self.assertTrue(u.validate(a,b,True));self.assertNotEqual(u.hit(a.split()[0]),u.hit(b.split()[0]))
    def test_support_quantiles_margins_and_bothview_conjunction(self):
        cohorts=[]
        for rep in range(39):cohorts.append(dict(groups=[dict(group=str(g),words=100,hits=(g+rep)%2,T=str(F((g+rep)%2,100)),lines=[dict(source_index=g,words=100)]) for g in range(10)],T=str(F(rep,1000000))))
        self.assertTrue(u.support(cohorts)['ready']);cohorts[0]['groups'][0]['words']=101
        with self.assertRaises(AssertionError):u.support(cohorts)
        refs=[dict(T='0')]*39;self.assertEqual(u.compare(dict(T='1/1000'),refs)['flag'],'NOT_FLAGGED');self.assertEqual(u.compare(dict(T='1/999'),refs)['flag'],'UNDER')
        self.assertEqual(u.decision(dict(a=dict(flag='UNDER'),b=dict(flag='OVER'))),'NO_SAME_DIRECTION_INTERNAL_ECHO_MISMATCH')
        self.assertEqual(u.decision(dict(a=dict(flag='UNDER'),b=dict(flag='UNDER'))),'LOCAL_COMPOSITION_INTERNAL_ECHO_MISMATCH_UNDER')
    def test_real_onepass_scope_and_metadata_first_refusal(self):
        with tempfile.TemporaryDirectory(dir=e.R/'tmp') as folder:
            root=Path(folder);self.assertTrue(root.resolve().is_relative_to(e.R.resolve()))
            with patch.object(e,'R',root),patch.object(io,'R',root):
                sources={f'results/E1137/v1/{v}/fold{f}/cohort_{r}.json.gz':'0'*64 for v in ('ZL_EVA','IT_EVA') for f in range(5) for r in range(39)}|{f'results/E1165/v1/{v}/frame.json.gz':'0'*64 for v in ('ZL_EVA','IT_EVA')}
                p=next(iter(sources));dest=root/p;dest.parent.mkdir(parents=True);body=gzip.compress(b'{"owned":true}',mtime=0);dest.write_bytes(body);sources[p]=hashlib.sha256(body).hexdigest();e.sources_valid(sources);e.write(e.LIST,dict(sources=sources));reader=e.Reader('producer',dict(sources=sources));self.assertEqual(reader.read(p),dict(owned=True))
                with self.assertRaises(PermissionError):reader.read(p)
                with self.assertRaises(PermissionError):reader.read('data/raw/forbidden')
                with self.assertRaises(FileExistsError):e.Reader('producer',dict(sources=sources))
        class Trap(dict):
            def __getitem__(self,k):
                if k=='line':raise RuntimeError('Protected body accessed')
                return super().__getitem__(k)
        with self.assertRaises(AssertionError):u.admit(Trap(group='protected'),dict(protected=dict(split='val',pages=[])))
    def test_full_owned_support_failure_leaves_original_effect_absent(self):
        frames={};sources={};split={}
        for vi,(v,N,G) in enumerate((('ZL_EVA',682,43),('IT_EVA',1575,45))):
            rows=[]
            for i in range(N):
                g=f'OWNED{v}_{i%G}';split[g]=dict(split='train',pages=['OWNED']);rows.append(dict(source_index=i,locus=f'OWNED{i}',page='OWNED',group=g,fold=(i%G)%5,K=3,glyphs=3,line='a b c'))
            frames[v]=rows;sources[f'results/E1165/v1/{v}/frame.json.gz']='0'*64
            for f in range(5):
                for rep in range(39):sources[f'results/E1137/v1/{v}/fold{f}/cohort_{rep}.json.gz']='0'*64
        actual_cohort=u.cohort;calls=[]
        def guarded(groups,audit=False):
            calls.append(1);assert len(calls)<=78,'Original motif scoring forbidden after failed support';return actual_cohort(groups,audit)
        def fake_read(reader,p):
            assert p in reader.reg['sources'] and p not in reader.seen;reader.seen.add(p)
            v=next(v for v in frames if '/'+v+'/' in p)
            if p.endswith('frame.json.gz'):return frames[v]
            f=int(p.split('/fold')[1][0]);rep=int(p.rsplit('_',1)[1].split('.')[0]);vi=('ZL_EVA','IT_EVA').index(v)
            return dict(configuration=v,fold=f,rep=rep,seed=1137000+1000000*vi+1000*f+rep,conditional_local_composition=True,records=[dict(**{k:r[k] for k in ('source_index','locus','page','group','fold')},line=r['line'],n_gaps=2,bindings=dict(OWNED='not_followed')) for r in frames[v] if r['fold']==f])
        with tempfile.TemporaryDirectory(dir=e.R/'tmp') as folder:
            root=Path(folder);self.assertTrue(root.resolve().is_relative_to(e.R.resolve()))
            with patch.object(e,'R',root),patch.object(io,'R',root),patch.object(e,'authorize',lambda:dict(sources=sources)),patch.object(e.Reader,'read',fake_read),patch.object(u,'cohort',guarded):
                io.write(e.LIST,dict(sources=sources));io.write('data/metadata/folio_split.json',split)
                e.main();self.assertEqual(len(calls),78);calls.clear();e.main(audit=True)
                self.assertEqual(io.load(e.OUT+'/audit.json')['audit'],'PASS');self.assertEqual(io.load(e.OUT+'/v1/summary.json')['outcome'],'UNASSESSABLE_INTERNAL_ECHO_SUPPORT')
                self.assertFalse(any((root/e.OUT).rglob('observed_echoes.json')))
if __name__=='__main__':unittest.main()
