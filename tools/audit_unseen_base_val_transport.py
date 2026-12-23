"""One authorized derived-record pass; independent vocabulary, density and score audit."""
import gzip,hashlib,json,time,random,sys
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import fsum,log2
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.unseen_val_transport import require_scope
from tools.audit_E1112 import prior_snapshot
from tools.audit_E1116 import novelty
from tools.E1112_word_oracle import OraclePrior
PREP='data/metadata/unseen_base_transport_preparation.json'
CODE='data/metadata/unseen_base_transport_code_freeze.json'
FIT='data/metadata/unseen_base_transport_TRAIN_freeze.json'
APPROVAL='data/metadata/unseen_base_transport_human_approval.json'
CLASSES=('KNOWN_SURFACE','NEW_UNSUPPORTED','NEW_SURFACE_KNOWN_BASE','NEW_BASE')
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def close(a,b):assert abs(a-b)<1e-12,(a,b)
def main():
    start=time.monotonic();prep=load(PREP);approval=load(APPROVAL) if (ROOT/APPROVAL).exists() else None
    if approval is None:raise PermissionError('Missing new unseen-base derived-VAL authorization; no protected I/O')
    require_scope(prep,sha(CODE),sha(FIT),approval)
    for bindings in (prep['bindings'],load(CODE)['bindings'],load(FIT)['bindings']):
        for p,h in bindings.items():assert sha(p)==h,p
    out=ROOT/'results/E1117/v1/audit.json';assert not out.exists()
    auditstart=ROOT/'results/E1117/v1/audit_started.json';assert not auditstart.exists()
    auditstart.write_text(json.dumps(dict(code_sha256=sha('tools/audit_unseen_base_val_transport.py'),before_protected_derived_read=True,
        production_bindings={p.relative_to(ROOT).as_posix():sha(p.relative_to(ROOT)) for p in (ROOT/'results/E1117/v1').rglob('*') if p.is_file()}),indent=2)+'\n',encoding='utf-8')
    split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');source=[]
    for i,line in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8')):
        r=json.loads(line);assert r['split']==split[r['folio_group']]['split']=='train'
        assert r['page'] in split[r['folio_group']]['pages']
        if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((i,r))
    ready=load('results/E1117/v1/readiness.json');summary=load('results/E1117/v1/summary.json');prepared=[];identities=0
    for config in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA'):
        w,rep=config.split('_');q,y=('q','y') if rep=='EVA' else ('D1','A2')
        train=sorted([(i,r) for i,r in source if r['view']==w+'|strict-v1'],key=lambda z:z[1]['locus_id'])
        assert [r['locus_id'] for _,r in train]==sorted(members[w+'|strict-v1|native'])
        records=[];counts=defaultdict(Counter);W=set();B=set()
        for _,r in train:
            words=[tuple(a) for a in r['tokens' if rep=='EVA' else 'units']]
            for j in range(1,len(words)):
                role='SECOND' if j==1 else ('LAST' if j+1==len(words) else 'INTERIOR')
                word=words[j];records.append((word,role));W.add(word)
                counts[role,words[j-1][-1]==y][word[0]==q]+=1
                _,b=novelty(word,q,set(),set())
                if b is not None:B.add(b)
        model=gz(f'results/unseen_base_transport_preparation/{config}_full_TRAIN.json.gz')
        assert model['fit_groups']==sorted({r['folio_group'] for _,r in train}) and model['n_fit']==len(records)
        assert model['raw']==prior_snapshot(records,tuple(model['raw']['lm']['alphabet']),None)
        assert model['canonical_base_vocabulary']==[list(b) for b in sorted(B)]
        assert model['rawqy']==[dict(role=role,b=b,counts={str(int(flag)):n for flag,n in c.items()}) for (role,b),c in sorted(counts.items())]
        prior=OraclePrior(model['raw'],q);rows=[];seen=set();path=f'results/E1111/v1/{config}/occurrences.jsonl.gz'
        with gzip.open(ROOT/path,'rt',encoding='utf-8') as f:
            for index,line in enumerate(f):
                e=json.loads(line);assert e['analysis_role']=='validation' and split[e['group']]['split']=='validation'
                assert e['group'] in prep['groups'] and e['page'] in prep['pages'] and e['page'] in split[e['group']]['pages']
                assert e['role'] in ('SECOND','INTERIOR','LAST') and type(e['q']) is bool and type(e['y']) is bool
                key=e['locus'],e['index'];assert key not in seen;seen.add(key)
                assert e['excluded']==(len(e['base'])==0)
                word=([q]+e['base']) if e['q'] else list(e['base']);assert word
                category,b=novelty(word,q,W,B);raw=prior.probability(word,e['role'])
                mass=prior.mass(e['role'],True);table=counts.get((e['role'],e['y']),{})
                adjusted=(table.get(True,0)+20*mass)/(sum(table.values())+20)
                factor=adjusted/mass if word[0]==q else (1-adjusted)/(1-mass)
                rows.append(dict(**e,word=word,canonical_base=list(b) if b is not None else None,novelty=category,
                    previous_end=y if e['y'] else None,previous_end_binary_only=True,
                    p=dict(RAW=str(raw),RAW_QY=str(raw*factor)),binary_factor=str(factor),original_derived_path=path,original_derived_index=index))
        assert rows==gz(f'results/E1117/v1/{config}/predictions.json.gz');identities+=len(rows)
        selected=[r for r in rows if r['novelty']=='NEW_BASE'];ng=Counter(r['group'] for r in selected)
        readyexpected=dict(n=len(rows),new_base_occurrences=len(selected),new_base_groups=len(ng),group_new_base_counts=dict(sorted(ng.items())),ready=len(selected)>=100 and len(ng)>=10,configuration=config)
        assert readyexpected==next(r for r in ready if r['configuration']==config)
        prepared.append((config,rows,readyexpected,q,y))
    draws=0;decisions=[]
    if not all(r['ready'] for _,_,r,_,_ in prepared):
        assert summary==dict(outcome='UNASSESSABLE_SUPPORT',configurations=[])
    else:
        for config,rows,rd,q,y in prepared:
            actual=next(c for c in summary['configurations'] if c['configuration']==config);assert actual['readiness']==rd
            groups=sorted({r['group'] for r in rows});allcounts=Counter(r['group'] for r in rows)
            def gain(r):return log2(float(F(r['binary_factor'])))
            for category in CLASSES:
                chosen=[r for r in rows if r['novelty']==category];sub=next(c for c in actual['classes'] if c['category']==category)
                assert sub['n']==len(chosen) and sub['word_types']==len({tuple(r['word']) for r in chosen})
                assert sub['canonical_base_types']==len({tuple(r['canonical_base']) for r in chosen if r['canonical_base'] is not None})
                present=[];absent=[]
                for group in groups:
                    rs=[r for r in chosen if r['group']==group];s=next(s for s in sub['groups'] if s['group']==group)
                    assert s['n']==len(rs);close(s['all_target_contribution'],fsum(gain(r) for r in rs)/allcounts[group])
                    if rs:
                        g=fsum(gain(r) for r in rs)/len(rs);close(s['gain'],g);present.append((group,g))
                    else:assert s['gain'] is None;absent.append(group)
                assert sub['absent_groups']==absent and sub['supported_groups']==len(present)
                assert sub['cells']==[dict(previous_y=a,target_q=b,n=sum(r['y']==a and r['q']==b for r in chosen)) for a,b in ((False,False),(False,True),(True,False),(True,True))]
                close(sub['token_contribution'],fsum(gain(r) for r in chosen)/len(rows))
                close(sub['equal_group_contribution'],fsum(fsum(gain(r) for r in chosen if r['group']==g)/allcounts[g] for g in groups)/len(groups))
                if not present:assert sub['gain'] is None;continue
                rng=random.Random(1116);values=[]
                for _ in range(2000):values.append(fsum(present[rng.randrange(len(present))][1] for _ in present)/len(present))
                values.sort();draws+=2000
                def quantile(p):
                    v=p*1999;i=int(v);return values[i]+(v-i)*(values[i+1]-values[i])
                expected=dict(equal_group=fsum(v for _,v in present)/len(present),pooled=fsum(gain(r) for r in chosen)/len(chosen),low=quantile(.025),high=quantile(.975))
                for k,v in expected.items():close(sub['gain'][k],v)
            full=actual['all_targets'];assert full['n']==len(rows)
            for group in groups:
                rs=[r for r in rows if r['group']==group];s=next(s for s in full['groups'] if s['group']==group)
                assert s['n']==len(rs);close(s['gain'],fsum(gain(r) for r in rs)/len(rs))
            eq=fsum(fsum(gain(r) for r in rows if r['group']==g)/allcounts[g] for g in groups)/len(groups)
            pooled=fsum(gain(r) for r in rows)/len(rows);close(full['equal_group'],eq);close(full['pooled'],pooled)
            close(fsum(c['equal_group_contribution'] for c in actual['classes']),eq)
            close(fsum(c['token_contribution'] for c in actual['classes']),pooled)
            primary=next(c for c in actual['classes'] if c['category']=='NEW_BASE')['gain']
            decision=primary['equal_group']>.01 and primary['low']>0;assert actual['primary']==decision;decisions.append(decision)
        outcome='UNSEEN_BASE_VAL_TRANSPORT_SUPPORTED' if all(decisions) else 'CRITERION_NOT_MET'
        assert summary['outcome']==outcome
    assert summary['outcome']==load('results/E1117/v1/complete.json')['outcome']
    result=dict(passed=True,seconds=time.monotonic()-start,derived_occurrences=identities,exact_RAW_densities=identities,
        exact_q_factors=identities,bootstrap_draws=draws,new_original_source_body_passes=0,
        derived_passes_per_configuration=1,independent_analysis_shared_scope_guard=True,protected_roles_unchanged=True)
    assert time.monotonic()-start<prep['phase_seconds']
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
