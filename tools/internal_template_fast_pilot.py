"""Invented balanced-cell timing, retaining original always-positive comparator."""
from pathlib import Path
from random import Random
from collections import Counter
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from src.statistics.return_hurdle import HurdleKernel
from src.statistics.hurdle_edge_cells import hurdle_cell_log_mass
from src.statistics.hurdle_edge_cells_fast import fast_hurdle_cell_log_mass


def main():
    started=time.perf_counter();rng=Random(2234002);results={}
    alphabet=tuple('abcdefghijklmnopqrstuvwxyz ')
    for shape in ('VARIED_EDGES','SHARED_EDGES'):
        def word():
            return ('x'+''.join(rng.choice('abcdefghi') for _ in range(4))+'z'
                    if shape=='SHARED_EDGES' else ''.join(rng.choice(alphabet[:-1]) for _ in range(6)))
        stock=set()
        while len(stock)<500:stock.add(word())
        prior=FactoredPrior([' '.join(sorted(stock))+' '],alphabet)
        rows,memory=FactoredWordRows(prior),Memory()
        compiled,index=compile_stock(stock,alphabet),MutationIndex(stock,alphabet)
        query=[];used=set()
        for i in range(200):
            if i%4==0:w=sorted(stock)[i]
            elif i%4==1:
                w=word()
                while w in stock or w in used:w=word()
            else:w=query[i-2]
            query.append(w);used.add(w)
        times=Counter();census=Counter();counters=Counter();maximum=0.
        for w in query:
            assert time.perf_counter()-started<120,'120-second pilot ceiling'
            fresh=FactoredVocabularyKernel(rows,compiled,len(w))
            kernel=ReuseKernel(fresh,memory,index,include_substitutions=False)
            law=HurdleKernel(kernel,.4,(.7,-.3),(.5,.25,.25))
            law.log_probability(w)  # Warm common baseline work for all three paths.
            values=[]
            for name,call in (('POSITIVE',lambda:hurdle_cell_log_mass(law,w)),
                              ('FAST_BACKWARD',lambda:fast_hurdle_cell_log_mass(law,w,False,counters)),
                              ('AUDIT_FORWARD',lambda:fast_hurdle_cell_log_mass(law,w,True,counters))):
                before=time.perf_counter();values.append(call());times[name]+=time.perf_counter()-before
            maximum=max(maximum,max(values)-min(values))
            assert max(values)-min(values)<1e-9
            u=int(w not in stock);census[str((u,w in law.parts(u)[0]))]+=1
            rows.observe_word(w);memory.observe(w,True)
        assert sorted(census.values())==[50,50,50,50]
        results[shape]=dict(queries=200,warmed_common_baseline=True,seconds=dict(times),
            class_seen_census=dict(census),maximum_log_mass_delta=maximum,counters=dict(counters))
        print(shape,json.dumps(results[shape]),flush=True)
    out=ROOT/'results/preparation/20261121_internal_template/edge_fast_pilot.json'
    with out.open('x',encoding='utf8') as f:
        json.dump(dict(status='PASS',native_source_file_admissions=0,invented_only=True,
            pilot_cases=results,seconds=time.perf_counter()-started,
            original_pilot_and_helper_preserved=True,not_full_pipeline_cost_certificate=True),f,indent=2);f.write('\n')


if __name__=='__main__':main()
