"""Same exact dictionary product, with literal constants and equality sharing.

Separate derivative; never modifies E604/E606 qualified source or old outcomes.
"""
import time
from src.statistics.dictionary_dag_code_decision import DictionaryDAGModel,_CompileCap
from src.statistics.unique_dictionary_dag_decision import UniqueDictionaryDAGModel

class CompactDictionaryDAGModel(DictionaryDAGModel):
    def __init__(self,**spec):
        self._compact_false=None;self._compact_true=None;self._compact_equalities={};self._compact_literals={};super().__init__(**spec)

    def _accept(self,language,state,suffix):
        key=(language,state,suffix)
        if key in self.cache:return self.cache[key]
        self._time()
        if len(self.cache)>=self.max_product_states:raise _CompileCap('PRODUCT_STATE_CAP')
        z3=self.z3
        if self._compact_false is None:self._compact_false=z3.BoolVal(False);self._compact_true=z3.BoolVal(True)
        node=self.graphs[language]['nodes'][state]
        if not suffix:expression=self._compact_true if node['terminal'] else self._compact_false
        elif node['min_remaining_units'] is None or not node['min_remaining_units']<=len(suffix)<=self.length*node['max_remaining_units']:expression=self._compact_false
        else:
            terms=[]
            for unit,child in node['edges']:
                for n in range(1,min(self.length,len(suffix))+1):
                    tail=self._accept(language,child,suffix[n:])
                    if tail is self._compact_false:continue
                    value=self.pool_ids[suffix[:n]];pair=(unit,value)
                    if pair not in self._compact_equalities:
                        if value not in self._compact_literals:self._compact_literals[value]=z3.BitVecVal(value,self.width)
                        self._compact_equalities[pair]=self.variables[unit]==self._compact_literals[value]
                    equal=self._compact_equalities[pair];terms.append(equal if tail is self._compact_true else z3.And(equal,tail))
            expression=self._compact_false if not terms else terms[0] if len(terms)==1 else z3.Or(*terms)
        self.cache[key]=expression
        if len(self.cache)>self.max_product_states:raise _CompileCap('PRODUCT_STATE_CAP')
        return expression

    def compilation(self):return {**super().compilation(),'representation':'COMPACT_FINITE_DICTIONARY_DAG_POSITIVE_OPTION_PRODUCT','shared_literal_equalities':len(self._compact_equalities),'shared_bitvector_literals':len(self._compact_literals),'literal_zero_and_singleton_disjunctions':True}

class CompactUniqueDictionaryDAGModel(UniqueDictionaryDAGModel):
    def __init__(self,**spec):
        if spec.get('max_codeword_length',2) not in [1,2]:raise ValueError('Length1/2 formal UD only')
        observed={c for g in spec['observed_option_groups'] for raw in g for c in raw};self.fresh=sorted(set(spec['atom_alphabet'])-observed)
        if len(self.fresh)<len(spec['unit_inventory']):raise ValueError('Qualified fresh-atom completion capacity required; not a negative answer')
        self.base=CompactDictionaryDAGModel(**spec);self.ud_complete=True;self.ud_reason=None;started=time.monotonic();self.ud_seconds=0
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
