from pathlib import Path
import sys,math,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','recovery_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
check_guard('E663_FIXED_ORACLE_WORD_RECOVERY')
def enumerate_stack(encoded,texts,L,node_cap=1000000):
    if not encoded:return {()},True,0
    stack=[(0,0,0,{})];found=set();nodes=0
    while stack:
        if nodes>=node_cap:return found,False,nodes
        wi,pi,offset,key=stack.pop();nodes+=1
        if wi==len(encoded):found.add(tuple(sorted(key.items())));continue
        word=encoded[wi];text=texts[wi]
        if pi==len(word):
            if offset==len(text):stack.append((wi+1,0,0,key))
            continue
        u=word[pi]
        if u in key:
            v=key[u]
            if text[offset:offset+len(v)]==v:stack.append((wi,pi+1,offset+len(v),key))
        else:
            remaining=len(word)-pi-1;ceiling=min(L,len(text)-offset-remaining)
            for length in range(ceiling,0,-1):
                v=text[offset:offset+length]
                if v in key.values():continue
                child=dict(key);child[u]=v;stack.append((wi,pi+1,offset+length,child))
    return found,True,nodes
out=Path('results/E663/v1/RECOVERY');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and s['records']==21
queries=load('results/E663/v1/INPUT/queries_without_answers.json');teachers={c['control_id']:dict(c['codebook']['bindings']) for c in load('results/E662/v1/CONTROLS/TRUTH_ONLY/teacher_codebooks.json')};counts=collections.Counter();details=[];start=time.monotonic()
for path,q in zip(s['query_paths'],queries,strict=True):
    c=load(path);assert c['query']==q and c['teacher_and_probe_answers_not_loaded'];r=c['result']
    if not q['ready']:assert r is None;counts['NOTREADY']+=1;continue
    alphabet=q['alphabet'];M=len(q['unit_inventory']);L=q['max_expansion'];D=sum(len(alphabet)**j for j in range(1,L+1));encoded=[p['encoded_units'] for p in q['pairs']];texts=[p['plaintext'] for p in q['pairs']];obs=sorted({u for w in encoded for u in w});actual=[]
    for solution in r['solutions']:
        key=dict(solution);assert len(key)==len(solution)==len(set(key.values())) and set(key)==set(obs) and all(1<=len(v)<=L and set(v)<=set(alphabet) for v in key.values())
        assert all(''.join(key[u] for u in w)==text for w,text in zip(encoded,texts));actual.append(tuple(sorted(key.items())))
    assert len(set(actual))==len(actual) and r['solutions_found']==len(actual) and r['domain_codewords']==D and r['original_inventory_size']==M and r['observed_units']==obs and r['unobserved_units']==[u for u in q['unit_inventory'] if u not in obs] and r['global_capacity_excluded']==(D<M)
    per=math.perm(D-len(obs),M-len(obs)) if D>=M else 0;assert r['full_completions_per_observed_restriction']==per and r['first_map']==(r['solutions'][0] if actual else None)
    oracle,complete,nodes=enumerate_stack(encoded,texts,L) if D>=M else (set(),True,0)
    if r['status']=='COMPLETE':
        assert complete and set(actual)==oracle and r['complete_full_key_count']==len(actual)*per
        expected=None if not actual else [[u,dict(actual[0])[u]] for u in obs if all(dict(x)[u]==dict(actual[0])[u] for x in actual)]
        assert r['common_observed_bindings']==expected
    else:
        assert r['status']=='CENSORED' and r['common_observed_bindings'] is None and r['complete_full_key_count'] is None
        if complete:assert set(actual)<=oracle
    teacher=teachers[q['control_id']];teacherfits=all(''.join(teacher[u] for u in w)==text for w,text in zip(encoded,texts))
    if q['kind']=='CORRECT':
        assert teacherfits
        if r['status']=='COMPLETE':assert tuple((u,teacher[u]) for u in obs) in set(actual)
        if r['common_observed_bindings'] is not None:assert all(teacher[u]==v for u,v in r['common_observed_bindings'])
    else:assert not teacherfits
    first=dict(r['first_map']) if r['first_map'] is not None else None
    details.append(dict(query_id=q['query_id'],kind=q['kind'],status=r['status'],solutions=len(actual),teacher_satisfies_supplied_labels=teacherfits,teacher_observed_restriction_in_returned=tuple((u,teacher[u]) for u in obs) in set(actual),first_observed_units_wrong=None if first is None else [u for u in obs if first[u]!=teacher[u]],common_observed_count=None if r['common_observed_bindings'] is None else len(r['common_observed_bindings']),independent_stack_complete=complete,independent_stack_nodes=nodes,original_censor_not_upgraded=True))
    counts[r['status']+'|'+q['kind']]+=1
    if time.monotonic()-start>600:raise TimeoutError('Independent recovery audit cap')
dump(out/'independent_recovery_audit.json',dict(all_complete=True,status='pass_word_witnesses_global_capacity_and_independent_stack_replay',records=21,counts=dict(counts),query_details=details,P1='PASS',P2_teacher_observed_restrictions='PASS',no_producer_or_solver_import=True,teacher_first_read_after_fitting_freeze=True,seconds=time.monotonic()-start));print(dict(counts=dict(counts)))

