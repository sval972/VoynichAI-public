"""Independent trace arithmetic; no diagnostic-producer/compiler/solver import."""
from pathlib import Path
import sys,time,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E649_'+n+'.json')['bindings'])
check_guard('E649_FROZEN_TRACE_DIAGNOSTIC');start=time.monotonic();out=Path('results/E649/v1');s=load(out/'summary.json')
models={x['case_id']:x['spec'] for x in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={x['case_id']:x for x in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')}
old=load('results/E644/v1/BLIND/audited_case_answers.json');oracle=load('results/E644/v1/ASSISTED/audited_case_answers.json')
stops=collections.Counter();hist=collections.Counter();stages={};partition=collections.Counter();N=proposed=observed_hit=full_hit=cubes=unknown=discharges=missing=0;total=[];nested=[];seen=set()
def close(a,b):assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-5),(a,b)
def verify_stage(got,obj,nest=None):
    if obj is None:assert got==dict(status='NOT_RUN',reason=None,seconds=0.0,nodes=None,states=None);return
    assert got['status']==obj['status'] and got['reason']==obj.get('stop_reason',obj.get('reason')) and got['seconds']==obj['seconds']
    inner=obj.get(nest) if nest else obj
    assert got['nodes']==(None if inner is None else inner.get('nodes')) and got['states']==(None if inner is None else inner.get('states'))
    assert math.isfinite(got['seconds']) and got['seconds']>=0
def count_stage(name,row):stages.setdefault(name,collections.Counter())[row['status']+'|'+str(row['reason'])]+=1
for path,dpath in zip(load('results/E648/v1/CONTROLS_V2/summary.json')['case_paths'],s['case_paths'],strict=True):
    c,=read(path);cid=c['case_id'];r=c['result'];d=load(dpath);assert d['case_id']==cid and cid not in seen;seen.add(cid)
    t=truth[cid];u=models[cid]['unit_inventory'];key=dict(t['actual_key']);theta=dict(zip(u,t['unit_lengths']));assert theta=={x:len(key[x]) for x in u}
    obs=set(x for w in t['intended_words'] for x in w)
    assert d['units']==len(u) and d['observed_units']==len(obs) and d['teacher_double_units']==sum(n==2 for n in theta.values())
    assert d['view']==t['view'] and d['style']==t['style'] and d['k']==t['k'] and d['old_blind_status']==old[cid]['status'] and d['oracle_length_status']==oracle[cid]['status']
    assert d['status']==r['status'] and d['stop_reason']==r['stop_reason'] and len(d['attempts'])==len(r['attempts'])
    distances=[];local_hist=collections.Counter();backlog=[];removed_total=0
    parts=dict(proposal=0.,exact_profile=0.,generalization=0.,cube_verification=0.,final_proof_verification=0.);inner_seconds=[]
    for i,(a,got) in enumerate(zip(r['attempts'],d['attempts'],strict=True)):
        lengths=dict(zip(u,a['proposal']['unit_lengths'],strict=True));da=len([x for x in u if lengths[x]!=theta[x]]);do=len([x for x in obs if lengths[x]!=theta[x]])
        distances.append((da,do));assert got['index']==i and got['all_unit_distance']==da and got['observed_unit_distance']==do and got['proposed_double_units']==sum(n==2 for n in lengths.values())
        for name,obj,nest in [('proposal',a['proposal'],'private_result'),('exact_profile',a['profile_result'],'decision'),('generalization',a['generalization'],None),('cube_verification',a['cube_verification'],None)]:
            verify_stage(got['stages'][name],obj,nest);parts[name]+=0 if obj is None else obj['seconds'];count_stage(name,got['stages'][name])
        inner=a['proposal']['private_result'];inner_seconds.append(0 if inner is None else inner['seconds'])
        if inner is not None:assert inner['seconds']<=a['proposal']['seconds']+1e-5
        accepted=a['cube_verification'] is not None and a['cube_verification']['status']=='VERIFIED'
        if accepted:
            assumptions=a['generalization']['proof']['assumptions'];assert any(theta[x]!=n for x,n in assumptions)
            local_hist[str(len(assumptions))]+=1;assert got['cube_size']==len(assumptions)
            discharged=[p for p in backlog if all(dict(zip(u,p))[x]==n for x,n in assumptions)]
            assert discharged==a['unknown_profiles_discharged'];backlog=[p for p in backlog if p not in discharged]
        else:
            assert got['cube_size'] is None and not a['unknown_profiles_discharged']
            if a['profile_result'] is None or a['profile_result']['status']!='POSSIBLE':backlog.append(a['proposal']['unit_lengths'])
        removed_total+=len(a['unknown_profiles_discharged']);assert got['discharged']==len(a['unknown_profiles_discharged'])
    for col,label in [(0,'all_unit'),(1,'observed_unit')]:
        assert d['first_'+label+'_distance']==(distances[0][col] if distances else None)
        assert d['best_'+label+'_distance']==(min(a[col] for a in distances) if distances else None)
    assert d['teacher_all_lengths_ever_proposed']==any(a==0 for a,b in distances)
    assert d['teacher_observed_lengths_ever_proposed']==any(b==0 for a,b in distances)
    assert d['cube_sizes']==dict(local_hist) and d['verified_cubes']==sum(local_hist.values())==len(r['verified_cubes'])
    assert backlog==r['unknown_profiles'] and d['unresolved_profiles']==len(backlog) and d['discharges']==removed_total
    final=r['final_scheduler']
    if final is None:assert d['final_stages'] is None
    else:
        for name,nest in [('proposal','private_result'),('verification',None)]:verify_stage(d['final_stages'][name],final[name],nest);count_stage('final_'+name,d['final_stages'][name])
        parts['proposal']+=final['proposal']['seconds'];parts['final_proof_verification']+=0 if final['verification'] is None else final['verification']['seconds']
        inner=final['proposal']['private_result'];inner_seconds.append(0 if inner is None else inner['seconds'])
    parts['residual_filter_bookkeeping']=r['seconds']-sum(parts.values());assert parts['residual_filter_bookkeeping']>=-1e-5
    for name,value in parts.items():close(d['time_partition'][name],value);partition[name]+=value
    close(d['nested_private_proposal_seconds'],sum(inner_seconds));close(sum(d['time_partition'].values()),r['seconds']);assert d['seconds']==r['seconds']
    total.append(r['seconds']);nested.append(sum(inner_seconds));stops[str(r['stop_reason'])]+=1;hist.update(local_hist);N+=1;proposed+=len(distances);missing+=not distances;full_hit+=d['teacher_all_lengths_ever_proposed'];observed_hit+=d['teacher_observed_lengths_ever_proposed'];cubes+=len(r['verified_cubes']);unknown+=len(backlog);discharges+=removed_total
    assert time.monotonic()-start<600
assert s['status']=='COMPLETE_EXECUTION' and seen==set(models) and N==32
for k,v in dict(cases=N,attempts=proposed,cases_without_proposals=missing,teacher_all_lengths_ever_proposed=full_hit,teacher_observed_lengths_ever_proposed=observed_hit,verified_cubes=cubes,unresolved_profiles=unknown,discharges=discharges).items():assert s[k]==v,(k,s[k],v)
assert s['stop_reasons']==dict(stops) and s['cube_sizes']==dict(hist) and s['stage_counts']=={k:dict(v) for k,v in stages.items()}
for k,v in partition.items():close(s['time_partition'][k],v)
close(s['case_seconds'],sum(total));close(s['nested_private_proposal_seconds'],sum(nested))
dump(out/'independent_diagnostic_audit.json',dict(status='pass_independent_trace_arithmetic_and_teacher_exclusion_checks',all_complete=True,cases=N,profiles=proposed,verified_cubes=cubes,teacher_exclusions=0,fixtures=12,no_search=True,no_diagnostic_producer_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',cases=N,profiles=proposed))
