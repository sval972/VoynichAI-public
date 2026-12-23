"""Independent source/context/support audit; honor the failed scoring gate."""
import gzip,hashlib,json,time
from collections import defaultdict,Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def main():
    start=time.monotonic();out=ROOT/'results/E1114/v1/audit.json';assert not out.exists()
    for receipt in ('data/metadata/E1114_preregistration.json','data/metadata/E1114_code_freeze.json'):
        for p,h in load(receipt)['bindings'].items():assert sha(p)==h,p
    freeze=ROOT/'data/metadata/E1114_audit_freeze.json';assert not freeze.exists()
    freeze.write_text(json.dumps(dict(before_source_audit=True,bindings={'tools/audit_E1114.py':sha('tools/audit_E1114.py')}),indent=2)+'\n',encoding='utf-8')
    split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');rows=[]
    for i,l in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8')):
        r=json.loads(l);assert r['split']==split[r['folio_group']]['split']=='train'
        assert r['page'] in split[r['folio_group']]['pages']
        if r['view'] in ('ZL|strict-v1','IT|strict-v1'):rows.append((i,r))
    ready=load('results/E1114/v1/readiness.json');details=[];occurrences=0;strata_count=0
    keys=['interior_r','interior_m','last_r','last_m']
    for w in ('ZL','IT'):
        lines=sorted([(i,r) for i,r in rows if r['view']==w+'|strict-v1'],key=lambda x:x[1]['locus_id'])
        assert [r['locus_id'] for _,r in lines]==sorted(members[w+'|strict-v1|native'])
        for rep in ('EVA','STA'):
            config=w+'_'+rep;q,y=('q','y') if rep=='EVA' else ('D1','A2')
            ledger=[];tables=defaultdict(lambda:[0,0,0,0]);groups={}
            for source_index,r in lines:
                words=r['tokens'] if rep=='EVA' else r['units'];assert len(words)>=3 and all(words)
                for j in range(1,len(words)):
                    left=list(words[j-1]);right=list(words[j]);a=left[:-1]
                    hasq=right[0]==q;hasy=left[-1]==y;b=right[int(hasq):]
                    role={1:'SECOND'}.get(j,'LAST' if j+1==len(words) else 'INTERIOR')
                    ledger.append(dict(source_index=source_index,locus=r['locus_id'],index=j,page=r['page'],group=r['folio_group'],
                        left_prefix=a,right_base=b,left=left,right=right,role=role,q=hasq,y=hasy,excluded=len(b)==0))
                    if not b:continue
                    context=r['page'],tuple(a),tuple(b),role
                    tables[context][2*int(hasy)+int(hasq)]+=1;groups[context]=r['folio_group']
            assert gz('results/E1114/v1/'+config+'/occurrences.json.gz')==ledger
            strata=[];counts=Counter()
            for c,table in sorted(tables.items()):
                n=sum(table);ym=table[2]+table[3];qm=table[1]+table[3]
                variable=min(ym,qm)>max(0,ym+qm-n)
                strata.append(dict(context=[c[0],list(c[1]),list(c[2]),c[3]],group=groups[c],counts=dict(zip(keys,table)),n=n,variable=variable))
                if variable:counts[groups[c]]+=n
            assert gz('results/E1114/v1/'+config+'/strata.json.gz')==strata
            s=dict(total_strata=len(strata),total_occurrences=sum(sum(c) for c in tables.values()),
                variable_strata=sum(c['variable'] for c in strata),variable_occurrences=sum(counts.values()),
                variable_groups=len(counts),variable_group_counts=dict(sorted(counts.items())),
                ready=sum(counts.values())>=50 and sum(c['variable'] for c in strata)>=10 and len(counts)>=5,
                configuration=config,source_boundaries=len(ledger),excluded_empty_base=sum(c['excluded'] for c in ledger))
            assert s==next(c for c in ready if c['configuration']==config)
            details.append(s);occurrences+=len(ledger);strata_count+=len(strata)
    assert not all(c['ready'] for c in details)
    summary=load('results/E1114/v1/summary.json')
    assert summary==dict(outcome='UNASSESSABLE_SUPPORT',configurations=[])
    assert load('results/E1114/v1/complete.json')['outcome']=='UNASSESSABLE_SUPPORT'
    result=dict(passed=True,seconds=time.monotonic()-start,occurrence_identities=occurrences,strata=strata_count,
        configurations=details,no_effects_computed_after_failed_gate=True,no_production_imports=True,protected_text=False)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print('E1114 audit PASS',occurrences,'occurrences',strata_count,'strata; no post-gate scores')
if __name__=='__main__':main()
