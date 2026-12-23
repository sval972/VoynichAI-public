from pathlib import Path
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.partial_inverse_code_families import infer_families
from src.statistics.partial_family_reading_queries import reading_query
p=load('data/metadata/E579_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E579_input_freeze.json')['bindings']);check_guard('E579_EVIDENCE_INPUT_PREPARATION');out=Path('results/E579/v1');assert not (out/'summary.json').exists();rows=[];started=time.monotonic()
for spec in load(out/'solver_inputs.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    i=spec['case_id'];then=time.monotonic();f=infer_families(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=7,**p['family_bounds']);dump(out/('case_'+str(i)+'_families.json'),f);words=f['plaintext_wordtypes'];raws=f['observed_wordtypes'];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0)
    def ask(constraints):
        r=reading_query(f,spec['unit_inventory'],spec['atom_alphabet'],constraints,max_codeword_length=7,**p['query_bounds']);counts[r['status']]+=1;return r
    marginal=[dict(raw_type_index=ri,word_index=wi,result=ask([(w,raw)])) for ri,raw in enumerate(raws) for wi,w in enumerate(words)]
    joint=[dict(word_indices=list(indices),result=ask([(words[wi],raw) for wi,raw in zip(indices,spec['observed_occurrences'])])) for indices in itertools.product(range(len(words)),repeat=len(spec['observed_occurrences']))];old_queries=[]
    if spec['arm']=='FOUR_OBSERVED':
        old_id=1 if spec['encoder']=='UNIQUE_SUFFIX' else 3;old_spec=load('results/E578/v1/solver_inputs.json')[old_id];assert sorted(map(tuple,old_spec['plaintext_words']))==list(map(tuple,words))
        for old in load('results/E578/v1/case_'+str(old_id)+'_readings.json')['joint_vectors']:
            old_queries.append(dict(word_indices=old['word_indices'],old_status=old['result']['status'],result=ask([(words[wi],raw) for wi,raw in zip(old['word_indices'],old_spec['observed_occurrences'])])))
    dump(out/('case_'+str(i)+'_readings.json'),dict(marginals=marginal,joint_vectors=joint,old_sequence_rechecks=old_queries));row=dict(case_id=i,encoder=spec['encoder'],arm=spec['arm'],status=f['status'],families=f['family_count'],discovered_states=f['discovered_states'],query_status_counts=counts,seconds=time.monotonic()-then);rows.append(row);dump(out/'progress.json',dict(cases=len(rows),rows=rows,seconds=time.monotonic()-started));print(row,flush=True)
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(rows)==6 else 'TIME_CENSORED',rows=rows,seconds=time.monotonic()-started,no_generator_loaded=True))
