"""Complete normal-word structural constraint with a learned positive escape."""
from collections import defaultdict
from hashlib import sha256
import json
from math import comb,exp,fsum,log
from pathlib import Path
from random import Random
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1495_grammar as grammar
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1495','data/metadata/E1495_registration.json'
DFA='results/E1495/dfa.json'
DFA_HASH='2cb2a208c65ddd1b6a66910a95ebcd79952b721e64cc7f006709fb8d7e4cfe34'
PROTOCOL='experiments/E1495_COMPLETE_NORMAL_GRAMMAR_PROTOCOL.md'
LAWS=('BASE','GRAMMAR','GIID')
METRICS=('grammar_base','grammar_giid','base_giid')


def sources():return {ph:paths|{DFA:DFA_HASH} for ph,paths in prior.prior.sources().items()}


def full_prefix(words,model,audit):
    if audit:
        return [0.]+[prior.prior.prior.logsum(p+fsum(c.word_log(w) for w in words[:k]) for p,c in zip(model.log_priors,model.components,strict=True)) for k in range(1,len(words)+1)]
    posterior=list(model.log_priors);total=0.;values=[0.]
    for word in words:
        terms=[p+c.word_log(word) for p,c in zip(posterior,model.components,strict=True)]
        density=prior.prior.prior.logsum(terms);total+=density;values.append(total)
        posterior=[x-density for x in terms]
    return values


def summarize(groups,audit,seed):
    old=prior.prior.summarize(groups,audit,seed)
    return {new:old[k] for new,k in zip(METRICS,prior.prior.METRICS,strict=True)}


def moments(words,dfa):
    return [*prior.prior.prior.observed_moments(words),sum(grammar.accepts(dfa,w) for w in words),len(words),comb(len(words),2)]


