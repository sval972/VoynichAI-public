from pathlib import Path
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.partial_inverse_code_families import infer_families
from src.statistics.partial_family_reading_queries import reading_query
p=load('data/metadata/E576_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E576_input_freeze.json')['bindings']);check_guard('E576_ORACLE_QUALIFICATION_AND_INPUT_PREPARATION')
out=Path('results/E576/v1');assert not (out/'summary.json').exists();started=time.monotonic();rows=[]
for spec in load(out/'solver_inputs.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    then=time.monotonic();f=infer_families(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=spec['max_codeword_length'],**p['family_bounds']);dump(out/('case_'+str(spec['case_id'])+'_families.json'),f);words=f['plaintext_wordtypes'];raws=f['observed_wordtypes'];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0)
    def ask(q):
        r=reading_query(f,spec['unit_inventory'],spec['atom_alphabet'],q,max_codeword_length=spec['max_codeword_length'],**p['query_bounds']);counts[r['status']]+=1;return r
    marginal=[dict(raw_type_index=ri,word_index=wi,result=ask([(w,raw)])) for ri,raw in enumerate(raws) for wi,w in enumerate(words)]
    vectors=[dict(word_indices=list(indices),result=ask([(words[i],raw) for i,raw in zip(indices,spec['observed_occurrences'])])) for indices in itertools.product(range(len(words)),repeat=len(spec['observed_occurrences']))]
    dump(out/('case_'+str(spec['case_id'])+'_readings.json'),dict(marginals=marginal,joint_vectors=vectors));row=dict(case_id=spec['case_id'],encoder=spec['encoder'],arm=spec['arm'],status=f['status'],families=f['family_count'],discovered_states=f['discovered_states'],local_equation_nodes=f['local_equation_nodes'],query_status_counts=counts,seconds=time.monotonic()-then);rows.append(row);dump(out/'progress.json',dict(cases=len(rows),rows=rows,seconds=time.monotonic()-started));print(row,flush=True)
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(rows)==4 else 'TIME_CENSORED',rows=rows,seconds=time.monotonic()-started,complete_cases=sum(r['status']=='COMPLETE' for r in rows),censored_cases=sum(r['status']!='COMPLETE' for r in rows),no_actual_key_or_alignment_loaded=True))
