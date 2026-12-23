"""Prepare new audit candidate from sealed independent reference; no execution."""
from pathlib import Path
import ast
old=Path('tools/verify_E308_historical_partition_state.py').read_text(encoding='utf-8');tree=ast.parse(old);function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='check_moments');helper='\n'.join(old.splitlines()[function.lineno-1:function.end_lineno])+'\n'
start=old.index("inp=load('data/metadata/E301_study_input.json')");end=old.index("s=load(R/'summary.json')",start);body=old[start:end].replace('R/','B/')
header='''from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
from math import log,isfinite
import sys,time,ast
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha,prior_checks
from tools.E295_control_spec import SOURCES,ALPHA
from tools.E295_forward_reference import evidence
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E309/v1');B=Path('results/E308/v1');reg=load('data/metadata/E309_preregistration.json');audit=load('data/metadata/E309_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h,p
assert check_guard('E309_fixed_rule_open_resource_v1')['worker_returncode']==0;assert load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E309_preregistration.json')
'''
tiny='''tiny=readgz(R/'tiny_reference_qualification.jsonl.gz');assert len(tiny)==4;terms=0
for r,(si,obs) in zip(tiny,((s,o) for s in range(2) for o in ('x','a'))):
 assert (r['source_index'],r['observation'])==(si,obs);ref=evidence(obs,SOURCES[si],ALPHA,dict(units=('x','a'),bound=8,rules=(),weights=(),background=F(1,1000)));terms+=ref['word_checks'];a=r['reference'];assert abs(a['evidence']-float(ref['evidence']))<=1e-10;check_moments(a,ref,1e-10)
assert terms==2044
'''
tail='''records=readgz(R/'case_records.jsonl.gz');assert len(records)==4 and records==readgz(R/'case_progress.jsonl.gz');checks=0;reference_sha=sha('results/E308/v1/historical_reference_records.jsonl.gz')
assert readgz(R/'inherited_complete_reference_binding.jsonl.gz')==[dict(observation=o,reference_sha256=reference_sha) for o in ('',raw)]
for r,(i,obs,m) in zip(records,((i,o,m) for i,(o,m) in enumerate((('',False),(raw,False),('',True),(raw,True))))):
 assert (r['index'],r['observation'],r['moments'])==(i,obs,m)
 if r['status']!='COMPLETE':
  assert r['status'] in ('TIME_LIMIT','MEMORY_LIMIT','RESOURCE_LIMIT','NUMERICAL_FAILURE') and 'analysis' not in r and r['incomplete_not_zero']
  if r['status']=='TIME_LIMIT':assert r['limit_snapshot']['seconds']>180
  if r['status']=='MEMORY_LIMIT':assert r['limit_snapshot']['memory']['working_set_bytes']>512*2**20
  continue
 a=r['analysis'];ref=full_reference(obs);assert a['complete'] and a['supported'] and a['no_word_mode'] and a['no_state_or_path_pruning'] and isfinite(a['log_evidence']) and abs(a['log_evidence']-log(ref['evidence']))<=1e-8 and abs(a['evidence_display']-ref['evidence'])<=1e-9
 assert a['arithmetic']=='BINARY64_LOG_APPROXIMATE_NOT_EXACT' and (a['action_states'],a['growth_states'])==((1+growth,growth) if obs else (1,0)) and r['seconds']<=180 and r['memory']['working_set_bytes']<=512*2**20
 lens={int(k):v for k,v in a['length_posterior'].items()};assert lens.keys()==ref['length_posterior'].keys() and abs(sum(lens.values())-1)<=1e-9
 for k,v in ref['length_posterior'].items():assert abs(lens[k]-v)<=1e-8
 if m:
  check_moments(a,ref,1e-8);ctx={ast.literal_eval(k):v for k,v in a['context_counts'].items()};assert abs(sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals']-sum(ctx.values()))<=1e-9
  assert abs(a['chosen_literals']+sum(len(s)*v for (s,u),v in zip(rules,a['chosen_rules']))+sum((j%8+1)*v for j,v in enumerate(a['chosen_background']))-sum(k*v for k,v in lens.items()))<=1e-9
 checks+=1
s=load(R/'summary.json');pred=dict(all_four_tiny_forward_references_pass_2044_terms=True,all_four_historical_cases_complete_positive=checks==4,both_nonempty_state_predictions_and_full_reference_outputs_pass=all(r['status']=='COMPLETE' for r in records if r['observation']),worker_900seconds_peak1GiB_and_incomplete_not_zero=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_resource_pass']==all(pred.values()) and s['complete']==checks and s['limited']==4-checks and s['predicted_nonempty_action_states']==1+growth and s['predicted_nonempty_growth_states']==growth and s['fixed_rules']==len(rules)
numerical=time.perf_counter()-T;assert numerical<=900;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_resource_pass=all(pred.values()),tiny_reference_cases=4,exact_original_terms=2044,historical_complete_reference_cases=2,completed_reverse_cases_checked=checks,nonempty_action_states=1+growth,nonempty_growth_states=growth,fixed_rules=len(rules),prefix_partition_cells=len(partition),symbol_state_bindings=growth,no_reverse_or_reference_producer_probability_import=True,approximate_not_certified_global_error=True,prior_unique_hash_checks=len(prior),numerical_seconds=numerical,total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
'''
code=header+helper+tiny+body+tail;ast.parse(code);p=Path('tools/verify_E309_fixed_rule_open_resource.py');assert not p.exists();p.write_text(code,encoding='utf-8')
design=Path('experiments/E309_fixed_rule_open_resource_design.md').read_text(encoding='utf-8').replace('# Prospective fixed-rule one-marker reverse resource comparison','# E309 prospective fixed-rule one-marker reverse resource protocol',1).replace('UNREGISTERED/UNEXECUTED. RegistrationmustwaitforE308complete independentreference/census auditseal.','Prospective registration requires completed independently audited/sealed E308 reference and state census.',1)
design+='\n## Frozen worker gate naming and inherited controls\n\nWorker retains four unchanged E306background-only source-free reference controls/2044exactoriginalterms beforehistoricalscoring; these do not claim fixedrulequalification. E307/E308 passedreference/control lineage separatelyqualifies fixedrules. Four operationalgate names are:allfourinheritedtinyreferencespass;allfourhistoricalcasescompletepositive;bothnonemptystatecounts/referencevectorspass;worker900seconds/peak1GiB/incompletenotzero. Allfrozenreferenceaccuracy/conservation checks remain mandatory prerequisites for everycompletion. Historicalcaseorder/caps/rounding/statecounts are unchanged from thisprotocol. Auditor reuses the sealedE308independentmath source as codepreparation provenance, with newfrozenworker and alloldsourceartifacts untouched.\n'
p=Path('experiments/E309_fixed_rule_open_resource_protocol.md');assert not p.exists();p.write_text(design,encoding='utf-8');print('E309 audit/protocol candidates prepared; no scientific execution')
