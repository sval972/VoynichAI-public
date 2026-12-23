"""Independent original geometry, direct shared-word and full order-density audit."""
import gzip,hashlib,json,time,random,itertools
from collections import defaultdict,Counter
from fractions import Fraction as F
from math import fsum,log2
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODELS=('INVENTORY','LENGTH','WORD_STATE')
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def close(a,b):assert abs(a-b)<1e-12,(a,b)
def main():
    start=time.monotonic();out=ROOT/'results/E1115/v1/audit.json';assert not out.exists()
    for receipt in ('data/metadata/E1115_preregistration.json','data/metadata/E1115_code_freeze.json'):
        for p,h in load(receipt)['bindings'].items():assert sha(p)==h,p
    freeze=ROOT/'data/metadata/E1115_audit_freeze.json';assert not freeze.exists()
    prod=[p for p in (ROOT/'results/E1115/v1').rglob('*') if p.is_file()]
    freeze.write_text(json.dumps(dict(before_independent_source_audit=True,
        bindings={'tools/audit_E1115.py':sha('tools/audit_E1115.py')},
        production_bindings={p.relative_to(ROOT).as_posix():sha(p.relative_to(ROOT)) for p in prod}),indent=2)+'\n',encoding='utf-8')
    split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');source=[]
    for i,l in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8')):
        r=json.loads(l);assert r['split']==split[r['folio_group']]['split']=='train'
        assert r['page'] in split[r['folio_group']]['pages']
        if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((i,r))
    originalsummary=load('results/E1115/v1/summary.json');readylist=load('results/E1115/v1/readiness.json')
    details=[];totalblocks=totalorders=totaldensities=totaldraws=0
    for w in ('ZL','IT'):
        rows=sorted([(i,r) for i,r in source if r['view']==w+'|strict-v1'],key=lambda z:z[1]['locus_id'])
        assert [r['locus_id'] for _,r in rows]==sorted(members[w+'|strict-v1|native'])
        byid={r['locus_id']:(i,r) for i,r in rows};pages=defaultdict(dict)
        for _,r in rows:
            p,n=r['locus_id'].rsplit('.',1);assert p==r['page'] and n.isdecimal()
            assert r['locus_type'] in ('P0','P1') and r['locator'] not in {'=','~','&','/','!'}
            assert int(n) not in pages[p];pages[p][int(n)]=r
        edgeledger=[];chains=[]
        for p,numbered in sorted(pages.items()):
            current=[]
            for n,r in sorted(numbered.items()):
                nxt=numbered.get(n+1);reason=None
                if nxt is None:reason='no_eligible_consecutive_next'
                else:
                    assert nxt['folio_group']==r['folio_group'] and nxt['source_sha256']==r['source_sha256']
                    assert nxt['source_line_start']>r['source_line_end']
                    if r['paragraph_end'] or nxt['paragraph_start']:reason='paragraph_boundary'
                edgeledger.append(dict(page=p,locus=r['locus_id'],group=r['folio_group'],next_locus=nxt['locus_id'] if nxt else None,eligible=reason is None,reason=reason))
                current.append(r['locus_id'])
                if reason is not None:chains.append(current);current=[]
            assert not current
        assert edgeledger==gz('results/E1108/v1/'+w+'_EVA/boundary_eligibility.json.gz')
        leftovers=[x for c in chains for x in c[(len(c)//4)*4:]]
        chunks=[(c[0],c[j:j+4]) for c in chains for j in range(0,len(c)-3,4)]
        for rep in ('EVA','STA'):
            config=w+'_'+rep;originalblocks=gz('results/E1115/v1/'+config+'/blocks.json.gz');originalorders=gz('results/E1115/v1/'+config+'/orders.json.gz')
            assert load('results/E1115/v1/'+config+'/geometry.json')==dict(chains=chains,leftover_loci=leftovers)
            rebuilt=[]
            for startid,names in chunks:
                lineitems=[]
                for name in names:
                    i,r=byid[name];words=[list(x) for x in r['tokens' if rep=='EVA' else 'units']]
                    lineitems.append(dict(locus=name,source_index=i,words=words,paragraph_start=r['paragraph_start'],paragraph_end=r['paragraph_end'],source_sha256=r['source_sha256']))
                first=byid[startid][1]
                rebuilt.append(dict(id=startid+'|'+names[0],group=first['folio_group'],page=first['page'],lines=lineitems))
            assert rebuilt==originalblocks
            scores=[];variablecounts=Counter();allcounts=Counter();deterministic=0
            for b,law in zip(rebuilt,originalorders):
                lines=b['lines'];must=[i for i,r in enumerate(lines) if r['paragraph_start'] or r['paragraph_end']]
                unique=[list(dict.fromkeys(tuple(x) for x in r['words'])) for r in lines]
                lens=[len(r['words']) for r in lines]
                candidates=[];weights={m:[] for m in MODELS}
                for order in itertools.permutations([0,1,2,3]):
                    if any(order[i]!=i for i in must):continue
                    shared=0;distance=0
                    for j in range(3):
                        a,c=order[j],order[j+1]
                        shared+=sum(any(x==y for y in unique[c]) for x in unique[a])
                        distance+=abs(lens[a]-lens[c])
                    candidates.append(dict(order=list(order),S=shared,D=distance))
                    weights['INVENTORY'].append(F(1));weights['LENGTH'].append(F(1,2**distance))
                    weights['WORD_STATE'].append(F(2**shared,2**distance))
                for i,r in enumerate(candidates):r['p']={m:str(weights[m][i]/sum(weights[m])) for m in MODELS}
                variable=len({r['S'] for r in candidates})>1
                expectedlaw=dict(id=b['id'],group=b['group'],page=b['page'],orders=candidates,variable_S=variable,fixed_positions=must)
                assert law==expectedlaw
                for m in MODELS:assert sum(F(r['p'][m]) for r in candidates)==1
                obs=next(r for r in candidates if r['order']==[0,1,2,3])
                def bitratio(a,c):return log2(float(F(a)/F(c)))/4
                gains=dict(word_over_length=bitratio(obs['p']['WORD_STATE'],obs['p']['LENGTH']),length_over_inventory=bitratio(obs['p']['LENGTH'],obs['p']['INVENTORY']))
                scores.append(dict(id=b['id'],group=b['group'],gains=gains,observed_S=obs['S'],expected_S={m:str(sum(F(r['p'][m])*r['S'] for r in candidates)) for m in MODELS}))
                allcounts[b['group']]+=1
                if variable:variablecounts[b['group']]+=1
                deterministic+=len(candidates)==1;totalorders+=len(candidates);totaldensities+=3*len(candidates)
            assert len(rebuilt)==len(originalorders)
            ready=dict(blocks=len(rebuilt),physical_groups=len(allcounts),group_blocks=dict(sorted(allcounts.items())),
                variable_blocks=sum(variablecounts.values()),variable_groups=len(variablecounts),variable_group_blocks=dict(sorted(variablecounts.items())),deterministic_blocks=deterministic,
                ready=len(rebuilt)>=10 and len(allcounts)>=5 and sum(variablecounts.values())>=5 and len(variablecounts)>=3,configuration=config)
            assert ready==next(r for r in readylist if r['configuration']==config) and ready['ready']
            original=next(s for s in originalsummary['configurations'] if s['configuration']==config);assert original['readiness']==ready
            for a,c in zip(original['block_scores'],scores):
                for k in a['gains']:close(a['gains'][k],c['gains'][k])
                assert {k:v for k,v in a.items() if k!='gains'}=={k:v for k,v in c.items() if k!='gains'}
            groups=[]
            for g in sorted(allcounts):
                rs=[r for r in scores if r['group']==g]
                groups.append(dict(group=g,n=len(rs),gains={k:fsum(r['gains'][k] for r in rs)/len(rs) for k in scores[0]['gains']},
                    observed_S=sum(r['observed_S'] for r in rs),expected_S={m:str(sum(F(r['expected_S'][m]) for r in rs)) for m in MODELS}))
            for a,c in zip(original['groups'],groups):
                for k in a['gains']:close(a['gains'][k],c['gains'][k])
                assert {k:v for k,v in a.items() if k!='gains'}=={k:v for k,v in c.items() if k!='gains'}
            rng=random.Random(1115);draws={k:[] for k in scores[0]['gains']}
            for _ in range(2000):
                sample=[groups[rng.randrange(len(groups))] for _ in groups]
                for k in draws:draws[k].append(fsum(r['gains'][k] for r in sample)/len(sample))
            for k,values in draws.items():
                values.sort()
                def q(p):
                    v=p*1999;i=int(v);return values[i]+(values[i+1]-values[i])*(v-i)
                expected=dict(equal_group=fsum(r['gains'][k] for r in groups)/len(groups),pooled=fsum(r['gains'][k] for r in scores)/len(scores),low=q(.025),high=q(.975))
                for field,value in expected.items():close(original['gains'][k][field],value)
                totaldraws+=2000
            primary=original['gains']['word_over_length']['equal_group']>.01 and original['gains']['word_over_length']['low']>0
            assert original['primary']==primary and original['observed_S']==sum(r['observed_S'] for r in scores)
            assert original['expected_S']=={m:str(sum(F(r['expected_S'][m]) for r in scores)) for m in MODELS}
            totalblocks+=len(rebuilt);details.append(dict(configuration=config,blocks=len(rebuilt),variable_blocks=ready['variable_blocks']))
    outcome='WORD_AFFINITY_SUPPORTED' if all(s['primary'] for s in originalsummary['configurations']) else 'COMPLETE_CRITERION_NOT_MET'
    assert originalsummary['outcome']==load('results/E1115/v1/complete.json')['outcome']==outcome
    result=dict(passed=True,seconds=time.monotonic()-start,configurations=details,labeled_blocks=totalblocks,
        exact_orders=totalorders,exact_normalized_densities=totaldensities,bootstrap_contrast_draws=totaldraws,
        original_line_admission_rebuilt=True,all_withinline_words_preserved=True,no_production_analysis_imports=True,protected_text=False)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
