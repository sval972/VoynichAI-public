"""Independent E1107 source/count/Fraction audit; no production imports."""
import gzip
import hashlib
import json
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction
from math import fsum, log2
import random
import time

ROOT=Path(__file__).resolve().parents[1]
KINDS=('CTX','EDGE','LEX','REMOTE','STATE')
PAIRS={'state_over_lex':('LEX','STATE'),'lex_over_edge':('EDGE','LEX'),'remote_over_edge':('EDGE','REMOTE')}

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def freeze(value):
    return tuple(freeze(v) for v in value) if isinstance(value,list) else value

def main():
    started=time.monotonic()
    output=ROOT/'results/E1107/v1/audit.json'
    assert not output.exists()
    prereg=load('data/metadata/E1107_preregistration.json')
    for binding in (prereg['bindings'],load('data/metadata/E1107_code_freeze.json')['bindings']):
        for path,digest in binding.items():
            assert sha(path)==digest,path
    split=load('data/metadata/folio_split.json')
    folds=load('data/metadata/E005_development_folds.json')['folds']
    members=load('results/E030/v1/memberships.json')
    raw=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for source_index,line in enumerate(handle):
            item=json.loads(line)
            assert item['split']==split[item['folio_group']]['split']=='train'
            assert item['page'] in split[item['folio_group']]['pages']
            if item['view'] in ('ZL|strict-v1','IT|strict-v1'):
                raw.append((source_index,item))
    summary=load('results/E1107/v1/summary.json')
    counts_checked=0
    predictions_checked=0
    normalizations_checked=0
    bootstrap_checked=0
    maxerror=0.0
    details=[]
    for supplied in summary['configurations']:
        config=supplied['configuration']
        witness,representation=config.split('_')
        alphabet=tuple('abcdefghijklmnopqrstuvxyz') if representation=='EVA' else tuple(
            r['unit'] for r in load('results/E712/v1/'+witness+'_strict-v1_native_STA/analysis.json')['preferences'])
        inputs=[]
        selected=[(idx,item) for idx,item in raw if item['view']==witness+'|strict-v1']
        assert sorted(r['locus_id'] for _,r in selected)==sorted(members[witness+'|strict-v1|native'])
        for source_index,item in sorted(selected,key=lambda pair:pair[1]['locus_id']):
            words=item['tokens'] if representation=='EVA' else item['units']
            assert all(w and set(w)<=set(alphabet) for w in words)
            for index in range(len(words)):
                if index<2:
                    continue
                center=tuple(words[index-1])
                context=(min(3,len(center)),min(3,len(words[index])),
                         'THIRD' if index==2 else ('LAST' if index+1==len(words) else 'MIDDLE'))
                inputs.append(dict(source_index=source_index,locus=item['locus_id'],page=item['page'],group=item['folio_group'],
                    fold=folds[item['folio_group']],index=index,c=context,w=center,e=center[-1],x=words[index-2][-1],y=words[index][0]))
        with gzip.open(ROOT/'results/E1107/v1'/config/'predictions.jsonl.gz','rt',encoding='utf-8') as handle:
            saved=[json.loads(line) for line in handle]
        expected_order=[r for fold in range(5) for r in inputs if r['fold']==fold]
        assert len(saved)==len(expected_order)==supplied['n']
        for row,expected in zip(saved,expected_order):
            assert {k:freeze(row[k]) for k in expected}==expected
        reconstructed=[]
        for fold in range(5):
            fitting=[r for r in inputs if r['fold']!=fold]
            evaluation=[r for r in inputs if r['fold']==fold]
            fitgroups={r['group'] for r in fitting}
            evalgroups={r['group'] for r in evaluation}
            assert not fitgroups&evalgroups
            pooled=Counter(r['y'] for r in fitting)
            tables={k:defaultdict(Counter) for k in KINDS}
            def contexts(r):
                c=r['c'];w=r['w'];e=r['e'];x=r['x']
                return {'CTX':(c,), 'EDGE':(c,e), 'LEX':(c,w), 'REMOTE':(c,e,x), 'STATE':(c,w,x)}
            for r in fitting:
                for kind,ctx in contexts(r).items():
                    tables[kind][ctx][r['y']]+=1
            model=load('results/E1107/v1/'+config+f'/model_fold{fold}.json')
            assert tuple(model['alphabet'])==alphabet
            assert model['pooled']==dict(pooled)
            assert model['fit_groups']==sorted(fitgroups) and model['eval_groups']==sorted(evalgroups)
            assert model['n_fit']==len(fitting) and model['n_eval']==len(evaluation)
            for kind in KINDS:
                original={freeze(r['key']):r['counts'] for r in model['tables'][kind]}
                assert original=={k:dict(v) for k,v in tables[kind].items()}
                assert supplied['complexity'][fold]['rows'][kind]==len(original)
                assert supplied['complexity'][fold]['nonzero_cells'][kind]==sum(len(v) for v in original.values())
                assert supplied['complexity'][fold]['nominal_parameters'][kind]==len(original)*(len(alphabet)-1)
                counts_checked+=len(original)
            base={y:Fraction(2*pooled[y]+1,2*len(fitting)+len(alphabet)) for y in alphabet}
            assert sum(base.values())==1
            cache={}
            def law(kind,r):
                nonlocal normalizations_checked
                ctx=contexts(r)[kind]
                if (kind,ctx) in cache:
                    return cache[kind,ctx]
                parent={'CTX':None,'EDGE':'CTX','LEX':'EDGE','REMOTE':'EDGE','STATE':'LEX'}[kind]
                prior=base if parent is None else law(parent,r)
                distribution=tables[kind].get(ctx,{})
                n=sum(distribution.values())
                answer={y:(distribution.get(y,0)+20*prior[y])/(n+20) for y in alphabet}
                assert sum(answer.values())==1 and min(answer.values())>0
                normalizations_checked+=1
                cache[kind,ctx]=answer
                return answer
            for savedrow,r in zip([q for q in saved if q['fold']==fold],evaluation):
                oracle={k:float(law(k,r)[r['y']]) for k in KINDS}
                for k in KINDS:
                    discrepancy=abs(oracle[k]-savedrow['p'][k])
                    assert discrepancy<1e-12
                    maxerror=max(maxerror,discrepancy)
                    assert savedrow['support'][k]==sum(tables[k].get(contexts(r)[k],{}).values())
                    predictions_checked+=1
                reconstructed.append(dict(**r,p=oracle))
            assert time.monotonic()-started<prereg['phase_seconds']
        groupvalues={}
        for group in sorted({r['group'] for r in reconstructed}):
            rows=[r for r in reconstructed if r['group']==group]
            losses={k:fsum(-log2(r['p'][k]) for r in rows)/len(rows) for k in KINDS}
            groupvalues[group]={name:losses[a]-losses[b] for name,(a,b) in PAIRS.items()}
            original=next(g for g in supplied['groups'] if g['group']==group)
            assert len(rows)==original['n']
            for k in KINDS:
                assert abs(losses[k]-original['losses'][k])<1e-12
        rng=random.Random(1107)
        names=sorted(groupvalues)
        draws={k:[] for k in PAIRS}
        for _ in range(2000):
            chosen=rng.choices(names,k=0) if False else [names[rng.randrange(len(names))] for _ in names]
            for name in PAIRS:
                draws[name].append(fsum(groupvalues[g][name] for g in chosen)/len(chosen))
        for name,(a,b) in PAIRS.items():
            ordered=sorted(draws[name])
            def quantile(q):
                location=q*1999
                lo=int(location)
                return ordered[lo]+(location-lo)*(ordered[lo+1]-ordered[lo])
            gain=fsum(v[name] for v in groupvalues.values())/len(groupvalues)
            original=supplied['gains'][name]
            assert abs(gain-original['equal_group'])<1e-12
            assert abs(quantile(.025)-original['bootstrap_low'])<1e-12
            assert abs(quantile(.975)-original['bootstrap_high'])<1e-12
            assert original['criterion']==(gain>.01 and quantile(.025)>0)
            token=fsum(log2(r['p'][b]/r['p'][a]) for r in reconstructed)/len(reconstructed)
            assert abs(token-original['token'])<1e-12
            bootstrap_checked+=2000
        for fold in range(5):
            rows=[r for r in reconstructed if r['fold']==fold]
            for kind in KINDS:
                assert abs(fsum(-log2(r['p'][kind]) for r in rows)/len(rows)-supplied['folds'][fold]['losses'][kind])<1e-11
        for kind in KINDS:
            assert supplied['support'][kind]==sum(r['support'][kind]>0 for r in saved)
        details.append(dict(configuration=config,n=len(reconstructed),groups=len(groupvalues)))
    assert summary['primary']==all(c['gains']['state_over_lex']['criterion'] for c in summary['configurations'])
    assert summary['secondary']==all(c['gains']['lex_over_edge']['criterion'] for c in summary['configurations'])
    result=dict(passed=True,seconds=time.monotonic()-started,configurations=details,
                count_rows=counts_checked,scalar_probabilities=predictions_checked,exact_normalizations=normalizations_checked,
                bootstrap_contrast_replicates=bootstrap_checked,max_absolute_probability_error=maxerror,
                auditor_sha256=sha('tools/audit_E1107.py'),no_production_imports=True)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
