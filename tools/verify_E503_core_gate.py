from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E496_independent_relaxed_match import first_match
p=load('data/metadata/E503_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E503_output_binding_v1.json')['bindings']);o=Path('results/E503/v1');start=time.monotonic();labels=load(o/'global_code_labels.json');inputs=load('results/E501/v1/inputs.json');counts=[]
for view in p['views']:
 for direction in p['directions']:
  dest=o/('audit_'+view+'_'+direction+'.json')
  if dest.exists():counts.append(load(dest));continue
  if time.monotonic()-start>=p['maximum_phase_seconds']:print(dict(status='CHECKPOINTED_TIME_TARGET'),flush=True);exit()
  c=load(o/(view+'_'+direction+'.json'));core=load('results/E502/v1/'+view+'_'+direction+'.json');rows=0;negative=0;positive=0;assert len(c['entries'])==len(core['result']['solutions'])
  for ki,(entry,solution) in enumerate(zip(c['entries'],core['result']['solutions'])):
   fixed={labels.index(p['core_code_labels'][u]):value for u,value in solution['key']};assert entry['core_key_index']==ki and entry['fixed_global_key']==[list(z) for z in sorted(fixed.items())]
   for code_row,result in zip(c['constraints'],entry['checks']):
    row=[labels.index(u) for u in code_row];w=first_match(row,core['vocabulary'],fixed,16);assert (w is not None)==(result['classification']=='POSSIBLE_RELAXED') and w==result['dictionary_word_witness'];rows+=1;positive+=w is not None;negative+=w is None
  for r in c['runs']:
   inp=inputs[r['input_index']];assert inp['vocabulary_view']==view and inp['direction']==direction;assert [c['constraints'][i] for i in r['constraint_indices']]==inp['oriented_code_routes']
   survivors=[e['core_key_index'] for e in c['entries'] if all(e['checks'][ci]['classification']=='POSSIBLE_RELAXED' for ci in r['constraint_indices'])];assert survivors==r['relaxed_surviving_core_keys'] and r['complete_exclusion']==(not survivors)
  a=dict(view=view,direction=direction,keys=c['core_key_count'],word_rows=rows,negative=negative,positive=positive);dump(dest,a);counts.append(a);print(a,flush=True)
if len(counts)==8:
 original=load('results/E501/v1/source_table_cells.json');table=load(o/'source_table_gate_cells.json');assert len(table)==len(original)==256
 byinput={r['input_index']:r for v in p['views'] for d in p['directions'] for r in load(o/(v+'_'+d+'.json'))['runs']}
 for cell,result in zip(original,table):assert result==dict(**cell,complete_exclusion=byinput[cell['input_index']]['complete_exclusion'],relaxed_surviving_core_keys=byinput[cell['input_index']]['relaxed_surviving_core_keys'])
 dump(o/'independent_memo_gate_audit.json',dict(status='pass',core_keys=sum(a['keys'] for a in counts),word_rows=sum(a['word_rows'] for a in counts),negative_rows=sum(a['negative'] for a in counts),positive_rows=sum(a['positive'] for a in counts),unique_inputs=128,source_cells=256,no_production_lexical_indexes=True,body_seconds=time.monotonic()-start))
