from collections import Counter
from math import log

import numpy as np
import pytest

from tools import internal_template_study as study
from src.statistics.factored_word_rows import FactoredPrior,compile_stock
from src.statistics.shared_vocabulary_reuse import MutationIndex
from src.statistics.template_identity import TemplateIndex


def fixture(audit=False):
    counts=Counter({'aaaab':2,'aabab':3,'abaab':1,'aaabb':2,'baabb':2,'bbaab':1})
    alphabet=('a','b','c',' ')
    prior=FactoredPrior([' '.join(w for w,n in counts.items() for _ in range(n))+' '],alphabet,audit)
    fit=dict(prior=prior,stock=frozenset(counts),compiled=compile_stock(counts,alphabet),
        light_index=MutationIndex(counts,alphabet,audit),vocabulary_offset=.4,return_offsets=[.7,-.3],
        substitution_weights=(.5,.25,.25),templates=TemplateIndex(counts,audit),alpha_fit={'alpha':.6})
    records=[dict(page='OWN1',locus='OWN1.1',text='aaaab aabab'),
             dict(page='OWN1',locus='OWN1.2',text='abaab abbab'),
             dict(page='OWN2',locus='OWN2.1',text='aaabb abbbb')]
    return records,fit


def test_actual_teacher_forecasts_reset_and_independent_baseline():
    records,fit=fixture()
    words=study.forecast(records,fit,False,lambda:None)
    assert len(words)==6
    assert max(words[0]['scores'][:3])-min(words[0]['scores'][:3])<1e-12
    assert abs(words[2]['scores'][0]-words[2]['scores'][1])<1e-12
    assert max(words[4]['scores'][:3])-min(words[4]['scores'][:3])<1e-12
    _,independent=fixture(True)
    other=study.forecast(records,independent,True,lambda:None)
    assert np.max(abs(np.array([w['scores'] for w in words])-np.array([w['scores'] for w in other])))<1e-11
    page=None;index=0
    for r in records:
        if r['page']!=page:
            rows,memory=study.new_history(independent,True);page=r['page']
        rows.reset_context();selected=r['text'].split(' ')
        for i,w in enumerate(selected):
            baseline=study.make_baseline(rows,memory,independent,len(w),True)
            assert abs(words[index]['scores'][3]-baseline.log_probability(w)/log(2))<1e-12
            rows.observe_word(w);memory.observe(w,i+1<len(selected));index+=1


def test_generation_uses_widths_and_page_only_with_exact_audit_replay():
    records,fit=fixture();_,independent=fixture(True)
    poisoned=[dict(r,text=' '.join('!'*len(w) for w in r['text'].split(' '))) for r in records]
    supplied=study.schedule(records)
    assert supplied==study.schedule(poisoned)
    for mode in study.MODELS[:3]:
        for seed in range(12):
            producer=study.draw(supplied,fit,mode,seed,False,lambda:None)
            auditor=study.draw(supplied,independent,mode,seed,True,lambda:None)
            assert producer==auditor
            assert [[len(w) for w in t.split(' ')] for t in producer]==[r['widths'] for r in supplied]
    with pytest.raises(AssertionError):
        study.draw([dict(supplied[0],text=records[0]['text'])],fit,'PAGE',1,False,lambda:None)
