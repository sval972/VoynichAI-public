from pathlib import Path
import sys,json,gzip,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E475_preregistration.json');f=load('data/metadata/E475_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E475_KEY_INFERENCE')
o=Path('results/E475/v1');assert not (o/'independent_inference_audit.json').exists()
start=time.monotonic();systems=load(o/'selected_systems.json');rows=[];keys_checked=0;audited_nodes=0

def independent_search(units,cribs,blocked):
    stack=[(0,0,0,{})];answers=[];nodes=0;limited=False
    while stack:
        if nodes>=p['maximum_nodes']:limited=True;break
        word,position,offset,key=stack.pop();nodes+=1
        if word==len(units):
            answers.append([[k,v] for k,v in sorted(key.items())])
            if len(answers)>=p['maximum_solutions']:limited=True;break
            continue
        sequence,text=units[word],cribs[word]
        if position==len(sequence):
            if offset==len(text):stack.append((word+1,0,0,key))
            continue
        u=sequence[position]
        if u in key:
            length=len(key[u])
            if text[offset:offset+length]==key[u]:stack.append((word,position+1,offset+length,key))
            continue
        candidates=[]
        for end in range(offset+1,min(offset+p['maximum_expansion'],len(text)-(len(sequence)-position-1))+1):
            value=text[offset:end]
            if value in key.values() or value in blocked.get(u,[]):continue
            new=dict(key);new[u]=value;candidates.append((word,position+1,end,new))
        stack.extend(reversed(candidates))
    return dict(status='CENSORED' if limited else 'COMPLETE',nodes=nodes,
                solutions=answers,solutions_found=len(answers),
                model_unique_key=not limited and len(answers)==1,
                historical_truth_not_certified=True)

for sid,system in enumerate(systems):
    assert time.monotonic()-start<300
    doc=p['cohort'][sid//3];mode=p['modes'][sid%3]
    body=json.loads(gzip.decompress(Path(doc['path']).read_bytes()).decode('utf8'))
    pack=body['views'][mode]
    decoded=[''.join(pack['key'][u] for u in v) for v in pack['encoded']]
    eligible=[]
    for i,word in enumerate(decoded):
        if len(pack['encoded'][i])<=8 and len(word)<=24:eligible.append(i)
        if len(eligible)==12:break
    units=[pack['encoded'][i] for i in eligible];truth=[[u,pack['key'][u]] for u in sorted({v for row in units for v in row})]
    correct=[decoded[i] for i in eligible];first=units[0][0]
    expected=dict(system_id=sid,name=doc['name'],mode=mode,source_word_indices=eligible,
                  encoded=units,correct_plaintext=correct,observed_truth_key=truth,
                  in_model=all(len(v)<=16 for _,v in truth),blocked_unit=first,
                  blocked_true_expansion=pack['key'][first])
    assert expected==system
    record=load(o/('system_'+str(sid).zfill(2)+'.json'));assert record['system']==system
    for control,r in zip(['correct','rotated_cribs','missing_true_expansion'],record['cases']):
        cribs=correct[1:]+correct[:1] if control=='rotated_cribs' else correct
        blocked={first:[pack['key'][first]]} if control=='missing_true_expansion' else {}
        independently=independent_search(units,cribs,blocked)
        assert all(r[k]==v for k,v in independently.items())
        assert r['control']==control and r['system_id']==sid
        assert r['truth_key_returned']==(truth in independently['solutions'])
        for solution in r['solutions']:
            key=dict(solution);assert len(key)==len(solution)==len(truth)
            assert len(set(key.values()))==len(key)
            assert all(1<=len(v)<=16 and v not in blocked.get(u,[]) for u,v in key.items())
            assert [''.join(key[u] for u in row) for row in units]==cribs
            keys_checked+=1
        rows.append({k:v for k,v in r.items() if k!='solutions'})
        audited_nodes+=independently['nodes']
s=load(o/'summary.json');assert s['case_rows']==rows and s['systems']==12 and s['cases']==36
assert s['complete']==sum(v['status']=='COMPLETE' for v in rows)
assert s['censored']==sum(v['status']=='CENSORED' for v in rows)
assert s['true_key_returned_correct']==sum(v['control']=='correct' and v['truth_key_returned'] for v in rows)
assert s['complete_unique_correct']==sum(v['control']=='correct' and v['model_unique_key'] and v['truth_key_returned'] for v in rows)
assert s['wrong_crib_complete_unique']==sum(v['control']=='rotated_cribs' and v['model_unique_key'] for v in rows)
assert s['missing_true_complete_unique']==sum(v['control']=='missing_true_expansion' and v['model_unique_key'] for v in rows)
assert 'Ran 10 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_inference_audit.json',dict(status='pass',systems=12,cases=36,
 independently_replayed_search_nodes=audited_nodes,returned_keys_directly_validated=keys_checked,
 independent_iterative_stack_matches_recursive_search=True,
 all_source_selection_truth_and_caps_reconstructed=True,native_values=False,
 cribs_supplied_not_discovered=True,body_seconds=time.monotonic()-start))
print(load(o/'independent_inference_audit.json'))
