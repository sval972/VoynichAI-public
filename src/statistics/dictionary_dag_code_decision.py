"""Positive OR-group encoder feasibility via dictionary-DAG product formulas.

Independent formulation from lazy assignment search; pinned Z3 core and E588
private-unassigned existence semantics are reused explicitly. No global UD.
"""
from pathlib import Path
import math,sys,time
from src.statistics.finite_dictionary_dag import compile_dictionary

class _CompileCap(Exception):pass

def _local_z3():
    target=Path(__file__).resolve().parents[2]/'environments/E582_z3_5_1_0/site-packages'
    if str(target) not in sys.path:sys.path.insert(0,str(target))
    import z3
    if not Path(z3.__file__).resolve().is_relative_to(target.resolve()) or z3.get_version_string()!='5.1.0':raise ValueError('Pinned project-local Z3 5.1.0 required')
    return z3

class DictionaryDAGModel:
    def __init__(self,plaintext_words,observed_option_groups,unit_inventory,atom_alphabet,
                 max_codeword_length=2,timeout_ms=500,resource_limit=1000000,
                 max_compile_seconds=15,max_product_states=250000,max_trie_nodes=100000):
        start=time.monotonic()
        if not isinstance(unit_inventory,(list,tuple)) or not unit_inventory or len(unit_inventory)>64 or len(set(unit_inventory))!=len(unit_inventory) or any(type(u) is not int or u<0 for u in unit_inventory):raise ValueError('Distinct bounded nonnegative unit inventory required')
        if not isinstance(atom_alphabet,(list,tuple)) or not atom_alphabet or len(atom_alphabet)>4096 or len(set(atom_alphabet))!=len(atom_alphabet) or any(type(c) is not str or len(c)!=1 or 0xd800<=ord(c)<=0xdfff for c in atom_alphabet):raise ValueError('Distinct scalar alphabet required')
        if type(max_codeword_length) is not int or not 1<=max_codeword_length<=8 or type(timeout_ms) is not int or not 1<=timeout_ms<=60000 or any(type(n) is not int or n<1 for n in [resource_limit,max_product_states,max_trie_nodes]) or type(max_compile_seconds) not in [int,float] or not math.isfinite(max_compile_seconds) or not 0<max_compile_seconds<=600:raise ValueError('Positive bounded controls required')
        units=set(unit_inventory);alphabet=set(atom_alphabet)
        if not isinstance(plaintext_words,(list,tuple)) or len(plaintext_words)>4096 or any(not isinstance(w,(list,tuple)) or not w or len(w)>128 or any(type(u) is not int or u not in units for u in w) for w in plaintext_words):raise ValueError('Bounded supplied unit words required')
        if not isinstance(observed_option_groups,(list,tuple)) or len(observed_option_groups)>128 or any(not isinstance(g,(list,tuple)) or not g or len(g)>1024 or any(type(raw) is not str or not raw or len(raw)>128 or not set(raw)<=alphabet for raw in g) for g in observed_option_groups) or sum(map(len,observed_option_groups))>4096:raise ValueError('Bounded nonempty raw alternative groups required')
        self.units=list(unit_inventory);self.words=sorted(set(map(tuple,plaintext_words)));self.word_index={w:i for i,w in enumerate(self.words)};self.groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in observed_option_groups];self.raws={r for g in self.groups for r in g};self.length=max_codeword_length;self.domain=sum(len(alphabet)**n for n in range(1,self.length+1))
        if self.domain>2**31:raise ValueError('Qualified original codeword domain <=2^31 required')
        self.timeout_ms=timeout_ms;self.resource_limit=resource_limit;self.max_compile_seconds=max_compile_seconds;self.max_product_states=max_product_states;self.max_trie_nodes=max_trie_nodes;self.deadline=start+max_compile_seconds;self.compilation_complete=False;self.compile_reason=None;self.pool=[];self.pool_ids={};self.graphs={};self.cache={};self.variables={};self.solver=None;self.checks=0;self.width=None;self.capacity_impossible=self.domain<len(self.units);self.singleton_impossible=len({g[0] for g in self.groups if len(g)==1})>len(self.words)
        if self.capacity_impossible or self.singleton_impossible:self.compilation_complete=True;self.compilation_seconds=time.monotonic()-start;return
        try:
            pool=set()
            for raw in sorted(self.raws):
                self._time()
                for offset in range(len(raw)):
                    for n in range(1,min(self.length,len(raw)-offset)+1):pool.add(raw[offset:offset+n])
            self.pool=sorted(pool,key=lambda value:(len(value),value));self.pool_ids={value:i for i,value in enumerate(self.pool)};assert len(self.pool)<=self.domain;self.width=max(1,(len(self.pool)+len(self.units)-1).bit_length());z3=self.z3=_local_z3();self._time();self.variables={u:z3.BitVec('dictionary_code_'+str(i),self.width) for i,u in enumerate(self.units)};self.solver=z3.SolverFor('QF_BV');self.solver.set(timeout=timeout_ms,rlimit=resource_limit,random_seed=0)
            for i,u in enumerate(self.units):
                v=self.variables[u];self.solver.add(z3.Or(z3.ULT(v,z3.BitVecVal(len(self.pool),self.width)),v==z3.BitVecVal(len(self.pool)+i,self.width)))
            if len(self.units)>1:self.solver.add(z3.Distinct(*self.variables.values()))
            graph=compile_dictionary([list(w) for w in self.words],max_trie_nodes)
            if graph['status']!='COMPLETE':raise _CompileCap('DICTIONARY_TRIE_NODE_CAP')
            self.graphs[('DICTIONARY',)]=graph
            for group in self.groups:
                self._time();self.solver.add(z3.Or(*[self._accept(('DICTIONARY',),graph['root'],raw) for raw in group]))
            self._time();self.compilation_complete=True
        except _CompileCap as error:self.compile_reason=str(error)
        self.compilation_seconds=time.monotonic()-start

    def _time(self):
        if time.monotonic()>=self.deadline:raise _CompileCap('COMPILATION_TIME_CAP')

    def _accept(self,language,state,suffix):
        key=(language,state,suffix)
        if key in self.cache:return self.cache[key]
        self._time()
        if len(self.cache)>=self.max_product_states:raise _CompileCap('PRODUCT_STATE_CAP')
        graph=self.graphs[language];node=graph['nodes'][state];z3=self.z3
        if not suffix:expression=z3.BoolVal(node['terminal'])
        elif node['min_remaining_units'] is None or not node['min_remaining_units']<=len(suffix)<=self.length*node['max_remaining_units']:expression=z3.BoolVal(False)
        else:
            terms=[]
            for unit,child in node['edges']:
                for n in range(1,min(self.length,len(suffix))+1):
                    tail=self._accept(language,child,suffix[n:])
                    if z3.is_false(tail):continue
                    value=self.pool_ids[suffix[:n]];equal=self.variables[unit]==z3.BitVecVal(value,self.width);terms.append(equal if z3.is_true(tail) else z3.And(equal,tail))
            expression=z3.Or(*terms)
        self.cache[key]=expression
        if len(self.cache)>self.max_product_states:raise _CompileCap('PRODUCT_STATE_CAP')
        return expression

    def compilation(self):
        graph=self.graphs.get(('DICTIONARY',));return dict(status='COMPLETE' if self.compilation_complete else 'CENSORED',reason=self.compile_reason,seconds=self.compilation_seconds,true_domain_size=self.domain,pool_values=len(self.pool),private_unassigned_units=len(self.units),bit_width=self.width,dictionary_trie_nodes=graph['trie_nodes'] if graph else None,dictionary_shared_states=len(graph['nodes']) if graph else None,product_states=len(self.cache),capacity_impossible=self.capacity_impossible,singleton_cardinality_impossible=self.singleton_impossible,representation='FINITE_DICTIONARY_DAG_POSITIVE_OPTION_PRODUCT')

    def check(self,queries=()):
        if not isinstance(queries,(list,tuple)) or len(queries)>128 or any(not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple)) or any(type(u) is not int for u in q[0]) or tuple(q[0]) not in self.word_index or type(q[1]) is not str or q[1] not in self.raws for q in queries):raise ValueError('Queries must use existing literal words and option raws')
        self.checks+=1;started=time.monotonic();base=dict(solver_check_index=self.checks,timeout_ms=self.timeout_ms,resource_limit=self.resource_limit,no_key_reading_probability_or_global_UD_claim=True)
        def finish(status,native,reason=None,witness=None,certificate=None):return dict(**base,status=status,native_status=native,reason_unknown=reason,witness=witness,negative_certificate=certificate,compilation=self.compilation(),seconds=time.monotonic()-started)
        if self.capacity_impossible or self.singleton_impossible:return finish('IMPOSSIBLE','NOT_RUN_NECESSARY_CERTIFICATE',certificate='COMMON_DOMAIN_CAPACITY' if self.capacity_impossible else 'DISTINCT_SINGLETON_RAWS_EXCEED_DICTIONARY')
        if not self.compilation_complete:return finish('UNKNOWN_CENSORED','NOT_RUN_COMPILATION_CENSORED',self.compile_reason)
        z3=self.z3;self.deadline=time.monotonic()+self.max_compile_seconds;expressions=[]
        try:
            for word,raw in queries:
                language=('WORD',tuple(word))
                if language not in self.graphs:
                    graph=compile_dictionary([list(word)],self.max_trie_nodes)
                    if graph['status']!='COMPLETE':raise _CompileCap('QUERY_TRIE_NODE_CAP')
                    self.graphs[language]=graph
                expressions.append(self._accept(language,self.graphs[language]['root'],raw))
        except _CompileCap as error:return finish('UNKNOWN_CENSORED','NOT_RUN_QUERY_COMPILATION_CENSORED',str(error))
        self.solver.push()
        try:
            if expressions:self.solver.add(*expressions)
            answer=self.solver.check()
            if answer==z3.unsat:return finish('IMPOSSIBLE','unsat',certificate='DICTIONARY_DAG_BV_UNSAT')
            if answer!=z3.sat:return finish('UNKNOWN_CENSORED',str(answer),self.solver.reason_unknown())
            model=self.solver.model();values={u:model.eval(v,model_completion=True).as_long() for u,v in self.variables.items()};assert len(set(values.values()))==len(values);assert all(value<len(self.pool) or value==len(self.pool)+i for i,(u,value) in enumerate(values.items()));concrete={u:self.pool[value] for u,value in values.items() if value<len(self.pool)};needed=set(u for word,raw in queries for u in word)
            for group in self.groups:
                possible=[word for word in self.words if set(word)<=set(concrete) and ''.join(concrete[u] for u in word) in group];assert possible;needed.update(possible[0])
            key={u:concrete[u] for u in sorted(needed)};assert all(set(word)<=set(key) and ''.join(key[u] for u in word)==raw for word,raw in queries);certain=[[[option,i] for option,raw in enumerate(group) for i,word in enumerate(self.words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for group in self.groups];assert all(certain);witness=dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=[u for u in self.units if u not in key],full_completion_count=math.perm(self.domain-len(key),len(self.units)-len(key)),certain_option_lexical_witness_indices=certain,incidental_model_bindings_removed=True,private_sentinels_are_not_literal_codewords=True,one_partial_existence_witness_not_reading_domains=True);return finish('POSSIBLE','sat',witness=witness)
        finally:self.solver.pop()
