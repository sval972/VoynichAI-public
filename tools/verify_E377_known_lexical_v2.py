from pathlib import Path
from collections import defaultdict
import sys,time,json,gzip,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E377_preregistration.json');freeze=load('data/metadata/E377_case_freeze.json');verify_bindings(reg['bindings']);verify_bindings(freeze['bindings']);amend=load('data/metadata/E377_source_view_amendment.json');verify_bindings(amend['bindings'])
for tag in ('E377_known_cases_constructor_v2','E377_known_lexical_producer_v1'):check_guard(tag)
start=time.perf_counter();assert load('results/E377/v1/fixtures.json')==dict(tests=24,failures=0,errors=0)
with gzip.open(reg['source_lexicon'],'rt',encoding='utf-8') as f:raw=[json.loads(l) for l in f]
voc=load('results/E377/v1/fitting_vocabularies.json');expected={v:{} for v in reg['views']}
raw=[row for row in raw if row['view'] in reg['views']] # Same declared source-header projection, no word changes.
for row in raw:
    for e in row['candidates']:assert e['word'] not in expected[row['view']];expected[row['view']][e['word']]=e['fit_count']
assert voc=={v:[dict(word=w,fit_count=c) for w,c in sorted(d.items())] for v,d in expected.items()}
cases=load('results/E377/v1/cipher_cases.json');truths=load('results/E377/v1/source_truth.json');runs=load('results/E377/v1/cipher_runs.json');expectedruns=[]
assert len(cases)==len(truths)==128 and len(runs)==896
for ci,(case,truth) in enumerate(zip(cases,truths)):
    vi,index=divmod(ci,32);view=reg['views'][vi];words=sorted(expected[view]);pool=[w for w in words if 4<=len(w)<=6];random.Random(737700+100*vi+index).shuffle(pool);chosen=[pool[0]]
    for stage in range(5):
        seen=set(''.join(chosen));ranked=[(len(set(w).difference(seen)),-len(set(w).intersection(seen)),i,w) for i,w in enumerate(pool) if w not in chosen];chosen.append(sorted(ranked)[0][-1])
    alphabet=sorted(set(''.join(words)));glyphs=list(map(chr,range(0xE000,0xE000+len(alphabet))));random.Random(847700+100*vi+index).shuffle(glyphs);key=dict(zip(alphabet,glyphs));cipherwords=[''.join(key[c] for c in w) for w in chosen];caseid=view+'_'+f'{index:02d}';truekey=sorted([[key[c],c] for c in set(''.join(chosen))])
    assert case==dict(case_id=caseid,view=view,index=index,queries=cipherwords)
    assert truth==dict(case_id=caseid,selected_plain_words=chosen,full_encoding_key=[[c,key[c]] for c in alphabet],true_observed_partial_key=truekey,source_selection_seed=737700+100*vi+index,encoding_seed=847700+100*vi+index,used_source_characters=len(set(''.join(chosen))),full_source_characters=len(alphabet))
    expectedruns.append(dict(run_id=caseid+'_positive',case_id=caseid,view=view,queries=cipherwords,omitted_word=None,omission_slot=None))
    for i,w in enumerate(chosen):expectedruns.append(dict(run_id=caseid+'_omit_'+str(i),case_id=caseid,view=view,queries=cipherwords,omitted_word=w,omission_slot=i))
assert runs==expectedruns
truth_by={t['case_id']:t for t in truths}
def profile(word):return (len(word),tuple(word[i]==word[j] for i in range(len(word)) for j in range(i)))
indices={}
for view,words in expected.items():
    by=defaultdict(list)
    for w in sorted(words):by[profile(w)].append(w)
    indices[view]=by
class AuditCap(Exception):pass
def relational_join(queries,domains):
    tables=[]
    for query,words in zip(queries,domains):
        rows=[]
        for w in words:
            pairs={}
            for c,p in zip(query,w):assert c not in pairs or pairs[c]==p;pairs[c]=p
            assert len(set(pairs.values()))==len(pairs);rows.append(tuple(sorted(pairs.items())))
        tables.append(rows)
    order=sorted(range(len(queries)),key=lambda i:(len(tables[i]),i));states={()};stagecounts=[];attempts=0
    for i in order:
        if not states:stagecounts.append(0);continue
        mapped={c for c,p in next(iter(states))};domain={c for c,p in tables[i][0]} if tables[i] else set();shared=sorted(mapped&domain);bucket=defaultdict(list)
        for row in tables[i]:m=dict(row);bucket[tuple(m[c] for c in shared)].append(m)
        joined=set()
        for state in states:
            left=dict(state)
            for right in bucket.get(tuple(left[c] for c in shared),[]):
                attempts+=1
                if attempts%10000==0:assert time.perf_counter()-start<reg['math_seconds_cap']
                merged=dict(left);merged.update(right)
                if len(set(merged.values()))!=len(merged):continue
                joined.add(tuple(sorted(merged.items())))
                if len(joined)>reg['independent_join_state_cap']:raise AuditCap()
        states=joined;stagecounts.append(len(states))
    return [[list(pair) for pair in key] for key in sorted(states)],stagecounts
