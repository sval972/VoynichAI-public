from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.boolean_support_table_smt2_decision import decide_boolean_tables
from src.statistics.positive_option_capacity_adapter import transport_options,_certain
p=load('data/metadata/E635_preregistration.json')
for n in ['preregistration','qualification_output_freeze','matrix_code_freeze','matrix_input_freeze']:verify_bindings(load('data/metadata/E635_'+n+'.json')['bindings'])
check_guard('E635_FAST_MATRIX_READINESS');out=Path('results/E635/v1/MATRIX');(out/'decisions').mkdir(exist_ok=False);dump(out/'runtime_provenance.json',inspect_pinned_runtime());cases={c['case_id']:c for c in read('results/E634/v1/cases_without_answers.jsonl.gz')};classes=read('results/E634/v1/classes_without_answers.jsonl.gz');start=time.monotonic();paths=[];counts=collections.Counter();bykind={};halt=None;gate=None;processed=set()
for c in classes:
    if time.monotonic()-start>=p['matrix_seconds'] or Path(p['stop_marker_classes']).exists():break
    if c['kind']=='NATIVE_ROUTE_UNION' and gate is None:
        gate=bykind.get('KNOWN_BLIND_BASE',{}).get('18',{}).get('POSSIBLE',0)>=12 and bykind.get('KNOWN_BLIND_BASE',{}).get('42',{}).get('POSSIBLE',0)>=8
        if not gate:break
    s=c['spec'];r=decide_boolean_tables(s['unit_inventory'],s['atom_alphabet'],c['groups'],max_codeword_length=s['max_codeword_length'],timeout_ms=p['matrix_timeout_ms'],resource_limit=p['matrix_resource_limit']);projections=[]
    if r['status']=='POSSIBLE':
        w=dict(r['witness']);w['certain_option_lexical_witness_indices']=_certain(s,dict(w['bindings']))
    else:w=None
    for caseid in c['members']:
        target=cases[caseid];ts=target['spec'];cert=transport_options(w,s,ts,[]) if w else None;projections.append(dict(case_id=caseid,status=r['status'],witness=cert));counts[r['status']]+=1;bykind.setdefault(target['kind'],{}).setdefault(str(target['sample_groups']),collections.Counter())[r['status']]+=1;processed.add(caseid)
        if target['kind']=='KNOWN_BLIND_BASE' and r['status']=='IMPOSSIBLE':halt='KNOWN_CONTROL_REJECTED'
    path=out/'decisions'/(c['class_id']+'.json');dump(path,dict(class_id=c['class_id'],representative_case_id=c['representative_case_id'],result=r,projections=projections,no_old_supplied_word_or_teacher_seed=True));paths.append(path.as_posix());dump(out/'progress.json',dict(processed_classes=len(paths),registered_classes=len(classes),processed_cases=len(processed),counts=dict(counts),counts_by_kind_sample={k:{s:dict(v) for s,v in vs.items()} for k,vs in bykind.items()},control_gate=gate,halt=halt,seconds=time.monotonic()-start));print(dict(class_id=c['class_id'],kind=c['kind'],groups=c['sample_groups'],status=r['status'],represented_cases=len(c['members']),core=r['negative_core_group_indices'],compile_seconds=r['compile_seconds'],check_seconds=r['check_seconds'],seconds=time.monotonic()-start),flush=True)
    if halt:break
status='CORRECTNESS_HALT' if halt else 'CONTROL_GATE_NOT_MET' if gate is False else 'COMPLETE_EXECUTION' if len(paths)==len(classes) else 'TIME_OR_STOP_CENSORED';dump(out/'summary.json',dict(status=status,halt=halt,processed_classes=len(paths),registered_classes=len(classes),processed_cases=len(processed),registered_cases=64,not_run_case_ids=sorted(set(cases)-processed),counts=dict(counts),counts_by_kind_sample={k:{s:dict(v) for s,v in vs.items()} for k,vs in bykind.items()},control_gate=gate,decision_paths=paths,seconds=time.monotonic()-start,configured_timeout_ms=p['matrix_timeout_ms'],configured_resource_limit=p['matrix_resource_limit'],no_old_supplied_word_or_teacher_seed=True));assert not halt
