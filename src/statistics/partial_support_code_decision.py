"""Exact partial-code existence formulation of the unrestricted injective model.

Derived from the frozen E586 compiler, separately qualified in E588. Private
unassigned sentinels are not literal codewords or a full-key quotient.

Compile literal cut tables, then solve finite bit-vector partial assignments.
Never treat an incomplete table as UNSAT. Sentinels denote no binding.
"""
from pathlib import Path
import itertools,math,sys,time


class _CompileCap(Exception):
    pass


def _local_z3():
    target=Path(__file__).resolve().parents[2]/'environments/E582_z3_5_1_0/site-packages'
    if str(target) not in sys.path:sys.path.insert(0,str(target))
    import z3
    if not Path(z3.__file__).resolve().is_relative_to(target.resolve()) or z3.get_version_string()!='5.1.0':
        raise ValueError('Pinned project-local Z3 runtime required')
    return z3


class PartialSupportModel:
    def __init__(self,plaintext_words,observed_occurrences,unit_inventory,atom_alphabet,
                 max_codeword_length=2,timeout_ms=500,resource_limit=1000000,
                 max_cut_attempts=1000000,max_rows=200000,max_pool_attempts=1000000,
                 max_pool_values=200000,max_compile_seconds=30):
        started=time.monotonic();self.started=started
        if (not isinstance(unit_inventory,(list,tuple)) or not unit_inventory
                or len(unit_inventory)>64 or len(set(unit_inventory))!=len(unit_inventory)
                or any(type(u) is not int or u<0 for u in unit_inventory)):
            raise ValueError('Distinct supplied nonnegative inventory required')
        if (not isinstance(atom_alphabet,(list,tuple)) or not atom_alphabet
                or len(atom_alphabet)>4096 or len(set(atom_alphabet))!=len(atom_alphabet)
                or any(type(c) is not str or len(c)!=1 or 0xd800<=ord(c)<=0xdfff for c in atom_alphabet)):
            raise ValueError('Distinct literal Unicode-scalar atom labels required')
        if (type(max_codeword_length) is not int or not 1<=max_codeword_length<=8
                or type(timeout_ms) is not int or not 1<=timeout_ms<=60000
                or any(type(v) is not int or v<1 for v in
                       [resource_limit,max_cut_attempts,max_rows,max_pool_attempts,max_pool_values])
                or type(max_compile_seconds) not in [int,float]
                or not math.isfinite(max_compile_seconds) or max_compile_seconds<=0):
            raise ValueError('Positive bounded compilation/solver controls required')
        allowed=set(unit_inventory);alphabet=set(atom_alphabet)
        if (not isinstance(plaintext_words,(list,tuple))
                or any(not isinstance(w,(list,tuple)) or not w or len(w)>128
                       or any(type(u) is not int or u not in allowed for u in w) for w in plaintext_words)):
            raise ValueError('Bounded literal unit words required')
        if (not isinstance(observed_occurrences,(list,tuple))
                or any(type(raw) is not str or not raw or len(raw)>128
                       or any(c not in alphabet for c in raw) for raw in observed_occurrences)):
            raise ValueError('Bounded literal observed atom words required')
        self.words=sorted(set(map(tuple,plaintext_words)));self.raws=sorted(set(observed_occurrences));self.units=list(unit_inventory);self.alphabet=alphabet;self.length=max_codeword_length
        self.domain=sum(len(alphabet)**n for n in range(1,self.length+1))
        if self.domain>2**31:raise ValueError('Qualified total codeword-capacity bound exceeded')
        self.active=sorted({u for word in self.words for u in word});self.word_index={w:i for i,w in enumerate(self.words)};self.raw_index={r:i for i,r in enumerate(self.raws)}
        self.timeout_ms=timeout_ms;self.resource_limit=resource_limit;self.cut_attempts=0;self.pool_attempts=0;self.row_count=0;self.pool=[];self.tables={};self.compilation_complete=False;self.compile_reason=None;self.base_smt2=None;self.solver=None;self.checks=0;self.effective_domain=None;self.width=None;self.compile_location=None
        self.compile_phase='CAPACITY';self.partial_table_rows=0;building_table=False;pool=set();rows=set();self.capacity_impossible=self.domain<len(self.units);self.cardinality_impossible=len(self.raws)>len(self.words);self.closed_count=bool(self.raws) and len(self.raws)==len(self.words)
        if self.capacity_impossible or self.cardinality_impossible:
            self.compilation_complete=True;self.compilation_seconds=time.monotonic()-started;return
        def check_time():
            if time.monotonic()-started>=max_compile_seconds:raise _CompileCap('COMPILATION_TIME_CAP')
        try:
            self.compile_phase='POOL'
            for raw in self.raws:
                for start in range(len(raw)):
                    for size in range(1,min(self.length,len(raw)-start)+1):
                        if self.pool_attempts>=max_pool_attempts:raise _CompileCap('POOL_ATTEMPT_CAP')
                        self.pool_attempts+=1
                        if self.pool_attempts%256==0:check_time()
                        value=raw[start:start+size]
                        if value not in pool and len(pool)>=max_pool_values:raise _CompileCap('POOL_VALUE_CAP')
                        pool.add(value)
            self.pool=sorted(pool,key=lambda s:(len(s),s));self.pool_ids={s:i for i,s in enumerate(self.pool)};assert len(self.pool)<=self.domain
            self.effective_domain=len(self.pool)+len(self.units);self.width=max(1,(self.effective_domain-1).bit_length());self.sentinel_ids={u:len(self.pool)+i for i,u in enumerate(self.units)}
            for ri,raw in enumerate(self.raws):
                for wi,word in enumerate(self.words):
                    self.compile_phase='TABLES';check_time();self.compile_location=dict(raw_index=ri,word_index=wi);rows=set();building_table=True
                    if len(word)<=len(raw)<=len(word)*self.length:
                        for cuts in itertools.combinations(range(1,len(raw)),len(word)-1):
                            if self.cut_attempts>=max_cut_attempts:raise _CompileCap('CUT_ATTEMPT_CAP')
                            self.cut_attempts+=1
                            if self.cut_attempts%256==0:check_time()
                            edges=(0,)+cuts+(len(raw),);parts=[raw[a:b] for a,b in zip(edges,edges[1:])]
                            if any(not 1<=len(v)<=self.length for v in parts):continue
                            key={};valid=True
                            for u,v in zip(word,parts):
                                value=self.pool_ids[v]
                                if u in key and key[u]!=value:valid=False;break
                                key[u]=value
                            if not valid or len(set(key.values()))!=len(key):continue
                            signature=tuple(sorted(key.items()))
                            if signature not in rows and self.row_count+len(rows)>=max_rows:raise _CompileCap('TABLE_ROW_CAP')
                            rows.add(signature)
                    ordered=sorted(rows);self.tables[(wi,ri)]=ordered;self.row_count+=len(ordered);building_table=False
            self.compile_phase='FORMULA'
            z3=self.z3=_local_z3();self.solver=z3.SolverFor('QF_BV');self.solver.set(timeout=timeout_ms,rlimit=resource_limit,random_seed=0);self.variables={u:z3.BitVec('unit_'+str(u),self.width) for u in self.active}
            for u,v in self.variables.items():
                concrete=z3.ULT(v,z3.BitVecVal(len(self.pool),self.width))
                self.solver.add(concrete if self.closed_count else z3.Or(concrete,v==z3.BitVecVal(self.sentinel_ids[u],self.width)))
            if len(self.variables)>1:self.solver.add(z3.Distinct(*self.variables.values()))
            row_expressions={};self.pair_expressions={};assembled=0
            for (wi,ri),rows in self.tables.items():
                check_time();terms=[]
                for row in rows:
                    assembled+=1
                    if assembled%256==0:check_time()
                    if row not in row_expressions:row_expressions[row]=z3.And(*[self.variables[u]==z3.BitVecVal(value,self.width) for u,value in row])
                    terms.append(row_expressions[row])
                self.pair_expressions[(wi,ri)]=z3.Or(*terms)
            for ri in range(len(self.raws)):self.solver.add(z3.Or(*[self.pair_expressions[(wi,ri)] for wi in range(len(self.words))]))
            # A deterministic word has at most one distinct encoded image.
            # These constraints are implied, but improve propagation.
            for wi in range(len(self.words)):
                check_time();terms=[self.pair_expressions[(wi,ri)] for ri in range(len(self.raws))]
                if len(terms)>1:self.solver.add(z3.AtMost(*terms,1))
                if self.closed_count:self.solver.add(z3.Or(*terms))
            if self.closed_count:
                for ri in range(len(self.raws)):
                    check_time();terms=[self.pair_expressions[(wi,ri)] for wi in range(len(self.words))]
                    if len(terms)>1:self.solver.add(z3.AtMost(*terms,1))
            self.compile_phase='EXPORT';check_time();self.base_smt2=self.solver.to_smt2();check_time();self.compilation_complete=True;self.compile_location=None;self.compile_phase='COMPLETE'
        except _CompileCap as error:
            self.compile_reason=str(error);self.base_smt2=None
            if not self.pool:self.pool=sorted(pool,key=lambda s:(len(s),s))
            if building_table:self.partial_table_rows=len(rows)
        self.compilation_seconds=time.monotonic()-started

    def compilation(self):
        return dict(status='COMPLETE' if self.compilation_complete else 'CENSORED',reason=self.compile_reason,phase=self.compile_phase,location=self.compile_location,cut_attempts=self.cut_attempts,pool_attempts=self.pool_attempts,pool_values=len(self.pool),table_rows=self.row_count,partial_table_rows=self.partial_table_rows,completed_tables=len(self.tables),true_domain_size=self.domain,effective_domain_size=self.effective_domain,bit_width=self.width,seconds=self.compilation_seconds,capacity_impossible=self.capacity_impossible,cardinality_impossible=self.cardinality_impossible,closed_count_deduction=self.closed_count,representation="PRIVATE_UNASSIGNED_PARTIAL_EXISTENCE")

    def check(self,queries=()):
        if (not isinstance(queries,(list,tuple)) or len(queries)>128
                or any(not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple))
                       or tuple(q[0]) not in self.word_index or q[1] not in self.raw_index for q in queries)):
            raise ValueError('Queries must use existing words and raw types')
        self.checks+=1;started=time.monotonic();common=dict(solver_check_index=self.checks,timeout_ms=self.timeout_ms,resource_limit=self.resource_limit,compilation=self.compilation(),no_key_or_reading_uniqueness_claim=True)
        if self.capacity_impossible or self.cardinality_impossible:return dict(**common,status='IMPOSSIBLE',native_status='NOT_RUN_FINITE_CERTIFICATE',reason_unknown=None,witness=None,negative_certificate='COMMON_DOMAIN_CAPACITY' if self.capacity_impossible else 'MORE_RAW_TYPES_THAN_WORD_TYPES',seconds=0)
        if not self.compilation_complete:return dict(**common,status='UNKNOWN_CENSORED',native_status='NOT_RUN_COMPILATION_CENSORED',reason_unknown=self.compile_reason,witness=None,negative_certificate=None,seconds=0)
        z3=self.z3;self.solver.push()
        try:
            for word,raw in queries:self.solver.add(self.pair_expressions[(self.word_index[tuple(word)],self.raw_index[raw])])
            result=self.solver.check();native=str(result);witness=None;reason=None
            if result==z3.sat:
                model=self.solver.model();values={u:model.eval(v,model_completion=True).as_long() for u,v in self.variables.items()};assert len(set(values.values()))==len(values) and all(0<=v<self.effective_domain for v in values.values());key={u:self.pool[v] for u,v in values.items() if v<len(self.pool)};certain=[[i for i,w in enumerate(self.words) if set(w)<=set(key) and ''.join(key[u] for u in w)==raw] for raw in self.raws];assert all(certain);assert all(set(word)<=set(key) and ''.join(key[u] for u in word)==raw for word,raw in queries)
                witness=dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=[u for u in self.units if u not in key],full_completion_count=math.perm(self.domain-len(key),len(self.units)-len(key)),certain_lexical_witness_indices=certain,anonymous_active_units_omitted=[u for u,v in values.items() if v>=len(self.pool)],one_partial_existence_witness_not_literal_key_enumeration=True,unassigned_sentinels_are_not_actual_code_values=True);status='POSSIBLE'
            elif result==z3.unsat:status='IMPOSSIBLE'
            else:status='UNKNOWN_CENSORED';reason=self.solver.reason_unknown()
            statistics=self.solver.statistics();stats={name:statistics.get_key_value(name) for name in statistics.keys()}
            return dict(**common,status=status,native_status=native,reason_unknown=reason,witness=witness,negative_certificate='PARTIAL_SUPPORT_BV_UNSAT' if status=='IMPOSSIBLE' else None,statistics=stats,seconds=time.monotonic()-started)
        finally:self.solver.pop()
