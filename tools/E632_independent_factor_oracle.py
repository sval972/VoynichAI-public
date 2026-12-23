"""Independent original-capacity integer factors, bounded and source-pinned."""
from pathlib import Path
import time,gzip
from tools.run_positional_inventory import dump
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.dictionary_dag_code_decision import _local_z3
from tools.E626_independent_literals import certificate

class FactorOracle:
    def __init__(self,out,config):
        self.out=Path(out);self.out.mkdir(exist_ok=False);self.p=config
        dump(self.out/'runtime_provenance.json',inspect_pinned_runtime());self.z3=_local_z3()
    def check(self,groups,s,tag):
        z3=self.z3;p=self.p;D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));units=s['unit_inventory'];nr=sum(map(len,groups));nt=sum(len(row) for g in groups for row in g)
        if D<len(units):return dict(status='IMPOSSIBLE',witness=None,reason='INDEPENDENT_ORIGINAL_CAPACITY')
        if any(not g for g in groups):
            solver=z3.SolverFor('QF_LIA');solver.add(z3.BoolVal(False));assert solver.check()==z3.unsat
            with gzip.open(self.out/(tag+'.smt2.gz'),'wt',encoding='utf8') as f:f.write(solver.sexpr())
            return dict(status='IMPOSSIBLE',witness=None,reason='INDEPENDENT_EMPTY_COMPLETE_FACTOR',empty_group_indices=[i for i,g in enumerate(groups) if not g])
        if nr>p['oracle_max_rows'] or nt>p['oracle_max_terms']:return dict(status='UNSUPPORTED_SCOPE',witness=None,reason='FROZEN_FORMULA_SIZE_CAP',rows=nr,terms=nt)
        ts=time.monotonic();pool=sorted({v for g in groups for row in g for u,v in row},key=lambda v:(len(v),v));ids={v:i for i,v in enumerate(pool)};variables={u:z3.Int('factor_unit_'+str(i)) for i,u in enumerate(units)};solver=z3.SolverFor('QF_LIA');solver.set(timeout=p['oracle_timeout_ms'],rlimit=p['oracle_resource_limit'],random_seed=0)
        for i,u in enumerate(units):x=variables[u];solver.add(z3.Or(z3.And(x>=0,x<len(pool)),x==len(pool)+i))
        solver.add(z3.Distinct(*variables.values()))
        for g in groups:
            terms=[]
            for row in g:
                if time.monotonic()-ts>=p['oracle_compile_seconds']:return dict(status='UNKNOWN_CENSORED',witness=None,reason='FORMULA_COMPILE_CAP',rows=nr,terms=nt)
                terms.append(z3.And(*[variables[u]==ids[v] for u,v in row]))
            solver.add(z3.Or(*terms))
        with gzip.open(self.out/(tag+'.smt2.gz'),'wt',encoding='utf8') as f:f.write(solver.sexpr())
        begin=time.monotonic();a=solver.check();status='POSSIBLE' if a==z3.sat else 'IMPOSSIBLE' if a==z3.unsat else 'UNKNOWN_CENSORED';w=None
        if a==z3.sat:
            model=solver.model();values={u:model.eval(x,model_completion=True).as_long() for u,x in variables.items()};assert len(values)==len(set(values.values()));needed=set();chosen=[]
            for g in groups:
                i=next(i for i,row in enumerate(g) if all(values[u]==ids[v] for u,v in row));chosen.append(i);needed.update(u for u,v in g[i])
            assert all(0<=values[u]<len(pool) for u in needed);w=certificate({u:pool[values[u]] for u in needed},s);w['chosen_input_row_indices']=chosen
        return dict(status=status,witness=w,reason_unknown=solver.reason_unknown() if a==z3.unknown else None,rows=nr,terms=nt,compile_seconds=begin-ts,check_seconds=time.monotonic()-begin,private_sentinels_not_literal_codes=True)
