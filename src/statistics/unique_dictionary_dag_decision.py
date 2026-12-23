"""Formal-UD positive-option existence with explicitly fresh singleton completion.

Qualified only when original unobserved atoms >= entire unit inventory. This
sufficient completion condition is a scope restriction, never an exclusion.
"""
import math,time
from src.statistics.dictionary_dag_code_decision import DictionaryDAGModel
from src.statistics.length_two_unique_code import decide_length_two

class UniqueDictionaryDAGModel:
    def __init__(self,**spec):
        if spec.get('max_codeword_length',2) not in [1,2]:raise ValueError('Length1/2 formal UD only')
        observed={c for g in spec['observed_option_groups'] for raw in g for c in raw};self.fresh=sorted(set(spec['atom_alphabet'])-observed)
        if len(self.fresh)<len(spec['unit_inventory']):raise ValueError('Qualified fresh-atom completion capacity required; not a negative answer')
        self.base=DictionaryDAGModel(**spec);self.ud_complete=True;self.ud_reason=None;started=time.monotonic();self.ud_seconds=0
        if not self.base.compilation_complete or self.base.capacity_impossible or self.base.singleton_impossible:return
        z3=self.base.z3;active={};reach={c:z3.Bool('UD_positive_reachable_'+str(i)) for i,c in enumerate(sorted(observed))}
        def time_check():
            if time.monotonic()-started>=self.base.max_compile_seconds:self.ud_complete=False;self.ud_reason='UD_COMPILATION_TIME_CAP';return False
            return True
        for value,i in self.base.pool_ids.items():
            if not time_check():break
            active[value]=z3.Or(*[v==z3.BitVecVal(i,self.base.width) for v in self.base.variables.values()])
        if self.ud_complete:
            for c in sorted(observed):
                if not time_check():break
                self.base.solver.add(z3.Implies(active[c],z3.Not(reach[c])))
        if self.ud_complete:
            for value in self.base.pool:
                if not time_check():break
                if len(value)==2:
                    a,b=value;self.base.solver.add(z3.Implies(z3.And(active[value],z3.Or(active[a],reach[a])),reach[b]))
        self.ud_seconds=time.monotonic()-started

    def compilation(self):return dict(**self.base.compilation(),UD_compilation_complete=self.ud_complete,UD_compile_reason=self.ud_reason,UD_compile_seconds=self.ud_seconds,original_fresh_atoms=len(self.fresh),fresh_atom_sufficient_scope=True)

    def check(self,queries=()):
        b=self.base
        if not isinstance(queries,(list,tuple)) or len(queries)>128 or any(not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple)) or any(type(u) is not int for u in q[0]) or tuple(q[0]) not in b.word_index or type(q[1]) is not str or q[1] not in b.raws for q in queries):raise ValueError('Queries must use existing literal words and option raws')
        if not self.ud_complete:
            b.checks+=1;return dict(status='UNKNOWN_CENSORED',native_status='NOT_RUN_UD_COMPILATION_CENSORED',reason_unknown=self.ud_reason,witness=None,negative_certificate=None,solver_check_index=b.checks,timeout_ms=b.timeout_ms,resource_limit=b.resource_limit,seconds=0,compilation=self.compilation(),formal_UD_required=True)
        result=b.check(queries);result['compilation']=self.compilation();result['formal_UD_required']=True
        if result['status']=='POSSIBLE':
            w=result['witness'];key=dict(w['bindings']);decision=decide_length_two(list(key.values()));assert decision['uniquely_decodable'];unassigned=w['unassigned_units'];assert len(self.fresh)>=len(unassigned) and not set(''.join(key.values()))&set(self.fresh);full=dict(key);full.update(zip(unassigned,self.fresh));assert len(full)==len(b.units) and decide_length_two(list(full.values()))['uniquely_decodable'];w.update(formal_UD_partial_key=True,full_completion_count_is_unrestricted_positive_not_UD_count=True,fresh_singleton_UD_completion_lower_bound=math.perm(len(self.fresh),len(unassigned)),one_full_formal_UD_key=[[u,full[u]] for u in sorted(full)],UD_fresh_singleton_family_not_all_UD_keys=True,formal_atoms_not_rendered_or_physical_glyphs=True)
        return result
