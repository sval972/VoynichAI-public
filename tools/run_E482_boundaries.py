from pathlib import Path
import sys,subprocess,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_boundary_diagnostic import compare
p=load('data/metadata/E482_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E482/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_boundary_diagnostic'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 6 tests' in q.stderr
source=load('results/E481/v1/complete_source_word_ledger.json');system=load('results/E475/v1/selected_systems.json')[1]
truth=dict(system['observed_truth_key']);case=load('results/E475/v1/system_01.json')['cases'][0]
record=next(v for v in load('results/E480/v1/refinement_records.json') if v['system_id']==1)
models=[]
for arm,r in record['arms'].items():
    for ordinal,index in enumerate(r['remaining_key_indices']):
        key=dict(case['solutions'][index])
        differences=[dict(unit=u,true_expansion=truth[u],candidate_expansion=key[u]) for u in sorted(truth) if truth[u]!=key[u]]
        rows=[]
        for v in source:
            diagnostic=compare(v['encoded'],truth,key)
            if not diagnostic['unseen_units']:assert diagnostic['true_reading']==v['truth']
            rows.append(dict(source_word_index=v['source_word_index'],source_role=v['source_role'],
                             diagnostic=diagnostic))
        non=[v for v in rows if v['source_role']=='NON_ANCHOR']
        counts=dict(collections.Counter(v['diagnostic']['classification'] for v in non))
        if arm=='wrong_first_coherent_false':
            assert counts.get('CHANGED_WORD_READING',0)==0
            assert counts.get('DIFFERENCES_NOT_EXERCISED',0)+counts.get('BOUNDARY_SHIFT_MASKED_IN_WORD',0)==78
        models.append(dict(arm=arm,retained_ordinal=ordinal,original_key_index=index,
                           differing_expansions=differences,rows=rows,non_anchor_counts=counts))
dump(o/'complete_boundary_diagnostic.json',models)
dump(o/'summary.json',dict(status='pass_execution',source_words=718,models=3,
 summaries=[{k:v for k,v in model.items() if k!='rows'} for model in models],
 P2='SUPPORTED_ALL78_SUCCESSES_ACCOUNTED_FOR',physical_glyph_or_sound_truth=False,
 body_seconds=time.monotonic()-start))
print(load(o/'summary.json'))
