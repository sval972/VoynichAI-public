"""Fixed local g4 adapter. UNKNOWN and unchecked UNSAT remain distinct."""
from pathlib import Path
from threading import Timer,Event
import sys,time,tempfile,hashlib
ROOT=Path(__file__).resolve().parents[2]
SITE=ROOT/'envs/E747_sat_site_v2'

def status_of(result):
    if result is True:return 'SAT'
    if result is False:return 'UNSAT_UNVERIFIED'
    if result is None:return 'UNKNOWN'
    raise ValueError('Unexpected solver status')

def normalize_model(literals,variables):
    if literals is None:raise ValueError('Missing SAT model')
    values={}
    for literal in literals:
        if type(literal) is not int or not 0<abs(literal)<=variables or abs(literal) in values:raise ValueError('Invalid signed model')
        values[abs(literal)]=literal>0
    if set(values)!=set(range(1,variables+1)):raise ValueError('Incomplete SAT model')
    return [values[v] for v in range(1,variables+1)]

def verify_sha(path,expected):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=expected:raise ValueError('Pinned payload changed')

def solver_class():
    temp=ROOT/'tmp/E747_solver';temp.mkdir(parents=True,exist_ok=True);tempfile.tempdir=str(temp)
    if str(SITE) not in sys.path:sys.path.insert(0,str(SITE))
    from pysat.solvers import Solver
    import pysat,pysolvers
    for module in (pysat,sys.modules['pysat.solvers'],pysolvers):
        if not Path(module.__file__).resolve().is_relative_to(SITE.resolve()):raise ValueError('Unpinned module origin')
    return Solver

def solve_cnf(clauses,variables,seconds=30,conflicts=100000):
    if any(type(l) is not int or not 0<abs(l)<=variables for clause in clauses for l in clause):raise ValueError('Invalid literal')
    if seconds<=0:return dict(status='UNKNOWN',reason='ZERO_TIME_BUDGET',model=None,signed_model=None,proof=None,stats=None,seconds=0,timer_fired=False)
    Solver=solver_class();start=time.perf_counter();fired=Event()
    with Solver(name='g4',bootstrap_with=clauses,with_proof=False) as solver:
        solver.conf_budget(conflicts)
        def interrupt():fired.set();solver.interrupt()
        timer=Timer(max(0,seconds-(time.perf_counter()-start)),interrupt);timer.daemon=True;timer.start()
        try:result=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel();timer.join();solver.clear_interrupt()
        signed=solver.get_model() if result is True else None;proof=solver.get_proof() if result is False else None;stats=solver.accum_stats()
    model=normalize_model(signed,variables) if result is True else None
    if model is not None and not all(any(model[abs(l)-1]==(l>0) for l in clause) for clause in clauses):raise ValueError('Solver model violates input CNF')
    return dict(status=status_of(result),reason='BUDGET_OR_INTERRUPT' if result is None else None,model=model,signed_model=signed,proof=proof,stats=stats,seconds=time.perf_counter()-start,timer_fired=fired.is_set(),proof_independently_checked=False,engine='g4',package='python-sat1.9.dev5')
