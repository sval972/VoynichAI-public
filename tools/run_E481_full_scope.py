from pathlib import Path
import sys,json,gzip,subprocess,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E481_source_word_role import role
from src.statistics.unit_expansion_prediction import predict
p=load('data/metadata/E481_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E481/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E481_source_word_role',
 'tests.test_unit_expansion_prediction'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 14 tests' in q.stderr
body=json.loads(gzip.decompress(Path(p['source']).read_bytes()).decode('utf8'))
pack=body['views']['BASE_MARK'];assert body['name']=='udhr-san.txt'
words=[''.join(pack['key'][u] for u in encoded) for encoded in pack['encoded']];assert len(words)==718
system=load('results/E475/v1/selected_systems.json')[1];original=system['source_word_indices']
case=load('results/E475/v1/system_01.json')['cases'][0];assert case['status']=='COMPLETE'
record=next(v for v in load('results/E480/v1/refinement_records.json') if v['system_id']==1)
extra=[v['source_word_index'] for v in record['arms']['correct']['steps']]
assert extra==[v['source_word_index'] for v in record['arms']['wrong_first_coherent_false']['steps']]
keys={name:[case['solutions'][i] for i in arm['remaining_key_indices']] for name,arm in record['arms'].items()}
observed=[u for u,v in system['observed_truth_key']]
rows=[];fits={name:[True]*len(values) for name,values in keys.items()}
for index,(word,encoded) in enumerate(zip(words,pack['encoded'])):
    outputs={}
    for name,values in keys.items():
        r=predict(encoded,values,'COMPLETE',observed)
        r['truth_in_candidates']=word in r['candidate_readings']
        outputs[name]=r
        if not r['unseen_units']:
            for ki,key in enumerate(values):
                fits[name][ki]=fits[name][ki] and ''.join(dict(key)[u] for u in encoded)==word
    rows.append(dict(source_word_index=index,source_role=role(index,original,extra),
                     encoded=encoded,truth=word,prior_length_scope=len(encoded)<=8 and len(word)<=24,
                     outputs=outputs))
dump(o/'complete_source_word_ledger.json',rows);summaries={}
for name in keys:
    non=[r for r in rows if r['source_role']=='NON_ANCHOR'];covered=[r for r in non if not r['outputs'][name]['unseen_units']]
    summaries[name]=dict(keys=len(keys[name]),non_anchor_queries=len(non),non_anchor_covered=len(covered),
      non_anchor_abstentions=len(non)-len(covered),
      non_anchor_classifications=dict(collections.Counter(r['outputs'][name]['classification'] for r in non)),
      non_anchor_true_not_in_candidates=sum(not r['outputs'][name]['truth_in_candidates'] for r in covered),
      covered_outside_prior_length_scope=sum(not r['prior_length_scope'] for r in covered),
      full_covered_source_key_fits=fits[name])
assert any(fits['correct'])
false_errors=summaries['wrong_first_coherent_false']['non_anchor_true_not_in_candidates']
dump(o/'summary.json',dict(status='pass_execution',source_words=718,original_cribs=len(original),
 additional_anchors=len(extra),arms=summaries,
 P2='SUPPORTED_TRUE_KEY_FEASIBLE',P3='SUPPORTED_FALSE_KEY_NEW_WORD_ERRORS' if false_errors else 'FAIL_NO_NON_ANCHOR_COUNTEREXAMPLE',
 source_TRAIN_already_exposed=True,no_new_inference_or_native_values=True,
 body_seconds=time.monotonic()-start))
print(load(o/'summary.json'))