def view(support,prepared,dfa,audit,seed,budget,checkpoint):
    strata={s:defaultdict(list) for s in ('all','novel')};rows=[];fits={}
    observed=defaultdict(lambda:[0]*5);cohorts={law:[defaultdict(lambda:[0]*5) for _ in range(39)] for law in LAWS}
    hashes={law:[sha256() for _ in range(39)] for law in LAWS}
    for fold,data in prepared.items():
        budget();baseline=[prior.prior.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')]
        changed=[]
        for z,c in zip(('A','B'),baseline,strict=True):
            checkpoint(dict(fold=fold,component=z,status='BEFORE_ACCEPTANCE_MASS'))
            changed.append(grammar.Component(c,dfa,data['classes'][z],audit,budget))
        q=prior.prior.MixtureLaw(baseline,data['probability'],audit)
        g=prior.prior.MixtureLaw(changed,data['probability'],audit)
        fits[str(fold)]=dict(components={z:c.certificate for z,c in zip(('A','B'),changed,strict=True)},
            prior_exact=str(data['probability']),fitting_groups=data['groups'],count_digest=sha256(encode(data['counts'])).hexdigest(),
            class_digests={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()})
        for row,words in data['targets']:
            budget();base_prefix=full_prefix(words,q,audit);gram_prefix=full_prefix(words,g,audit)
            iid=[0.]
            for w in words:iid.append(iid[-1]+g.word_log(w))
            novelty=[w not in data['counts'] for w in words];gains=[]
            for k,w in enumerate(words):
                b=base_prefix[k+1]-base_prefix[k];a=gram_prefix[k+1]-gram_prefix[k];c=iid[k+1]-iid[k]
                values=[(a-b)/prior.prior.LN2,(a-c)/prior.prior.LN2,(b-c)/prior.prior.LN2]
                assert abs(values[0]+values[2]-values[1])<1e-10
                gains.append(values);strata['all'][row['group']].append(values)
                if novelty[k]:strata['novel'][row['group']].append(values)
            assert abs(gains[0][1])<1e-10
            observed[row['group']]=[a+b for a,b in zip(observed[row['group']],moments(words,dfa),strict=True)]
            rows.append({k:row[k] for k in ('source_index','locus','page','group','fold')}|
                dict(novel=novelty,scores=gains,grammar_membership=[grammar.accepts(dfa,w) for w in words],word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng=Random(seed+1000*fold+draw)
            for row,words in data['targets']:
                budget();z=0 if rng.random()<q.probability else 1;seeds=[rng.getrandbits(64) for _ in words]
                outputs=dict(BASE=[baseline[z].draw(Random(s)) for s in seeds],GRAMMAR=[changed[z].draw(Random(s)) for s in seeds],GIID=[g.draw(Random(s)) for s in seeds])
                for law,output in outputs.items():
                    assert len(output)==len(words)
                    cohorts[law][draw][row['group']]=[a+b for a,b in zip(cohorts[law][draw][row['group']],moments(output,dfa),strict=True)]
                    hashes[law][draw].update(encode([row['source_index'],output]))
        checkpoint(dict(fold=fold,fit=fits[str(fold)],hashes={law:[h.hexdigest() for h in hs] for law,hs in hashes.items()}))
    def rates(groups):return [fsum(1000*v[i]/v[4 if i<2 else 3] for v in groups.values())/len(groups) for i in range(3)]
    actual=rates(observed);predictions={}
    for law,draws in cohorts.items():
        for d in draws:
            assert set(d)==set(observed) and all(d[k][3:]==observed[k][3:] for k in d)
        rr=[rates(d) for d in draws];means=[fsum(r[i] for r in rr)/39 for i in range(3)]
        low=[min(r[i] for r in rr) for i in range(3)];high=[max(r[i] for r in rr) for i in range(3)]
        calibrated=all(low[i]<=actual[i]<=high[i] and abs(actual[i]-means[i])<=(2 if i<2 else 10) for i in range(3))
        predictions[law]=dict(rates=rr,means=means,low=low,high=high,calibrated=calibrated,groups=[dict(d) for d in draws],hashes=[h.hexdigest() for h in hashes[law]])
    return dict(support=support,rows=sorted(rows,key=lambda r:r['source_index']),fits=fits,
        summaries={s:summarize(gs,audit,seed) for s,gs in strata.items()},observed=dict(rates=actual,groups=dict(observed)),predictions=predictions)


def decision(views):
    def wins(metric,sign=1):return all(sign*d['summaries'][s][metric]['mean']>.01 and sign*d['summaries'][s][metric]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    winner='GRAMMAR' if wins('grammar_base') and wins('grammar_giid') else 'BASE' if wins('grammar_base',-1) and wins('base_giid') else 'GIID' if wins('grammar_giid',-1) and wins('base_giid',-1) else None
    return dict(winner=winner,outcome=winner+('_SUPPORTED' if all(v['predictions'][winner]['calibrated'] for v in views.values()) else '_PREDICTIVE_ONLY') if winner else 'UNRESOLVED')


def evaluate(read,audit,budget,checkpoint):
    meta=read(prior.prior.META);dfa=read(DFA)
    assert dfa['dfa_states']==733 and dfa['length_bounds']==[0,48]
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET)
        keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        ready[v]=prior.prior.prepare(frame,prior.prior.labels(meta,v,split,folds),audit)
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:d[0] for v,d in ready.items()})
    views={v:view(*d,dfa,audit,1495000+10000*i,budget,lambda row:checkpoint(dict(view=v,**row))) for i,(v,d) in enumerate(ready.items())}
    return dict(views=views,**decision(views))


def selfcheck(audit):
    checks=grammar.selfcheck(audit)
    # Full prefix density must charge changed single-word marginals.
    q=prior.prior.MixtureLaw([prior.Finite(dict(a=.7,b=.3)),prior.Finite(dict(a=.2,b=.8))],prior.Fraction(2,5),audit)
    words=['a','b','a'];a=full_prefix(words,q,audit);b=full_prefix(words,q,not audit)
    assert max(abs(x-y) for x,y in zip(a,b,strict=True))<1e-12
    assert abs(a[1]-q.word_log('a'))<1e-12
    return checks|dict(complete_prefix_densities=True,first_word_marginal_charged=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': complete grammar and probability checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1495.py','tools/E1495_grammar.py',PROTOCOL):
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
                    raw=(ROOT/path).read_bytes();assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(row):
                progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json')
            assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)}
            maximum=prior.strict_compare(result,base.readgz(path))
        raw=encode(result);assert len(raw)<64*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,
            sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
