from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_dictionary_relaxation import DictionaryRelaxation
p=load('data/metadata/E503_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E503/v1');o.mkdir(parents=True,exist_ok=True);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_partial_dictionary_relaxation','tests.test_source_route_adapter'],capture_output=True,text=True)
if not (o/'fixtures.stderr.txt').exists():(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 22 tests' in q.stderr
inputs=load('results/E501/v1/inputs.json');cells=load('results/E501/v1/source_table_cells.json');labels=sorted({u for inp in inputs for row in inp['oriented_code_routes'] for u in row});ids={u:i for i,u in enumerate(labels)}
if (o/'global_code_labels.json').exists():assert load(o/'global_code_labels.json')==labels
else:dump(o/'global_code_labels.json',labels)
for view in p['views']:
 for direction in p['directions']:
  dest=o/(view+'_'+direction+'.json')
  if dest.exists():continue
  if time.monotonic()-start>=p['maximum_phase_seconds']:print(dict(status='CHECKPOINTED_TIME_TARGET'),flush=True);exit()
  relevant=[(i,inp) for i,inp in enumerate(inputs) if inp['vocabulary_view']==view and inp['direction']==direction];constraints=[]
  for _,inp in relevant:
   for row in inp['oriented_code_routes']:
    if row not in constraints:constraints.append(row)
  core=load('results/E502/v1/'+view+'_'+direction+'.json');assert core['result']['status']=='COMPLETE';gate=DictionaryRelaxation(core['vocabulary'],p['max_expansion'],p['cache_entries']);entries=[]
  for ki,solution in enumerate(core['result']['solutions']):
   fixed={ids[p['core_code_labels'][u]]:value for u,value in solution['key']};checks=[]
   for row in constraints:checks.append(gate.check([ids[u] for u in row],fixed))
   entries.append(dict(core_key_index=ki,fixed_global_key=sorted(fixed.items()),checks=checks))
  runs=[]
  for i,inp in relevant:
   indices=[constraints.index(row) for row in inp['oriented_code_routes']];survivors=[e['core_key_index'] for e in entries if all(e['checks'][ci]['classification']=='POSSIBLE_RELAXED' for ci in indices)]
   runs.append(dict(input_index=i,constraint_indices=indices,relaxed_surviving_core_keys=survivors,complete_exclusion=not survivors))
  dump(dest,dict(view=view,direction=direction,core_key_count=len(entries),constraints=constraints,entries=entries,runs=runs));print(dict(view=view,direction=direction,keys=len(entries),constraints=len(constraints),excluded_inputs=sum(r['complete_exclusion'] for r in runs)),flush=True)
files=[o/(v+'_'+d+'.json') for v in p['views'] for d in p['directions']]
if all(f.exists() for f in files):
 cases=[load(f) for f in files];runs=[r for c in cases for r in c['runs']];assert len(runs)==128 and sum(c['core_key_count'] for c in cases)==4612;byinput={r['input_index']:r for r in runs}
 table=[dict(**cell,complete_exclusion=byinput[cell['input_index']]['complete_exclusion'],relaxed_surviving_core_keys=byinput[cell['input_index']]['relaxed_surviving_core_keys']) for cell in cells];dump(o/'source_table_gate_cells.json',table)
 dump(o/'summary.json',dict(status='pass_execution',core_keys=4612,unique_inputs=128,source_table_cells=256,unique_inputs_excluded=sum(r['complete_exclusion'] for r in runs),unique_inputs_relaxed_positive=sum(not r['complete_exclusion'] for r in runs),gate_word_rows=sum(len(c['entries'])*len(c['constraints']) for c in cases),view_direction_rows=[dict(view=c['view'],direction=c['direction'],keys=c['core_key_count'],excluded_inputs=sum(r['complete_exclusion'] for r in c['runs']),relaxed_surviving_counts=[len(r['relaxed_surviving_core_keys']) for r in c['runs']]) for c in cases],body_seconds=time.monotonic()-start,no_consistent_key_or_translation_claim=True))
