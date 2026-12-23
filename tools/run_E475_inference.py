from pathlib import Path
import sys,json,gzip,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_crib import solve_cribs
p=load('data/metadata/E475_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E475/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_crib'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 10 tests' in q.stderr
systems=[];case_rows=[]
for doc in p['cohort']:
    body=json.loads(gzip.decompress(Path(doc['path']).read_bytes()).decode('utf8'))
    assert body['name']==doc['name']
    for mode in p['modes']:
        assert time.monotonic()-start<p['maximum_seconds']
        pack=body['views'][mode];key=pack['key']
        words=[''.join(key[u] for u in row) for row in pack['encoded']]
        indices=[i for i,(row,word) in enumerate(zip(pack['encoded'],words))
                 if len(row)<=p['maximum_encoded_length'] and len(word)<=p['maximum_literal_length']][:p['selected_words']]
        assert len(indices)==12
        encoded=[pack['encoded'][i] for i in indices];plaintext=[words[i] for i in indices]
        observed=sorted({u for row in encoded for u in row})
        truth=[[u,key[u]] for u in observed]
        in_model=all(len(v)<=p['maximum_expansion'] for _,v in truth)
        first=encoded[0][0];system_id=len(systems)
        system=dict(system_id=system_id,name=doc['name'],mode=mode,source_word_indices=indices,
                    encoded=encoded,correct_plaintext=plaintext,observed_truth_key=truth,
                    in_model=in_model,blocked_unit=first,blocked_true_expansion=key[first])
        systems.append(system);records=[]
        for control in ['correct','rotated_cribs','missing_true_expansion']:
            texts=plaintext[1:]+plaintext[:1] if control=='rotated_cribs' else plaintext
            forbidden={first:[key[first]]} if control=='missing_true_expansion' else {}
            r=solve_cribs(encoded,texts,max_expansion=p['maximum_expansion'],
                          max_nodes=p['maximum_nodes'],max_solutions=p['maximum_solutions'],
                          forbidden=forbidden)
            r.update(system_id=system_id,control=control,truth_key_returned=truth in r['solutions'])
            if control=='correct' and in_model and r['status']=='COMPLETE':assert r['truth_key_returned']
            if control=='missing_true_expansion':assert not r['truth_key_returned']
            records.append(r)
            case_rows.append({k:v for k,v in r.items() if k!='solutions'})
        dump(o/('system_'+str(system_id).zfill(2)+'.json'),dict(system=system,cases=records))
        dump(o/('checkpoint_'+str(system_id+1).zfill(2)+'.json'),
             dict(completed_systems=system_id+1,body_seconds=time.monotonic()-start))
dump(o/'selected_systems.json',systems)
dump(o/'summary.json',dict(status='pass_execution',systems=12,cases=36,case_rows=case_rows,
 complete=sum(v['status']=='COMPLETE' for v in case_rows),
 censored=sum(v['status']=='CENSORED' for v in case_rows),
 true_key_returned_correct=sum(v['control']=='correct' and v['truth_key_returned'] for v in case_rows),
 complete_unique_correct=sum(v['control']=='correct' and v['model_unique_key'] and v['truth_key_returned'] for v in case_rows),
 wrong_crib_complete_unique=sum(v['control']=='rotated_cribs' and v['model_unique_key'] for v in case_rows),
 missing_true_complete_unique=sum(v['control']=='missing_true_expansion' and v['model_unique_key'] for v in case_rows),
 body_seconds=time.monotonic()-start,native_values=False,meaning_or_language_not_inferred=True))
print({k:v for k,v in load(o/'summary.json').items() if k!='case_rows'})
