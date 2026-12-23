from pathlib import Path
from collections import defaultdict
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E378_audit_relations import profile,join
reg=load('data/metadata/E379_preregistration.json');verify_bindings(reg['bindings']);check_guard('E379_minimal_conflict_producer_v1');start=time.perf_counter()
assert load('results/E379/v1/fixtures.json')==dict(tests=25,errors=0,failures=0)
voc=load('results/E377/v1/fitting_vocabularies.json');summ=load('results/E379/v1/summary.json');audits=[];unresolved=[];certificates={}
def check():assert time.perf_counter()-start<reg['math_seconds_cap']
for view,types in zip(reg['views'],reg['source_types']):
    words=[e['word'] for e in voc[view]];assert len(words)==len(set(words))==types
    index=defaultdict(list)
    for w in words:index[profile(w)].append(w)
    rows={}
    for mask in reg['all_nonempty_masks']:
        qs=[q for i,q in enumerate(reg['queries']) if mask>>i&1];rid=view+'_mask_'+str(mask)
        record=load('results/E379/v1/'+rid+'.json');res=record['result'];assert record['view']==view and record['mask']==mask and record['run_id']==rid
        domains=[index[profile(q)] for q in qs];oracle=join(qs,domains,reg['independent_join_state_cap'],check)
        assert res['query_words']==qs and res['root_candidate_counts']==[len(d) for d in domains] and res['dictionary_types']==types
        assert res['used_cipher_characters']==sorted(set(''.join(qs))) and res['unused_characters_not_assigned']
        assert len(res['partial_keys'])==res['solution_count_found']<=reg['solution_cap'] and 1<=res['nodes']<=reg['node_cap']
        assert res['no_match_only_if_complete']==(res['status']=='COMPLETE' and not res['partial_keys'])
        decoded=[]
        for key in res['partial_keys']:
            k=dict(key);assert len(key)==len(k)==len(set(k.values())) and sorted(k)==sorted(set(''.join(qs)))
            ds=[''.join(k[c] for c in q) for q in qs];assert all(w in d for w,d in zip(ds,domains));decoded.append(ds)
        assert decoded==record['literal_outputs']
        if oracle['status']=='COMPLETE':
            if res['status']=='COMPLETE':assert res['partial_keys']==oracle['keys']
            else:assert res['status']=='CENSORED' and all(k in oracle['keys'] for k in res['partial_keys'])
        else:unresolved.append(rid)
        rows[mask]=dict(mask=mask,status=res['status'],count=res['solution_count_found'])
        audits.append(dict(run_id=rid,oracle=oracle))
        dump(Path('results/E379/v1/auditor_checkpoint.json'),dict(completed=len(audits),last=rid,seconds=time.perf_counter()-start));check()
    assert summ[view]['records']==list(rows.values())
    minimal=[];maximal=[];uncertain=[]
    for mask,r in rows.items():
        sub=[];s=(mask-1)&mask
        while s:sub.append(s);s=(s-1)&mask
        supers=[s for s in range(1,64) if s!=mask and (s|mask)==s]
        if r['status']=='COMPLETE' and not r['count']:
            if all(rows[s]['status']=='COMPLETE' and rows[s]['count']>0 for s in sub):minimal.append(mask)
            elif not any(rows[s]['status']=='COMPLETE' and rows[s]['count']==0 for s in sub):uncertain.append(dict(mask=mask,kind='minimal_conflict'))
        if r['status']=='COMPLETE' and r['count']>0:
            if all(rows[s]['status']=='COMPLETE' and rows[s]['count']==0 for s in supers):maximal.append(mask)
            elif not any(rows[s]['status']=='COMPLETE' and rows[s]['count']>0 for s in supers):uncertain.append(dict(mask=mask,kind='maximal_fit'))
    c=dict(minimal_conflicts=minimal,maximal_fits=maximal,uncertain_certificates=uncertain);assert summ[view]['certificates']==c;certificates[view]=c
d3=all(5 in certificates[v]['minimal_conflicts'] for v in reg['views'])
d4=any(load('results/E379/v1/'+v+'_mask_10.json')['result']['status']=='COMPLETE' and load('results/E379/v1/'+v+'_mask_10.json')['result']['solution_count_found']>0 for v in reg['views'])
pred=dict(D1='PASS',D2='PASS' if not unresolved else 'UNKNOWN',D3='PASS' if d3 else 'FAIL',D4='PASS' if d4 else 'UNKNOWN' if any(load('results/E379/v1/'+v+'_mask_10.json')['result']['status']=='CENSORED' for v in reg['views']) else 'FAIL')
dump(Path('results/E379/v1/independent_joins.json'),audits)
dump(Path('results/E379/v1/independent_validation.json'),dict(status='pass' if not unresolved else 'incomplete',cases=252,unresolved_audits=unresolved,certificates=certificates,final_predictions=pred,not_relaxation_or_language_evidence=True,no_solver_or_certificate_function_import=True,seconds=time.perf_counter()-start))
assert sum(p.stat().st_size for p in Path('results/E379').rglob('*') if p.is_file())<reg['artifact_cap_bytes']
print(load('results/E379/v1/independent_validation.json'))
