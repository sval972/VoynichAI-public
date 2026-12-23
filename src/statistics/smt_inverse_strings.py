"""Independent bounded-string formulation of the finite inverse-code model.

No custom word-cut, crib, family or lazy-search implementation is imported.
The dependency is pinned in the project; unknown never means impossible.
"""
from pathlib import Path
import sys,math,time


def local_z3():
    target=Path(__file__).resolve().parents[2]/'environments/E582_z3_5_1_0/site-packages'
    if str(target) not in sys.path:sys.path.insert(0,str(target))
    import z3
    if not Path(z3.__file__).resolve().is_relative_to(target.resolve()) or z3.get_version_string()!='5.1.0':
        raise ValueError('Pinned project-local Z3 runtime required')
    return z3


class StringInverseModel:
    def __init__(self,plaintext_words,observed_occurrences,unit_inventory,atom_alphabet,
                 max_codeword_length=2,timeout_ms=500,resource_limit=1000000):
        if (not isinstance(unit_inventory,(list,tuple)) or not unit_inventory
                or len(unit_inventory)>64 or len(set(unit_inventory))!=len(unit_inventory)
                or any(type(u) is not int or u<0 for u in unit_inventory)):
            raise ValueError('Distinct supplied nonnegative inventory required')
        if (not isinstance(atom_alphabet,(list,tuple)) or not atom_alphabet
                or len(set(atom_alphabet))!=len(atom_alphabet)
                or any(type(c) is not str or len(c)!=1 or not 0x21<=ord(c)<=0x7e for c in atom_alphabet)):
            raise ValueError('Qualified distinct graphic ASCII atom alphabet required')
        if (type(max_codeword_length) is not int or not 1<=max_codeword_length<=8
                or type(timeout_ms) is not int or not 1<=timeout_ms<=60000
                or type(resource_limit) is not int or resource_limit<1):
            raise ValueError('Bounded lengths and positive solver limits required')
        allowed=set(unit_inventory);alphabet=set(atom_alphabet)
        if (not isinstance(plaintext_words,(list,tuple))
                or any(not isinstance(w,(list,tuple)) or not w or len(w)>128
                       or any(type(u) is not int or u not in allowed for u in w) for w in plaintext_words)):
            raise ValueError('Bounded literal unit words required')
        if (not isinstance(observed_occurrences,(list,tuple))
                or any(type(raw) is not str or not raw or len(raw)>128
                       or any(c not in alphabet for c in raw) for raw in observed_occurrences)):
            raise ValueError('Bounded literal observed atom words required')
        self.words=sorted(set(map(tuple,plaintext_words)));self.raws=sorted(set(observed_occurrences))
        self.units=list(unit_inventory);self.alphabet=alphabet;self.length=max_codeword_length
        self.domain=sum(len(alphabet)**n for n in range(1,self.length+1))
        if self.domain>4096:raise ValueError('Qualified finite domain bound exceeded')
        self.z3=z3=local_z3();self.timeout_ms=timeout_ms;self.resource_limit=resource_limit
        self.active=sorted({u for w in self.words for u in w});self.variables={u:z3.String('unit_'+str(u)) for u in self.active}
        self.solver=z3.Solver();self.solver.set(timeout=timeout_ms,rlimit=resource_limit,random_seed=0)
        letters=[z3.Re(c) for c in sorted(alphabet)];regex=z3.Plus(letters[0] if len(letters)==1 else z3.Union(*letters))
        for variable in self.variables.values():
            self.solver.add(z3.Length(variable)>=1,z3.Length(variable)<=self.length,z3.InRe(variable,regex))
        if len(self.variables)>1:self.solver.add(z3.Distinct(*self.variables.values()))
        if self.domain<len(self.units):self.solver.add(z3.BoolVal(False))
        self.expressions={w:self.variables[w[0]] if len(w)==1 else z3.Concat(*[self.variables[u] for u in w]) for w in self.words}
        for raw in self.raws:
            self.solver.add(z3.Or(*[expression==z3.StringVal(raw) for expression in self.expressions.values()]))
        self.base_smt2=self.solver.to_smt2();self.checks=0

    def check(self,queries=()):
        if (not isinstance(queries,(list,tuple)) or len(queries)>128
                or any(not isinstance(q,(list,tuple)) or len(q)!=2
                       or not isinstance(q[0],(list,tuple)) or tuple(q[0]) not in self.words
                       or q[1] not in self.raws for q in queries)):
            raise ValueError('Existing lexical words/raw types required for queries')
        z3=self.z3;self.checks+=1;started=time.monotonic();self.solver.push()
        try:
            for word,raw in queries:self.solver.add(self.expressions[tuple(word)]==z3.StringVal(raw))
            outcome=self.solver.check();native=str(outcome);witness=None;reason=None
            if outcome==z3.sat:
                model=self.solver.model();key={u:model.eval(variable,model_completion=True).as_string() for u,variable in self.variables.items()}
                assert len(set(key.values()))==len(key) and all(1<=len(v)<=self.length and set(v)<=self.alphabet for v in key.values())
                certain=[[i for i,w in enumerate(self.words) if ''.join(key[u] for u in w)==raw] for raw in self.raws]
                assert all(certain) and all(''.join(key[u] for u in w)==raw for w,raw in queries)
                witness=dict(bindings=[[u,key[u]] for u in self.active],unassigned_units=[u for u in self.units if u not in key],full_completion_count=math.perm(self.domain-len(key),len(self.units)-len(key)),certain_lexical_witness_indices=certain,one_solver_model_not_preferred_rule=True)
                status='POSSIBLE'
            elif outcome==z3.unsat:status='IMPOSSIBLE'
            else:status='UNKNOWN_CENSORED';reason=self.solver.reason_unknown()
            statistics=self.solver.statistics();stats={name:statistics.get_key_value(name) for name in statistics.keys()}
            return dict(status=status,native_status=native,reason_unknown=reason,witness=witness,statistics=stats,seconds=time.monotonic()-started,solver_check_index=self.checks,timeout_ms=self.timeout_ms,resource_limit=self.resource_limit,negative_certificate='SMT_UNSAT_FINITE_MODEL' if status=='IMPOSSIBLE' else None,unused_inventory_capacity_explicit=True,no_key_message_or_semantic_uniqueness_claim=True)
        finally:self.solver.pop()
