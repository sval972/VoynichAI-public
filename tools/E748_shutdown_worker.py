from pathlib import Path
from datetime import datetime,timezone
from itertools import combinations
from threading import Timer
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.boolean_path_key import extract_key_path
config=json.loads(sys.argv[1]);proof=config['proof'];probe=config['probe'];rep=config['replicate'];name=f'P{int(proof)}_I{int(probe)}_R{rep}'
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E748_'+n+'.json')['bindings'])
verify_bindings(load('data/metadata/E747_installation_freeze_v2.json')['bindings'])
if proof:from src.statistics.pinned_sat_adapter import solve_cnf,solver_class,status_of
else:from src.statistics.pinned_sat_adapter_no_proof import solve_cnf,solver_class,status_of
out=Path('results/E748/v1')/name;assert not out.exists();out.mkdir();dump(out/'started.json',dict(utc=datetime.now(timezone.utc).isoformat(),**config,source_free_only=True))
for label in 'ABCDEFGHI':
    old=readgz('results/E746/v1/'+label+'.jsonl.gz')[0];enc=old['encoded'];answers=[];blocks=[];accepted=[]
    for iteration in range(101):
        assert iteration<100,'Fixed key cap';answer=solve_cnf(enc['clauses']+blocks,len(enc['variables']));answers.append(answer)
        if answer['status']!='SAT':break
        key,path=extract_key_path(enc,answer['model'],old['graph']);assert key not in [a['mapping'] for a in accepted];accepted.append(dict(mapping=key,path=path));blocks.append([-enc['key_variables'][j][v] for j,v in enumerate(key)])
    assert answers[-1]['status']=='UNSAT_UNVERIFIED' and {tuple(a['mapping']) for a in accepted}=={tuple(a['mapping']) for a in old['accepted']}
    full=[]
    for q in old['all_full_map_queries']:
        key=q['mapping'];answer=solve_cnf(enc['clauses']+[[enc['key_variables'][j][v]] for j,v in enumerate(key)],len(enc['variables']));assert answer['status']==('SAT' if q['answer']['status']=='SAT' else 'UNSAT_UNVERIFIED');full.append(dict(mapping=key,answer=answer))
    savegz(out/(label+'.jsonl.gz'),[dict(case_id=label,input_sha256=sha('results/E746/v1/'+label+'.jsonl.gz'),enumeration_answers=answers,blocking_clauses=blocks,accepted=accepted,all_full_map_queries=full)]);dump(out/'checkpoint.json',dict(last_complete_case=label))
if probe:
    Solver=solver_class();var=lambda p,h:1+p*7+h;php=[[var(p,h) for h in range(7)] for p in range(8)]+[[-var(a,h),-var(b,h)] for h in range(7) for a,b in combinations(range(8),2)]
    with Solver(name='g4',bootstrap_with=php,with_proof=proof) as solver:
        solver.conf_budget(100000);solver.interrupt();before=solver.solve_limited(expect_interrupt=True);solver.clear_interrupt();timer=Timer(30,solver.interrupt);timer.daemon=True;timer.start()
        try:after=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join();solver.clear_interrupt()
        drup=solver.get_proof() if proof else None;stats=solver.accum_stats()
    unit=solve_cnf([[1]],1);assert after is False and unit['status']=='SAT';dump(out/'probe.json',dict(clauses=php,variables=56,before=status_of(before),after=status_of(after),unit=unit,proof=drup,stats=stats))
dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),payload_complete=True,cases=9,keys=12,full_maps=35,**config,successful_process_exit_not_yet_known=True));print(dict(cell=name,payload_complete=True),flush=True)
