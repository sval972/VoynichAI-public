"""Finite actual-kernel planted challenge, with direct joint-density reference."""
from itertools import product
from math import exp,fsum,log,log2
from pathlib import Path
import json,sys,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))


def evaluate():
    from src.statistics.factored_word_rows import FactoredPrior,compile_stock
    from src.statistics.productive_profile_state import productive_prior,ProfileSchedules,lse
    from src.statistics.shared_vocabulary_reuse import MutationIndex
    from tools import productive_profile_study as study
    selected=[['aa aa ']*200,['bb bb ']*200];pooled=FactoredPrior(selected[0]+selected[1],tuple('ab '))
    profiles=[productive_prior(pooled,x) for x in selected];stock=frozenset(('aa','bb'))
    fit=dict(prior=pooled,profiles=profiles,mixture_prior=[.4,.6],stock=stock,
             compiled=compile_stock(stock,tuple('ab ')),light_index=MutationIndex(stock,tuple('ab ')),
             vocabulary_offset=.4,return_offsets=[.7,-.3],substitution_weights=[.5,.25,.25])
    strings=[''.join(s) for s in product('ab',repeat=2)];laws={m:{} for m in study.MODELS[:3]}
    maximum=0.;unfamiliar_mass=0.
    for seq in product(strings,repeat=4):
        rows,memory=study.histories(fit,False);states=ProfileSchedules(fit['mixture_prior']);sums=[0.,0.,0.];logs=[]
        for j,word in enumerate(seq):
            if j%2==0:
                for row in rows:row.reset_context()
                states.begin_record()
            components=[study.reused.make_baseline(row,memory,fit,2,False) for row in rows]
            values=[float(x.log_probability(word)) for x in components];logs.append(values)
            sums=[x+y for x,y in zip(sums,states.observe(values))]
            for row in rows:row.observe_word(word)
            memory.observe(word,j%2==0)
        for mi,(mode,size) in enumerate((('WORD_RESET',1),('RECORD',2),('PAGE',4))):
            direct=fsum(lse([log(fit['mixture_prior'][z])+fsum(logs[j][z] for j in range(k,k+size)) for z in (0,1)])
                        for k in range(0,4,size))
            maximum=max(maximum,abs(direct-sums[mi]));assert abs(direct-sums[mi])<1e-12
            laws[mode][seq]=exp(direct)
        unfamiliar_mass+=laws['PAGE'][seq]*sum(w not in stock for w in seq)/4
    errors={m:abs(fsum(values.values())-1) for m,values in laws.items()};assert max(errors.values())<1e-12
    page_gain=fsum(p*log2(p/laws['RECORD'][seq])/4 for seq,p in laws['PAGE'].items())
    record_gain=fsum(p*log2(laws['PAGE'][seq]/p)/4 for seq,p in laws['RECORD'].items())
    assert page_gain>.02 and record_gain<-.02 and unfamiliar_mass>0
    return dict(status='PASS',actual_H_FRESH_sequences=256,words_per_sequence=4,records_per_sequence=2,
                normalization_errors=errors,maximum_direct_filter_error=maximum,
                expected_PAGE_minus_RECORD_bits_per_word_under_PAGE=page_gain,
                expected_PAGE_minus_RECORD_bits_per_word_under_RECORD=record_gain,
                PAGE_expected_unfamiliar_fraction=unfamiliar_mass,
                limitation='Expected finite-law separation, not a native or finite-group power guarantee')


if __name__=='__main__':
    started=time.perf_counter();result=evaluate();result['seconds']=time.perf_counter()-started
    with (R/'results/preparation/20261121_profile_hurdle/planted_actual_kernel_receipt.json').open('x') as f:json.dump(result,f,indent=2)
    print(json.dumps(result))