R=Path('results/E377/v1/independent_outputs');assert not R.exists();R.mkdir();classifications=[];unresolved=[]
for run in runs:
    query=run['queries'];domains=[[w for w in indices[run['view']][profile(q)] if w!=run['omitted_word']] for q in query];prod=load('results/E377/v1/solver_outputs/'+run['run_id']+'.json');assert prod['run_id']==run['run_id'];res=prod['result']
    assert res['root_candidate_counts']==[len(d) for d in domains] and res['query_words']==query and res['dictionary_types']==len(expected[run['view']])-(run['omitted_word'] is not None) and res['used_cipher_characters']==sorted(set(''.join(query))) and res['unused_characters_not_assigned']
    for keypairs in res['partial_keys']:
        key=dict(keypairs);assert len(key)==len(set(key.values())) and sorted(key)==sorted(set(''.join(query)))
        assert all(''.join(key[c] for c in q) in d for q,d in zip(query,domains))
    audit_complete=True
    try:keys,stages=relational_join(query,domains)
    except AuditCap:keys=None;stages=None;audit_complete=False;unresolved.append(run['run_id'])
    if audit_complete:
        if res['status']=='COMPLETE':assert keys==res['partial_keys']
        else:assert res['status']=='CENSORED' and all(k in keys for k in res['partial_keys']) and not res['no_match_only_if_complete']
    assert res['solution_count_found']==len(res['partial_keys']) and res['solution_count_found']<=reg['solution_cap'] and 1<=res['nodes']<=reg['node_cap'] and res['no_match_only_if_complete']==(res['status']=='COMPLETE' and not res['partial_keys'])
    truekey=truth_by[run['case_id']]['true_observed_partial_key'];contains=truekey in res['partial_keys'];sole=res['status']=='COMPLETE' and len(res['partial_keys'])==1
    if run['omitted_word'] is not None:assert not contains
    classification=dict(run_id=run['run_id'],view=run['view'],omission_slot=run['omission_slot'],status=res['status'],solutions_found=len(res['partial_keys']),true_observed_key_present=contains,complete_unique_true=sole and contains,complete_unique_wrong=sole and not contains,complete_no_match=res['no_match_only_if_complete'],independent_join_complete=audit_complete,root_candidate_counts=res['root_candidate_counts'])
    classifications.append(classification);dump(R/(run['run_id']+'.json'),dict(status='pass' if audit_complete else 'CENSORED_AUDIT',exact_partial_keys=keys,intermediate_state_counts=stages))
    dump(Path('results/E377/v1/auditor_checkpoint.json'),dict(runs_checked=len(classifications),last_run_id=run['run_id'],seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['math_seconds_cap']
summaries=[]
for view in reg['views']:
    for kind in ('positive','omission'):
        es=[r for r in classifications if r['view']==view and ((r['omission_slot'] is None)==(kind=='positive'))]
        summaries.append(dict(view=view,kind=kind,cases=len(es),complete=sum(x['status']=='COMPLETE' for x in es),censored=sum(x['status']=='CENSORED' for x in es),complete_unique_true=sum(x['complete_unique_true'] for x in es),complete_unique_wrong=sum(x['complete_unique_wrong'] for x in es),complete_no_match=sum(x['complete_no_match'] for x in es),complete_ambiguous=sum(x['status']=='COMPLETE' and x['solutions_found']>1 for x in es),true_key_present_found=sum(x['true_observed_key_present'] for x in es)))
pos=[x for x in classifications if x['omission_slot'] is None];neg=[x for x in classifications if x['omission_slot'] is not None]
pred=dict(G1='PASS' if not unresolved else 'UNKNOWN',G2='PASS',G3='FAIL' if any(x['status']=='COMPLETE' and not x['true_observed_key_present'] for x in pos) else 'UNKNOWN' if any(x['status']=='CENSORED' for x in pos) else 'PASS',G4='PASS' if all(s['complete_unique_true']>=24 for s in summaries if s['kind']=='positive') else 'FAIL',G5='FAIL' if any(x['complete_unique_wrong'] for x in neg) else 'UNKNOWN' if any(x['status']=='CENSORED' for x in neg) else 'PASS')
dump(Path('results/E377/v1/all_case_classifications.json'),classifications);dump(Path('results/E377/v1/summary.json'),summaries);dump(Path('results/E377/v1/independent_validation.json'),dict(status='pass' if not unresolved else 'incomplete',runs=len(runs),source_cases_replayed=128,source_fitting_vocabularies_preserved=True,independent_fixed_order_relation_join=True,no_production_solver_or_constructor_import=True,unresolved_audit_runs=unresolved,final_predictions=pred,public_deterministic_case_constructor_not_blind_human=True,not_language_identification_or_native_reading=True,seconds=time.perf_counter()-start));assert sum(p.stat().st_size for p in Path('results/E377').rglob('*') if p.is_file())<reg['artifact_cap_bytes'];print(dict(predictions=pred,summaries=summaries,seconds=time.perf_counter()-start))
