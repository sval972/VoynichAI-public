"""Fixed grammar production frequencies versus matched membership conditioning."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
from random import Random
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1495 as original
from tools import E1501 as measurements
from tools import E1502_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1502','data/metadata/E1502_registration.json'
PROTOCOL='experiments/E1502_LEARNED_PRODUCTIONS_PROTOCOL.md'
STRUCTURE='results/E1494/normal_structure.json'
STRUCTURE_HASH='f54528ac8a049cd1ae74e3a1a45ffbd01a2e74e8bcd14ca702c9b7b00b3b342d'
LAWS=('BASE','HARD','PRODUCTION')
METRICS=('production_hard','production_base','hard_base')


def sources():return {ph:paths|{STRUCTURE:STRUCTURE_HASH,original.DFA:original.DFA_HASH} for ph,paths in prior.prior.sources().items()}


def prepare(frame,annotations,dfa,audit):
    support,prepared=prior.prior.prepare(frame,annotations,audit)
    for fold,data in prepared.items():
        for z in ('A','B'):
            n=sum(c for w,c in data['classes'][z].items() if core.grammar.accepts(dfa,w))
            support['fitting'][str(fold)][z]['grammar_accepted_tokens']=n
            data['passes'] &= n>=100
    support['passes'] &= all(d['passes'] for d in prepared.values())
    return support,prepared


def moments(words,dfa):return measurements.moments(words)+[sum(core.grammar.accepts(dfa,w) for w in words),len(words)]


def rates(groups):
    return measurements.rates(groups)+[fsum(1000*v[12]/v[13] for v in groups.values())/len(groups)]


def summarize(groups,audit,seed):
    old=prior.prior.summarize(groups,audit,seed)
    return {new:old[key] for new,key in zip(METRICS,prior.prior.METRICS,strict=True)}


def view(support,prepared,structure,dfa,audit,seed,budget,checkpoint):
    strata={s:defaultdict(list) for s in ('all','novel')};diagnostics={s:defaultdict(list) for s in ('accepted_novel','rejected_novel')};rows=[];fits={};plans=[]
    observed=defaultdict(lambda:[0]*14);cohorts={law:[defaultdict(lambda:[0]*14) for _ in range(39)] for law in LAWS}
    hashes={law:[sha256() for _ in range(39)] for law in LAWS};memberships_verified=0
    for fold,data in prepared.items():
        components={law:[] for law in LAWS};certificates={}
        for z in ('A','B'):
            budget();checkpoint(dict(fold=fold,component=z,status='BEFORE_PRODUCTION_FIT'))
            b=prior.prior.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),audit)
            hard=core.grammar.Component(b,dfa,data['classes'][z],audit,budget)
            rule=core.RuleLaw(structure,data['classes'][z],audit,budget);production=core.Component(hard,rule)
            assert rule.certificate['rejected_tokens']==hard.certificate['rejected']
            assert rule.certificate['accepted_tokens']+rule.certificate['rejected_tokens']==sum(data['classes'][z].values())
            for w in data['classes'][z]:
                assert (structure.parse(w) is not None)==core.grammar.accepts(dfa,w)
                if not core.grammar.accepts(dfa,w):assert abs(production.word_log(w)-hard.word_log(w))<1e-10
            for law,c in zip(LAWS,(b,hard,production),strict=True):components[law].append(c)
            certificates[z]=dict(hard=hard.certificate,production=production.certificate)
            checkpoint(dict(fold=fold,component=z,status='PRODUCTION_FIT_COMPLETE',certificate=certificates[z]))
        models={law:prior.prior.MixtureLaw(cs,data['probability'],audit) for law,cs in components.items()}
        fits[str(fold)]=dict(components=certificates,prior_exact=str(data['probability']),fitting_groups=data['groups'],
            count_digest=sha256(encode(data['counts'])).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()})
        for row,words in data['targets']:
            budget();prefixes={law:original.full_prefix(words,model,audit) for law,model in models.items()}
            novelty=[w not in data['counts'] for w in words];membership=[core.grammar.accepts(dfa,w) for w in words];gains=[]
            assert all(member==(structure.parse(w) is not None) for w,member in zip(words,membership,strict=True))
            for j in range(len(words)):
                inc={law:xs[j+1]-xs[j] for law,xs in prefixes.items()}
                values=[(inc['PRODUCTION']-inc['HARD'])/prior.prior.LN2,(inc['PRODUCTION']-inc['BASE'])/prior.prior.LN2,(inc['HARD']-inc['BASE'])/prior.prior.LN2]
                assert abs(values[0]+values[2]-values[1])<1e-10
                gains.append(values);strata['all'][row['group']].append(values)
                if novelty[j]:
                    strata['novel'][row['group']].append(values)
                    diagnostics['accepted_novel' if membership[j] else 'rejected_novel'][row['group']].append(values)
            actual=moments(words,dfa);observed[row['group']]=[a+b for a,b in zip(observed[row['group']],actual,strict=True)]
            rows.append({k:row[k] for k in ('source_index','locus','page','group','fold')}|
                dict(novel=novelty,grammar_membership=membership,scores=gains,word_digest=sha256(encode(words)).hexdigest(),observed=actual))
        for draw in range(39):
            rng=Random(seed+1000*fold+draw);plan=[]
            for row,words in data['targets']:
                budget();z=0 if rng.random()<models['BASE'].probability else 1;seeds=[rng.getrandbits(64) for _ in words]
                plan.append([row['source_index'],z,seeds]);outputs={law:[components[law][z].draw(Random(s)) for s in seeds] for law in LAWS}
                assert [core.grammar.accepts(dfa,w) for w in outputs['HARD']]==[core.grammar.accepts(dfa,w) for w in outputs['PRODUCTION']]
                memberships_verified+=1
                for law,output in outputs.items():
                    assert len(output)==len(words)
                    cohorts[law][draw][row['group']]=[a+b for a,b in zip(cohorts[law][draw][row['group']],moments(output,dfa),strict=True)]
                    hashes[law][draw].update(encode([row['source_index'],output]))
            plans.append(dict(fold=fold,draw=draw,seed=seed+1000*fold+draw,lines=plan))
            checkpoint(dict(fold=fold,draw=draw,status='FOLD_DRAW_COMPLETE',seed_plan_hash=sha256(encode(plan)).hexdigest(),
                cumulative_hashes={law:hashes[law][draw].hexdigest() for law in LAWS},cumulative_groups={law:dict(cohorts[law][draw]) for law in LAWS}))
    actual=rates(observed);predictions={}
    for law,draws in cohorts.items():
        for d in draws:
            assert set(d)==set(observed) and all(d[g][2]==observed[g][2] and d[g][4]==observed[g][4] and sum(d[g][5:9])==sum(observed[g][5:9]) and d[g][13]==observed[g][13] for g in d)
        rr=[rates(d) for d in draws];means=[fsum(r[i] for r in rr)/39 for i in range(6)]
        low=[min(r[i] for r in rr) for i in range(6)];high=[max(r[i] for r in rr) for i in range(6)]
        calibrated=all(low[i]<=actual[i]<=high[i] and abs(actual[i]-means[i])<=tol for i,tol in ((0,2),(1,2),(5,10)))
        predictions[law]=dict(rates=rr,means=means,low=low,high=high,component_calibrated=calibrated,groups=[dict(d) for d in draws],hashes=[h.hexdigest() for h in hashes[law]])
    assert predictions['HARD']['means'][5]==predictions['PRODUCTION']['means'][5]
    assert all(a[12]==b[12] for aa,bb in zip(cohorts['HARD'],cohorts['PRODUCTION'],strict=True) for g,a in aa.items() for b in [bb[g]])
    return dict(support=support,rows=sorted(rows,key=lambda r:r['source_index']),fits=fits,seed_plans=plans,membership_vectors_verified=memberships_verified,
        summaries={s:summarize(gs,audit,seed) for s,gs in strata.items()},diagnostic_summaries={s:summarize(gs,audit,seed) if gs else None for s,gs in diagnostics.items()},
        diagnostic_counts={s:dict(words=sum(map(len,gs.values())),groups=len(gs)) for s,gs in diagnostics.items()},observed=dict(rates=actual,groups=dict(observed)),predictions=predictions)


def decision(views):
    def wins(metric,sign=1):return all(sign*d['summaries'][s][metric]['mean']>.01 and sign*d['summaries'][s][metric]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    if wins('production_hard') and wins('production_base'):
        outcome='PRODUCTION_COMPONENT_BENEFIT' if all(d['predictions']['PRODUCTION']['component_calibrated'] for d in views.values()) else 'PRODUCTION_SPELLING_ONLY'
    elif wins('production_hard',-1):outcome='MEMBERSHIP_CONTROL_PREFERRED'
    else:outcome='UNRESOLVED'
    return dict(outcome=outcome,claim_scope='WORD_FORMATION_COMPONENT_ONLY',known_sequence_inadequacy=True)


def evaluate(read,audit,budget,checkpoint):
    meta=read(prior.prior.META);g=read(STRUCTURE);dfa=read(original.DFA)
    structure=core.Structure(g['rules'],g['root'],audit)
    assert len(g['rules'])==32 and sum(map(len,g['rules'].values()))==96 and g['root']=='NormalWord'
    assert dfa['source_structure_sha256']==STRUCTURE_HASH and dfa['structurally_unambiguous'] is True
    assert structure.derivations[g['root']]==g['derivation_counts'][g['root']]==dfa['derivation_count']==dfa['distinct_words_including_epsilon']==143124560075240085012
    assert list(structure.bounds[g['root']])==g['length_bounds'][g['root']]==dfa['length_bounds']==[0,48]
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET)
        keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        ready[v]=prepare(frame,prior.prior.labels(meta,v,split,folds),dfa,audit)
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:d[0] for v,d in ready.items()})
    views={v:view(*d,structure,dfa,audit,1502000+10000*i,budget,lambda row:checkpoint(dict(view=v,**row))) for i,(v,d) in enumerate(ready.items())}
    assert sum(len(d['rows']) for d in views.values())==2257 and sum(sum(len(r['novel']) for r in d['rows']) for d in views.values())==17676
    return dict(views=views,**decision(views))


def selfcheck(audit):
    checks=core.selfcheck(audit)
    # Reuse established role/label isolation checks, without calling old mains.
    existing=measurements.selfcheck(audit)
    assert existing['query_label_isolation'] and existing['protected_role_refused']
    dfa=core.grammar.compile_rules({'S':[['a'],['ay'],['qy']]},'S')
    m=moments(['aa','ay','qy'],dfa);assert rates({'owned':m})[3:]==[250.,500.,2000/3]
    return checks|dict(query_label_isolation=True,protected_role_refused=True,unchanged_current_and_coverage_denominators=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': learned-production scientific checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1502.py','tools/E1502_math.py',PROTOCOL):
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
