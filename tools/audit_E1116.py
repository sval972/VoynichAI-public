"""Independent fitting-only novelty, exact density-factor and conservation audit."""
import gzip,hashlib,json,time,random,sys
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import fsum,log2
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1112_word_oracle import OraclePrior
CLASSES=('KNOWN_SURFACE','NEW_UNSUPPORTED','NEW_SURFACE_KNOWN_BASE','NEW_BASE')
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def close(a,b):assert abs(a-b)<1e-12,(a,b)
def canon(word,q):
    if word[0]!=q:return tuple(word)
    return tuple(word[1:]) if len(word)>1 and word[1]!=q else None
def novelty(word,q,W,B):
    b=canon(word,q)
    if tuple(word) in W:return 'KNOWN_SURFACE',b
    if b is None:return 'NEW_UNSUPPORTED',None
    return ('NEW_SURFACE_KNOWN_BASE' if b in B else 'NEW_BASE'),b
def main():
    start=time.monotonic();out=ROOT/'results/E1116/v1/audit.json';assert not out.exists()
    for receipt in ('data/metadata/E1116_preregistration.json','data/metadata/E1116_code_freeze.json'):
        for p,h in load(receipt)['bindings'].items():assert sha(p)==h,p
    freeze=ROOT/'data/metadata/E1116_audit_freeze.json';assert not freeze.exists()
    prod=[p for p in (ROOT/'results/E1116/v1').rglob('*') if p.is_file()]
    freeze.write_text(json.dumps(dict(before_independent_audit=True,bindings={'tools/audit_E1116.py':sha('tools/audit_E1116.py')},
        production_bindings={p.relative_to(ROOT).as_posix():sha(p.relative_to(ROOT)) for p in prod}),indent=2)+'\n',encoding='utf-8')
    splits=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds']
    members=load('results/E030/v1/memberships.json');source=[]
    for i,l in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8')):
        r=json.loads(l);assert r['split']==splits[r['folio_group']]['split']=='train'
        assert r['page'] in splits[r['folio_group']]['pages']
        if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((i,r))
    ready=load('results/E1116/v1/readiness.json');summary=load('results/E1116/v1/summary.json');oldsummary=load('results/E1112/v1/summary.json')
    decisions=[];checked=drawcount=0;details=[]
    for config in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA'):
        w,rep=config.split('_');q,y=('q','y') if rep=='EVA' else ('D1','A2')
        rows=sorted([(i,r) for i,r in source if r['view']==w+'|strict-v1'],key=lambda z:z[1]['locus_id'])
        assert [r['locus_id'] for _,r in rows]==sorted(members[w+'|strict-v1|native'])
        events=[]
        for i,r in rows:
            words=[tuple(x) for x in r['tokens' if rep=='EVA' else 'units']]
            for j in range(1,len(words)):
                role='SECOND' if j==1 else ('LAST' if j+1==len(words) else 'INTERIOR')
                events.append(dict(source_index=i,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=folds[r['folio_group']],index=j,word=list(words[j]),previous_end=words[j-1][-1],role=role))
        classified=gz(f'results/E1116/v1/{config}/classified.json.gz');expected=[];vocab=[]
        for fold in range(5):
            fitting=[r for r in events if r['fold']!=fold];evaluation=[r for r in events if r['fold']==fold]
            rawcounts=defaultdict(Counter);basecounts=defaultdict(Counter)
            for r in fitting:
                word=tuple(r['word']);rawcounts[r['role']][word]+=1;b=canon(word,q)
                if b is not None:basecounts[r['role']][b]+=1
            model=gz(f'results/E1112/v1/{config}/model_fold{fold}.json.gz')
            for name,table in (('raw',rawcounts),('base',basecounts)):
                actual={r['role']:{tuple(word):n for word,n in r['entries']} for r in model[name]['words']}
                assert actual==dict(table)
            W=set(w for d in rawcounts.values() for w in d);B=set(b for d in basecounts.values() for b in d)
            vocab.append(dict(fold=fold,raw_word_types=len(W),base_types=len(B)))
            original=gz(f'results/E1112/v1/{config}/predictions_fold{fold}.json.gz');assert len(original)==len(evaluation)
            prior=OraclePrior(model['raw'],q)
            qcounts={(r['role'],r['b']):r['counts'] for r in model['rawqy']}
            assert set(model['fit_groups'])=={r['group'] for r in fitting}
            assert set(model['evaluation_groups'])=={r['group'] for r in evaluation}
            for i,(r,sourceevent) in enumerate(zip(original,evaluation)):
                assert {k:r[k] for k in sourceevent}==sourceevent
                category,b=novelty(r['word'],q,W,B)
                assert r['channel_supported']==(b is not None)
                assert F(r['p']['RAW'])==prior.probability(r['word'],r['role'])
                mass=prior.mass(r['role'],True);counts=qcounts.get((r['role'],r['previous_end']==y),{})
                adjusted=(int(counts.get('1',0))+20*mass)/(sum(counts.values())+20)
                factor=adjusted/mass if r['word'][0]==q else (1-adjusted)/(1-mass)
                assert F(r['p']['RAW_QY'])/F(r['p']['RAW'])==factor
                expected.append(dict(**r,canonical_base=list(b) if b is not None else None,novelty=category,
                    original_prediction_path=f'results/E1112/v1/{config}/predictions_fold{fold}.json.gz',original_prediction_index=i))
                checked+=1
        assert expected==classified
        new=[r for r in expected if r['novelty']=='NEW_BASE'];ng=Counter(r['group'] for r in new)
        readyexpected=dict(n=len(expected),new_base_occurrences=len(new),new_base_groups=len(ng),group_new_base_counts=dict(sorted(ng.items())),ready=len(new)>=100 and len(ng)>=10,configuration=config,vocabularies=vocab)
        assert readyexpected==next(r for r in ready if r['configuration']==config) and readyexpected['ready']
        actual=next(s for s in summary['configurations'] if s['configuration']==config);assert actual['readiness']==readyexpected
        def g(r):return log2(float(F(r['p']['RAW_QY'])/F(r['p']['RAW'])))
        allgroups=sorted({r['group'] for r in expected});allcounts=Counter(r['group'] for r in expected)
        for category in CLASSES:
            chosen=[r for r in expected if r['novelty']==category];sub=next(c for c in actual['classes'] if c['category']==category)
            assert sub['n']==len(chosen) and sub['word_types']==len({tuple(r['word']) for r in chosen})
            assert sub['canonical_base_types']==len({tuple(r['canonical_base']) for r in chosen if r['canonical_base'] is not None})
            groups=[]
            for group in allgroups:
                rs=[r for r in chosen if r['group']==group];total=fsum(g(r) for r in rs)
                c=next(c for c in sub['groups'] if c['group']==group);assert c['n']==len(rs)
                close(c['all_target_contribution'],total/allcounts[group])
                if rs:close(c['gain'],total/len(rs));groups.append((group,total/len(rs)))
                else:assert c['gain'] is None
            assert sub['absent_groups']==[x for x in allgroups if not any(r['group']==x for r in chosen)]
            assert sub['supported_groups']==len(groups)
            expectedcells=[dict(previous_y=a,target_q=b,n=sum((r['previous_end']==y)==a and (r['word'][0]==q)==b for r in chosen)) for a,b in ((False,False),(False,True),(True,False),(True,True))]
            assert sub['cells']==expectedcells
            close(sub['token_contribution'],fsum(g(r) for r in chosen)/len(expected))
            close(sub['equal_group_contribution'],fsum(fsum(g(r) for r in chosen if r['group']==group)/allcounts[group] for group in allgroups)/len(allgroups))
            if not groups:assert sub['gain'] is None;continue
            rng=random.Random(1116);values=[]
            for _ in range(2000):values.append(fsum(groups[rng.randrange(len(groups))][1] for _ in groups)/len(groups))
            values.sort();drawcount+=2000
            def quantile(p):
                v=p*1999;i=int(v);return values[i]+(values[i+1]-values[i])*(v-i)
            oracle=dict(equal_group=fsum(v for _,v in groups)/len(groups),pooled=fsum(g(r) for r in chosen)/len(chosen),low=quantile(.025),high=quantile(.975))
            for k,v in oracle.items():close(sub['gain'][k],v)
        allmean=fsum(fsum(g(r) for r in expected if r['group']==group)/allcounts[group] for group in allgroups)/len(allgroups)
        allpooled=fsum(g(r) for r in expected)/len(expected)
        close(actual['all_targets']['equal_group'],allmean);close(actual['all_targets']['pooled'],allpooled)
        close(fsum(c['equal_group_contribution'] for c in actual['classes']),allmean)
        close(fsum(c['token_contribution'] for c in actual['classes']),allpooled)
        old=next(c for c in oldsummary['configurations'] if c['configuration']==config)
        assert actual['all_targets']['n']==old['n']==len(expected)
        for group in allgroups:
            a=next(c for c in actual['all_targets']['groups'] if c['group']==group)
            c=next(c for c in old['groups'] if c['group']==group)
            assert a['n']==c['n'];close(a['gain'],c['losses']['RAW']-c['losses']['RAW_QY'])
        close(allmean,old['group_losses']['RAW']-old['group_losses']['RAW_QY'])
        close(allpooled,old['token_losses']['RAW']-old['token_losses']['RAW_QY'])
        primary=next(c for c in actual['classes'] if c['category']=='NEW_BASE')['gain']
        decision=primary['equal_group']>.01 and primary['low']>0;assert actual['primary']==decision;decisions.append(decision)
        details.append(dict(configuration=config,n=len(expected),new_base=len(new),physical_groups=len(ng)))
    outcome='UNSEEN_BASE_QY_TRANSFER_SUPPORTED' if all(decisions) else 'CRITERION_NOT_MET'
    assert summary['outcome']==load('results/E1116/v1/complete.json')['outcome']==outcome
    result=dict(passed=True,seconds=time.monotonic()-start,configurations=details,classified_source_identities=checked,
        exact_RAW_densities=checked,exact_binary_RAW_QY_factors=checked,bootstrap_draws=drawcount,
        full_score_conservation=True,fitting_vocabularies_rebuilt_from_original_TRAIN=True,
        no_production_classification_or_summary_imports=True,protected_text=False,new_model_fit=False)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
