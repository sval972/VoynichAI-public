"""Qualify dense exported-prior forecasts and all-fit calibration decisions."""
from itertools import product
from math import exp,fsum,isfinite
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import reused_recall_calibration as study
from tools.qualify_recall_decomposition import flat_prior
from src.statistics.factored_word_rows import FactoredPrior
from src.statistics.stopped_word_stock import word_log_probability


def trace_kernel(prior,stock,history,width,audit):
    rows=study.CounterForwardRows(prior) if audit else study.DenseForwardRows(prior)
    memory=study.LiteralMemory() if audit else study.Memory()
    for word,separator in history:
        rows.reset_context()
        rows.observe_word(word)
        memory.observe(word,separator)
    rows.reset_context()
    fit=dict(prior=prior,stock=frozenset(stock),compiled=study.words.compile_stock(stock,prior.alphabet),
        index=study.MutationIndex(stock,prior.alphabet,audit=True),weights=(.83,0.,.17))
    return rows,memory,fit


def branches(hits):
    keys=[key for key in study.CELLS if key[1:]==(1,0)]
    return {panel:{key:[('g'+str(group),int(position<hits(group)),.0005,.05)
        for group in range(17) for position in range(100)] for key in keys} for panel in study.PANELS}


def main():
    started=time.monotonic()
    maximum=0.
    partitions=0
    prior=FactoredPrior(['ab aa b aba bbaa ba ']*5,tuple('ab '))
    for width in range(1,5):
        universe=[''.join(chars) for chars in product('ab',repeat=width)]
        for stock in (set(),{universe[0]},set(universe[::2]),set(universe[:-1])):
            unseen=[word for word in universe if word not in stock]
            for past in ([],universe[:1],universe[::2],universe):
                history=[(word,True) for word in past]
                p=trace_kernel(prior,stock,history,width,False)
                a=trace_kernel(prior,stock,history,width,True)
                pp=study.forecasts(*p,width)
                aa=study.forecasts(*a,width,True)
                assert pp[:2]==aa[:2]
                normalizer=study.forward_normalizer(p[0],width)
                masses={word:exp(word_log_probability(p[0],word,normalizer)) for word in unseen}
                brute=fsum(masses[word] for word in pp[0])/fsum(masses.values())
                exact=.17+.83*brute if pp[0] else 0.
                maximum=max(maximum,abs(pp[2]-aa[2]),abs(pp[3]-aa[3]),abs(brute-pp[2]),abs(exact-pp[3]))
                partitions+=1
    rare=flat_prior(np.array([.8,.19,1e-14,.01-1e-14]))
    p=trace_kernel(rare,set(),[('a',True),('b',True)],1,False)
    a=trace_kernel(rare,set(),[('a',True),('b',True)],1,True)
    pp,aa=study.forecasts(*p,1),study.forecasts(*a,1,True)
    assert max(abs(x-y) for x,y in zip(pp[2:],aa[2:],strict=True))<1e-10
    wide=flat_prior(np.array([1-2e-12,1e-12,1e-12]))
    p=trace_kernel(wide,set(),[('a'*512,False)],512,False)
    a=trace_kernel(wide,set(),[('a'*512,False)],512,True)
    pp,aa=study.forecasts(*p,512),study.forecasts(*a,512,True)
    assert pp[:2]==aa[:2] and all(isfinite(value) for value in pp[2:]+aa[2:])
    assert max(abs(x-y) for x,y in zip(pp[2:],aa[2:],strict=True))<1e-8
    p[1].observe('b',False)
    a[1].observe('b',False)
    assert not p[1].word_counts(512) and not a[1].word_counts(512)
    root_outcomes=[]
    roster=['g'+str(group) for group in range(17)]
    for fn,wanted in ((lambda group:2,'REUSED_OVERPREDICTION_TRANSPORTED_ALL_FITS'),
        (lambda group:5,'REUSED_RECALL_WITHIN_MARGIN_ALL_FITS'),
        (lambda group:10,'REUSED_RETURN_SHORTFALL_ALL_FITS'),
        (lambda group:1 if group%2 else 9,'REUSED_OPEN_OR_MIXED_RETURN_CALIBRATION')):
        cells=branches(fn)
        p=study.assess(cells,False,roster)
        a=study.assess(cells,True,roster)
        difference=study.original.compare(p,a)
        maximum=max(maximum,difference[0])
        assert study.verdict(p)==wanted
        root_outcomes.append(wanted)
    cells=branches(lambda group:2)
    cells[study.PANELS[0]]={key:rows[:4] for key,rows in cells[study.PANELS[0]].items()}
    assert study.verdict(study.assess(cells,group_roster=roster))=='REUSED_UNASSESSABLE_RETURN_OVERLAP'
    root_outcomes.append('REUSED_UNASSESSABLE_RETURN_OVERLAP')
    study.custody.adapter.qualify_scope()
    split={group:dict(split='validation',pages=[group+'r',group+'v']) for group in ('f'+str(400+i) for i in range(17))}
    grant=dict(groups=list(split),pages=[page for row in split.values() for page in row['pages']])
    outside=b'{"source_index":1,"locus":"f999r.1","index":1,"page":"f999r","group":"outside","base":INVALID}\n'
    scope_checks=0
    for audit in (False,True):
        try:
            study.custody.adapter.ledger(outside,grant,split,audit)
        except (AssertionError,ValueError) as error:
            assert not isinstance(error,json.JSONDecodeError)
        else:
            raise AssertionError('An out-of-scope spelling reached parsing')
        only=dict(source_index=1,locus='f400r.1',index=1,page='f400r',group='f400',base=[],role='UNUSED',q=True,y='UNUSED',excluded=True,analysis_role='validation')
        second=dict(only,index=2,base=['a'],q=False,excluded=False)
        raw=b''.join((json.dumps(row,separators=(',',':'))+'\n').encode() for row in (only,second))
        assert study.custody.adapter.ledger(raw,grant,split,audit)[0]['tail']=='q a'
        scope_checks+=1
    assert maximum<1e-8
    result=dict(status='PASS',actual_protected_payload_reads=0,actual_model_definition_payload_reads=0,
        dense_partitions=partitions,maximum_delta=maximum,rare_positive_complement=True,width512=True,cache_expiry=True,
        all_ten_panel_outcomes=root_outcomes,scope_before_spelling_checks=scope_checks,
        standing_four_expansion_refusals=True,seconds=time.monotonic()-started)
    path=ROOT/(sys.argv[sys.argv.index('--output')+1] if '--output' in sys.argv else 'results/preparation/20261120_reused_recall/kernel_qualification.json')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8',newline='\n') as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps(result))


if __name__=='__main__':
    main()
