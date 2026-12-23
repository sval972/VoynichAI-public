"""Known-word exceptions with exact unfamiliar-component and marginal invariants."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import exp,fsum,log
from pathlib import Path
from random import Random
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as science
base,archive,encode=science.base,science.archive,science.encode
OUT,REG='results/E1493','data/metadata/E1493_registration.json'
PROTOCOL='experiments/E1493_KNOWN_WORD_EXCEPTIONS_PROTOCOL.md'


class Component:
    def __init__(self,owner,z):self.owner,self.z,self.proposals,self.accepted=owner,z,0,0
    def word_log(self,w):
        o=self.owner
        if w not in o.odds:return o.q.components[self.z].word_log(w)
        x=o.odds[w]+o.bias
        return o.q.word_log(w)+science.logsigmoid(x if self.z==0 else -x)-o.log_priors[self.z]
    def draw(self,rng):
        o=self.owner
        for _ in range(10000):
            self.proposals+=1;word=o.q.draw(rng)
            if word in o.odds:
                if o.audit:
                    odds=exp(o.bias)*float(o.ratios[word]);gate=odds/(1+odds) if self.z==0 else 1/(1+odds)
                else:
                    x=o.odds[word]+o.bias;gate=exp(science.logsigmoid(x if self.z==0 else -x))
            else:
                log_gate=o.log_priors[self.z]+o.q.components[self.z].word_log(word)-o.q.word_log(word)
                o.certificate['maximum_positive_log_gate']=max(o.certificate['maximum_positive_log_gate'],log_gate)
                assert log_gate<=1e-12
                gate=exp(min(0.,log_gate))
            if rng.random()<gate:self.accepted+=1;return word
        raise AssertionError('Known-exception rejection cap; preserve partial')


class Exceptions:
    def __init__(self,q,classes,audit,vocabulary=None):
        self.q,self.probability,self.log_priors,self.alphabet,self.audit=q,q.probability,q.log_priors,q.alphabet,audit
        vocabulary=sorted(set(classes['A'])|set(classes['B'])) if vocabulary is None else sorted(vocabulary)
        self.ratios={w:Fraction(2*classes['A'][w]+1,2*classes['B'][w]+1) for w in vocabulary}
        self.odds={w:log(float(self.ratios[w])) if audit else log((classes['A'][w]+.5)/(classes['B'][w]+.5)) for w in vocabulary}
        masses=[exp(q.word_log(w)) for w in vocabulary]
        known=[fsum(exp(c.word_log(w)) for w in vocabulary) for c in q.components]
        assert all(0<=x<=1 for x in known)
        targets=[q.probability*known[0],(1-q.probability)*known[1]]
        assert abs(fsum(masses)-fsum(targets))<1e-12
        def average(b):
            values=[p*exp(science.logsigmoid(self.odds[w]+b)) for w,p in zip(vocabulary,masses,strict=True)]
            return fsum(reversed(values)) if audit else fsum(values)
        lo,hi=-128.,128.;assert average(lo)<targets[0]<average(hi)
        for _ in range(200):
            mid=(lo+hi)/2
            if average(mid)<targets[0]:lo=mid
            else:hi=mid
            if audit and hi-lo<1e-14:break
        self.bias=(lo+hi)/2;mean=average(self.bias)
        complement=fsum(p*exp(science.logsigmoid(-self.odds[w]-self.bias)) for w,p in zip(vocabulary,masses,strict=True))
        assert abs(mean-targets[0])<1e-12 and abs(complement-targets[1])<1e-12
        newknown=[mean/q.probability,complement/(1-q.probability)]
        self.certificate=dict(vocabulary=len(vocabulary),bias=self.bias,known_Q_mass=fsum(masses),
            old_component_known_mass=known,new_component_known_mass=newknown,
            normalizers=[newknown[i]+1-known[i] for i in (0,1)],known_gate_residual=mean-targets[0],
            maximum_positive_log_gate=0.,unfamiliar_component_density='EXACT_ORIGINAL_B_Z')
        self.components=[Component(self,z) for z in (0,1)]
    def word_log(self,w):return self.q.word_log(w)


def rename(obj):
    names={'LEXICAL':'EXCEPTIONS','lexical':'exceptions','glyph_lexical':'glyph_exceptions','lexical_iid':'exceptions_iid'}
    if isinstance(obj,dict):return {names.get(k,k):rename(v) for k,v in obj.items()}
    if isinstance(obj,list):return [rename(x) for x in obj]
    if isinstance(obj,str) and obj.startswith('LEXICAL_'):return obj.replace('LEXICAL_','EXCEPTIONS_',1)
    return names.get(obj,obj) if isinstance(obj,str) else obj


def evaluate(read,audit,budget,checkpoint):
    meta=read(science.prior.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET)
        keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        ready[v]=science.prior.prepare(frame,science.prior.labels(meta,v,split,folds),audit)
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:d[0] for v,d in ready.items()})
    views={}
    for vi,(v,(support,prepared)) in enumerate(ready.items()):
        vocabularies={}
        for data in prepared.values():
            key=sha256(encode(data['classes'])).hexdigest();vocab=sorted(data['counts'])
            assert key not in vocabularies or vocabularies[key]==vocab
            vocabularies[key]=vocab
        previous=science.Lexical
        def constructor(q,classes,is_audit):return Exceptions(q,classes,is_audit,vocabularies[sha256(encode(classes)).hexdigest()])
        try:
            science.Lexical=constructor
            views[v]=science.view(support,prepared,audit,1493000+10000*vi,budget,lambda row:checkpoint(dict(view=v,**row)))
        finally:science.Lexical=previous
    return rename(dict(views=views,**science.decision(views)))


def selfcheck(audit):
    unchanged=science.selfcheck(audit)
    components=[science.Finite(dict(a=.5,b=.2,aa=.2,bb=.1)),science.Finite(dict(a=.1,b=.5,aa=.1,bb=.3))]
    q=science.prior.MixtureLaw(components,Fraction(2,5),audit)
    counts={'A':Counter(a=9,b=1,aa=2),'B':Counter(a=1,b=10,aa=1)}
    model=Exceptions(q,counts,audit)
    for z,c in enumerate(model.components):
        assert abs(fsum(exp(c.word_log(w)) for w in ('a','b','aa','bb'))-1)<1e-12
        assert c.word_log('bb')==q.components[z].word_log('bb')
        known=fsum(exp(c.word_log(w)) for w in ('a','b','aa'))
        assert abs(known-model.certificate['old_component_known_mass'][z])<1e-12
    for w in ('a','b','aa','bb'):
        assert abs(science.prior.prior.logsum(p+c.word_log(w) for p,c in zip(model.log_priors,model.components,strict=True))-q.word_log(w))<1e-12
    baseline=science.prefixes(['a','bb'],q,audit);changed=science.prefixes(['a','bb'],model,audit)
    assert abs((baseline[2]-baseline[1])-(changed[2]-changed[1]))>1e-5
    peer=Exceptions(q,counts,not audit)
    swapped=Exceptions(science.prior.MixtureLaw(list(reversed(components)),Fraction(3,5),audit),{'A':counts['B'],'B':counts['A']},not audit)
    for n in range(1,5):
        for words in product(('a','b','aa','bb'),repeat=n):
            x=science.prefixes(words,model,audit);y=science.prefixes(words,peer,not audit);z=science.prefixes(words,swapped,not audit)
            assert max(abs(a-b) for a,b in zip(x,y,strict=True))<1e-11
            assert max(abs(a-b) for a,b in zip(x,z,strict=True))<1e-11
    for z in (0,1):
        for seed in range(100):assert model.components[z].draw(Random(seed))==peer.components[z].draw(Random(seed))
        assert model.components[z].proposals==peer.components[z].proposals
    same=science.prior.MixtureLaw([components[0],components[0]],Fraction(2,5),audit)
    blind=Exceptions(same,{'A':Counter(a=2,b=2,aa=2),'B':Counter(a=2,b=2,aa=2)},audit)
    assert max(abs(c.word_log(w)-same.word_log(w)) for c in blind.components for w in ('a','b','aa','bb'))<1e-12
    return dict(unchanged_base_checks=unchanged,exception_normalizers=True,common_Q=True,
        same_known_class_mass=True,exact_unfamiliar_component_density=True,
        unfamiliar_forecast_changes_only_after_prefix=True,independent_prefixes=True,
        independent_rejection=True,label_swap=True,identity_blind_negative=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==science.prior.sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': known/unfamiliar invariants and reused checks pass, no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1493.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<600
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=4*1024**2)
                else:
                    raw=(ROOT/path).read_bytes();assert len(raw)<4*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(record):
                progress.write(encode(record).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json')
            assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)}
            maximum=science.strict_compare(result,base.readgz(path))
        raw=encode(result);assert len(raw)<64*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,sources_consumed=consumed,
            outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
