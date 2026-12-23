from pathlib import Path
from datetime import datetime,timezone
from threading import Timer
from itertools import combinations
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.pinned_sat_adapter import solve_cnf,solver_class,status_of,SITE
from src.statistics.boolean_path_key import extract_key_path
from tests.test_pinned_sat_adapter import TestPinnedSatAdapter
for name in ('preregistration','source_freeze','inspection_code_freeze_v2','installation_freeze_v2','qualification_code_freeze'):verify_bindings(load('data/metadata/E747_'+name+'.json')['bindings'])
check_guard('E747_WHEEL_STATIC_INSPECTION_V2');assert load('results/E747/v1/inspection_v2/host_resources.json')['six_present']
out=Path('results/E747/v1/qualification');assert not out.exists();out.mkdir()
s=io.StringIO();t=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestPinnedSatAdapter));dump(out/'scientific_tests.json',dict(all_complete=t.wasSuccessful(),tests=t.testsRun,output=s.getvalue()));assert t.wasSuccessful()
Solver=solver_class();import pysat,pysolvers,six
modules={name:dict(path=Path(sys.modules[name].__file__).resolve().as_posix(),sha256=sha(Path(sys.modules[name].__file__).resolve())) for name in ('pysat','pysat.solvers','pysolvers','six')};assert pysat.__version__=='1.9.dev5';dump(out/'runtime_origins.json',dict(version=pysat.__version__,modules=modules,temp_files='tmp/E747_solver',optional_extras_requested=False))
totals=dict(cases=0,accepted_keys=0,full_map_queries=0)
for label in 'ABCDEFGHI':
    source=readgz('results/E746/v1/'+label+'.jsonl.gz')[0];enc=source['encoded'];blocks=[];answers=[];accepted=[]
    for iteration in range(101):
        if iteration==100:raise RuntimeError('Key cap, no exact count')
        answer=solve_cnf(enc['clauses']+blocks,len(enc['variables']));answers.append(answer)
        if answer['status']!='SAT':break
        key,path=extract_key_path(enc,answer['model'],source['graph']);assert key not in [a['mapping'] for a in accepted];accepted.append(dict(mapping=key,path=path));blocks.append([-enc['key_variables'][j][v] for j,v in enumerate(key)])
    assert answers[-1]['status']=='UNSAT_UNVERIFIED';assert {tuple(k['mapping']) for k in accepted}=={tuple(k['mapping']) for k in source['accepted']}
    full=[]
    for q in source['all_full_map_queries']:
        key=q['mapping'];answer=solve_cnf(enc['clauses']+[[enc['key_variables'][j][v]] for j,v in enumerate(key)],len(enc['variables']));assert answer['status']==('SAT' if q['answer']['status']=='SAT' else 'UNSAT_UNVERIFIED');full.append(dict(mapping=key,answer=answer))
    savegz(out/(label+'.jsonl.gz'),[dict(case_id=label,input_sha256=sha('results/E746/v1/'+label+'.jsonl.gz'),enumeration_answers=answers,accepted=accepted,blocking_clauses=blocks,all_full_map_queries=full,tiny_reference_exhaustive_match=True,proof_not_independently_checked=True)])
    totals['cases']+=1;totals['accepted_keys']+=len(accepted);totals['full_map_queries']+=len(full);dump(out/'checkpoint.json',dict(last_complete_case=label,**totals));print(dict(case=label,keys=len(accepted)))
# Fixed source-free pigeonhole8/7 interrupt-flag and clear probe, no engine grid.
var=lambda pigeon,hole:1+pigeon*7+hole
php=[[var(p,h) for h in range(7)] for p in range(8)]+[[-var(a,h),-var(b,h)] for h in range(7) for a,b in combinations(range(8),2)]
with Solver(name='g4',bootstrap_with=php,with_proof=True) as solver:
    solver.conf_budget(100000);solver.interrupt();before=solver.solve_limited(expect_interrupt=True);solver.clear_interrupt();timer=Timer(30,solver.interrupt);timer.daemon=True;timer.start()
    try:after=solver.solve_limited(expect_interrupt=True)
    finally:timer.cancel();timer.join();solver.clear_interrupt()
    proof=solver.get_proof();stats=solver.accum_stats()
unit=solve_cnf([[1]],1);assert after is False and unit['status']=='SAT'
dump(out/'interrupt_probe.json',dict(clauses=php,variables=56,before=status_of(before),after=status_of(after),unit_after_clear=unit,proof=proof,stats=stats,P2='PASS' if before is None else 'PARTIAL_RESULT_BEFORE_INTERRUPT_NEEDED',no_general_async_safety_claim=True))
assert sum(p.stat().st_size for p in Path('results/E747').rglob('*') if p.is_file())<134217728
dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=t.testsRun,**totals,P0='PENDING_AUDIT',P1='TINY_EXHAUSTIVE_REFERENCE_MATCH',P2='PASS' if before is None else 'PARTIAL_RESULT_BEFORE_INTERRUPT_NEEDED',natural_or_native_run=False,proof_checker_qualified=False));print(totals)
