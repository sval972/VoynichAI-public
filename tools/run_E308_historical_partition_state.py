from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import sys,time,platform,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E307_control_spec import CASES
from tools.E295_forward_reference import evidence
from tools.E282_process_memory import memory
from src.statistics.one_marker_rule_partition import OneMarkerRulePartition
from src.statistics.reverse_open_spelling_evidence import ReversedSpellingAutomaton
T=time.perf_counter();R=Path('results/E308/v1');reg=load('data/metadata/E308_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'] and not R.exists();R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E308_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
tiny=[]
for case in CASES:
 c=case['channel'];d=OneMarkerRulePartition(case['word_counts'],c['units'],c['bound'],c['rules'],c['weights'],c['background']);a=d.analyze(case['observation']);ref=evidence(case['observation'],case['word_counts'],F(1,10),c);assert abs(a['evidence']-float(ref['evidence']))<=1e-10 and a['supported']==ref['supported'];tiny.append(dict(index=case['index'],analysis=a))
savegz(R/'tiny_reference_records.jsonl.gz',encode(tiny));inp=load('data/metadata/E301_study_input.json');A=tuple(inp['source_snapshot']['alphabet']);units=tuple(inp['units']);rules=tuple(tuple(r) for r in inp['rules']);raw=inp['queries'][1]['raw'];assert len(A)==130 and len(rules)==10 and len(raw)==1
start=time.perf_counter();d=OneMarkerRulePartition(inp['word_counts'],units,8,rules,(F(1),)*len(rules),F(1,1000));reference_seconds=time.perf_counter()-start;oldref=readgz('results/E306/v1/historical_forward_references.jsonl.gz')[0]['reference']['source_forward'];assert list(A)==oldref['alphabet']
for n in range(1,9):assert abs(sum(v for (k,mask),v in d.partitions.items() if k==n)-oldref['length_probabilities'][str(n)])<=1e-10
outputs=[]
for obs in ('',raw):
 a=d.analyze(obs);assert a['supported'] and abs(sum(a['length_posterior'].values())-1)<=1e-9;actions=sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals'];assert abs(actions-sum(a['context_counts'].values()))<=1e-9;consumed=a['chosen_literals']+sum(len(s)*v for (s,u),v in zip(rules,a['chosen_rules']))+sum((i%8+1)*v for i,v in enumerate(a['chosen_background']));assert abs(consumed-sum(n*p for n,p in a['length_posterior'].items()))<=1e-9;outputs.append(dict(observation=obs,analysis=a))
savegz(R/'historical_reference_records.jsonl.gz',encode(outputs));savegz(R/'historical_partitions.jsonl.gz',encode([dict(length=n,mask=mask,source_mass=p) for (n,mask),p in sorted(d.partitions.items())]));savegz(R/'source_stopping_kernels.jsonl.gz',[dict(additional_characters=t,interior=core.tolist(),after_one_BOS=first.tolist(),BOS=initial) for t,(core,first,initial) in enumerate(d.stop)])
a=ReversedSpellingAutomaton([s for s,u in rules]);prefixes=['']*len(a.children);stack=[0]
while stack:
 node=stack.pop()
 for c,ch in a.children[node].items():prefixes[ch]=prefixes[node]+c;stack.append(ch)
transitions=[[a.transition(node,c) for c in A] for node in range(len(prefixes))];dump(R/'symbol_transition_table.json',dict(alphabet=A,node_prefixes=prefixes,transitions=transitions));deep=sum(len(s)>=3 for s in prefixes);states={(0,())};stage=[];symbolstart=time.perf_counter()
for k in range(1,9):
 states={(transitions[node][ci],(c,*head[:1])) for node,head in states for ci,c in enumerate(A)};savegz(R/f'symbol_stage_{k}.jsonl.gz',[dict(node=node,head=head) for node,head in sorted(states)]);stage.append(dict(length=k,states=len(states),lower=130 if k==1 else 130**2,upper=130 if k==1 else 130**2+deep));assert stage[-1]['lower']<=len(states)<=stage[-1]['upper'];dump(R/'progress.json',dict(phase='SYMBOLIC',stage=k,states=len(states),seconds=time.perf_counter()-T))
 if time.perf_counter()-T>300:raise RuntimeError('registered resource cap; incomplete unscored')
grow=sum(r['states'] for r in stage);act=1+grow;uppergrowth=130+7*(130**2+deep);upperaction=uppergrowth+1;assert deep<=80 and grow<=uppergrowth<=118990 and act<=upperaction<=118991;dump(R/'symbolic_census.json',dict(stages=stage,deep_nodes=deep,action_states=act,growth_states=grow,action_upper=upperaction,growth_upper=uppergrowth,all_paths_covered_by_positive_background=True,symbolic_seconds=time.perf_counter()-symbolstart));elapsed=time.perf_counter()-T;mem=memory();pred=dict(all64_tiny_reference_vectors_rechecked=True,all_historical_source_partitions_empty_marker_moments_valid=True,all_eight_symbolic_stages_and_prospective_upperbounds_valid=True,operational_300seconds_1GiB=elapsed<=300 and mem['peak_working_set_bytes']<2**30);dump(R/'summary.json',dict(source_alphabet=130,units=30,rules=10,tiny_cases=64,historical_cases=2,partition_cells=len(d.partitions),trie_nodes=len(d.children),symbol_nodes=len(prefixes),deep_symbol_nodes=deep,action_states=act,growth_states=grow,action_upper=upperaction,growth_upper=uppergrowth,reference_constructor_seconds=reference_seconds,predictions=pred,joint_resource_pass=all(pred.values()),seconds=elapsed,memory=mem,no_reverse_historical_probability_run=True,no_fitting_native_or_word_mode=True,approximate_historical_reference=True));print(load(R/'summary.json'))
