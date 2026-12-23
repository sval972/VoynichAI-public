"""Independent exact audit of E1108, without production module imports."""
import gzip
import hashlib
import json
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import fsum,log2
import random
import time

ROOT=Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    start=time.monotonic()
    destination=ROOT/'results/E1108/v1/audit.json'
    assert not destination.exists()
    reg=load('data/metadata/E1108_preregistration.json')
    for bindings in (reg['bindings'],load('data/metadata/E1108_code_freeze.json')['bindings']):
        for path,digest in bindings.items():
            assert sha(path)==digest,path
    split=load('data/metadata/folio_split.json')
    folds=load('data/metadata/E005_development_folds.json')['folds']
    allrows=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for line in handle:
            row=json.loads(line)
            assert row['split']==split[row['folio_group']]['split']=='train'
            assert row['page'] in split[row['folio_group']]['pages']
            if row['view'] in ('ZL|strict-v1','IT|strict-v1'):
                allrows.append(row)
    summary=load('results/E1108/v1/summary.json')
    ready=load('results/E1108/v1/readiness.json')
    checked=0;normalizations=0;bootstrap=0;contexts_checked=0;totalboundaries=0
    details=[]
    for s in summary['configurations']:
        config=s['configuration'];witness,rep=config.split('_')
        yunit,qunit=('y','q') if rep=='EVA' else ('A2','D1')
        selected=[r for r in allrows if r['view']==witness+'|strict-v1']
        index={}
        for r in selected:
            key=r['page'],int(r['locus_id'].rsplit('.',1)[1])
            assert key not in index
            assert r['locus_type'] in ('P0','P1') and r['locator'] not in '=~&/!'
            index[key]=r
        expected=[];ledger=[]
        def getwords(row):
            return row['tokens'] if rep=='EVA' else row['units']
        def add(a,b,i,j,kind):
            left,right=getwords(a)[i],getwords(b)[j]
            expected.append(dict(kind=kind,group=a['folio_group'],page=a['page'],a_locus=a['locus_id'],b_locus=b['locus_id'],
                a_index=i,b_index=j,c=[min(3,len(left)),min(3,len(right))],b=left[-1]==yunit,q=right[0]==qunit,
                fold=folds[a['folio_group']]))
        for (page,number),a in sorted(index.items()):
            words=getwords(a)
            assert len(words)>=3 and all(words)
            for i in range(len(words)-1):
                add(a,a,i,i+1,'within')
            b=index.get((page,number+1));reason=None
            if b is None:
                reason='no_eligible_consecutive_next'
            else:
                assert a['folio_group']==b['folio_group'] and a['source_sha256']==b['source_sha256']
                assert b['source_line_start']>a['source_line_end']
                if a['paragraph_end'] or b['paragraph_start']:
                    reason='paragraph_boundary'
            if reason is None:
                add(a,b,len(words)-1,0,'cross')
            ledger.append(dict(page=page,locus=a['locus_id'],group=a['folio_group'],next_locus=b['locus_id'] if b else None,
                               eligible=reason is None,reason=reason))
        folder=ROOT/'results/E1108/v1'/config
        with gzip.open(folder/'boundary_eligibility.json.gz','rt',encoding='utf-8') as handle:
            assert json.load(handle)==ledger
        with gzip.open(folder/'predictions.jsonl.gz','rt',encoding='utf-8') as handle:
            saved=[json.loads(line) for line in handle]
        with gzip.open(folder/'models.json.gz','rt',encoding='utf-8') as handle:
            models=json.load(handle)
        order=[r for f in range(5) for r in expected if r['fold']==f]
        assert len(order)==len(saved)
        for row,original in zip(order,saved):
            assert {k:original[k] for k in row}==row
        totalboundaries+=len(expected)
        cross=[r for r in expected if r['kind']=='cross']
        readiness=next(r for r in ready if r['configuration']==config)
        assert readiness==dict(configuration=config,n_cross=len(cross),groups_cross=len({r['group'] for r in cross}),
            n_within=sum(r['kind']=='within' for r in expected),passed=len(cross)>=100 and len({r['group'] for r in cross})>=10)
        oracle_rows=[]
        for fold in range(5):
            fitting=[r for r in expected if r['fold']!=fold]
            evaluation=[r for r in expected if r['fold']==fold]
            assert not {r['group'] for r in fitting}&{r['group'] for r in evaluation}
            snapshot=models[fold]
            assert snapshot['fit_groups']==sorted({r['group'] for r in fitting})
            assert snapshot['eval_groups']==sorted({r['group'] for r in evaluation})
            laws={};tables={}
            for kind in ('within','cross'):
                fittingtype=[r for r in fitting if r['kind']==kind]
                count=Counter((tuple(r['c']),r['b'],r['q']) for r in fittingtype)
                n=len(fittingtype);k=sum(r['q'] for r in fittingtype)
                uncond=F(2*k+1,2*n+2)
                context=defaultdict(Counter);binary=defaultdict(Counter)
                for (c,b,q),v in count.items():
                    context[c][q]+=v;binary[c,b][q]+=v
                original=snapshot[kind]
                assert original['n']==n and original['k']==k
                assert {tuple(r['c']):r['counts'] for r in original['contexts']}=={
                    c:{str(int(q)):v for q,v in counts.items()} for c,counts in context.items()}
                assert {(tuple(r['c']),r['b']):r['counts'] for r in original['binary_contexts']}=={
                    c:{str(int(q)):v for q,v in counts.items()} for c,counts in binary.items()}
                contexts_checked+=len(context)+len(binary)
                laws[kind]={}
                for c in [(a,b) for a in (1,2,3) for b in (1,2,3)]:
                    counts=context.get(c,{})
                    p0=(counts.get(True,0)+20*uncond)/(sum(counts.values())+20)
                    laws[kind][c,None]=p0
                    for b in (False,True):
                        counts=binary.get((c,b),{})
                        laws[kind][c,b]=(counts.get(True,0)+20*p0)/(sum(counts.values())+20)
                tables[kind]=context,binary
            for row,original in zip(evaluation,[r for r in saved if r['fold']==fold]):
                c=tuple(row['c']);b=row['b']
                if row['kind']=='within':
                    p={'RESET':laws['within'][c,None],'CONTINUE':laws['within'][c,b],'ADAPT':laws['within'][c,b]}
                else:
                    reset=laws['cross'][c,None]
                    odds_reset=reset/(1-reset)
                    p0=laws['within'][c,None];p1=laws['within'][c,b]
                    transported_odds=odds_reset*(p1/(1-p1))/(p0/(1-p0))
                    p={'RESET':reset,'CONTINUE':transported_odds/(1+transported_odds),'ADAPT':laws['cross'][c,b]}
                scored={}
                for model,value in p.items():
                    assert 0<value<1 and value+(1-value)==1
                    normalizations+=1
                    target=value if row['q'] else 1-value
                    assert str(target)==original['exact'][model]
                    assert float(target)==original['p'][model]
                    scored[model]=float(target);checked+=1
                ct,bt=tables[row['kind']]
                assert original['support']==dict(context=sum(ct.get(c,{}).values()),binary_context=sum(bt.get((c,b),{}).values()))
                oracle_rows.append(dict(**row,p=scored,support=original['support']))
            assert time.monotonic()-start<reg['phase_seconds']
        pairs={'continue_over_reset':('RESET','CONTINUE'),'adapt_over_reset':('RESET','ADAPT'),
               'continue_over_adapt':('ADAPT','CONTINUE')}
        for kind in ('within','cross'):
            rows=[r for r in oracle_rows if r['kind']==kind]
            grouped=[]
            for group in sorted({r['group'] for r in rows}):
                subset=[r for r in rows if r['group']==group]
                losses={m:fsum(-log2(r['p'][m]) for r in subset)/len(subset) for m in ('RESET','CONTINUE','ADAPT')}
                gains={name:losses[a]-losses[b] for name,(a,b) in pairs.items()}
                grouped.append(dict(group=group,n=len(subset),losses=losses,gains=gains))
            assert grouped==s[kind]['groups']
            assert s[kind]['counts']==dict(y=sum(r['b'] for r in rows),q=sum(r['q'] for r in rows),yq=sum(r['b'] and r['q'] for r in rows))
            rng=random.Random(1108);draws={name:[] for name in pairs}
            for _ in range(2000):
                selectedgroups=[grouped[rng.randrange(len(grouped))] for _ in grouped]
                for name in pairs:
                    draws[name].append(fsum(g['gains'][name] for g in selectedgroups)/len(grouped))
            for name,(a,b) in pairs.items():
                original=s[kind]['gains'][name];ordered=sorted(draws[name])
                group=fsum(g['gains'][name] for g in grouped)/len(grouped)
                token=fsum(log2(r['p'][b]/r['p'][a]) for r in rows)/len(rows)
                assert abs(group-original['equal_group'])<1e-14 and abs(token-original['token'])<1e-14
                for field,q in (('bootstrap_low',.025),('bootstrap_high',.975)):
                    pos=q*1999;i=int(pos);value=ordered[i]+(pos-i)*(ordered[i+1]-ordered[i])
                    assert value==original[field]
                bootstrap+=2000
            for fold in range(5):
                subset=[r for r in rows if r['fold']==fold]
                assert s[kind]['fold_gains'][fold]['n']==len(subset)
                for name,(a,b) in pairs.items():
                    assert abs(fsum(log2(r['p'][b]/r['p'][a]) for r in subset)/len(subset)-
                               s[kind]['fold_gains'][fold]['gains'][name])<1e-14
            for field in ('context','binary_context'):
                assert s['unseen'][kind][field]==sum(r['support'][field]==0 for r in rows)
        details.append(dict(configuration=config,cross=len(cross),within=len(expected)-len(cross)))
    control=all(s['within']['gains']['continue_over_reset']['equal_group']>0 for s in summary['configurations'])
    gains=[s['cross']['gains']['continue_over_reset'] for s in summary['configurations']]
    positive=all(g['equal_group']>.01 and g['bootstrap_low']>0 for g in gains)
    negative=all(g['equal_group']<-.01 and g['bootstrap_high']<0 for g in gains)
    outcome='UNASSESSABLE_POSITIVE_CHECK' if not control else ('CONTINUATION_SUPPORTED' if positive else ('RESET_PREFERRED' if negative else 'INCONCLUSIVE'))
    assert summary['within_check']==control and summary['outcome']==outcome
    result=dict(passed=True,seconds=time.monotonic()-start,configurations=details,boundary_identities=totalboundaries,
        scalar_probabilities=checked,exact_binary_normalizations=normalizations,fitted_context_rows=contexts_checked,
        bootstrap_contrast_replicates=bootstrap,no_production_imports=True,auditor_sha256=sha('tools/audit_E1108.py'))
    destination.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
