"""Paid word prediction and five nonsupplied conditional-generation diagnostics."""
from math import fsum
import numpy as np
from tools import post_event_identity as model

METRICS=('UNFAMILIAR','EXACT_PAIR','DISTINCT_PAIR','ADJACENT_RECORD_EXACT','CONSECUTIVE_WORD_NEAR')
MARGINS=(.02,.002,.005,.002,.005)
CONTRASTS=(('POST_FRESH',2,1),('POST_POOL',2,0),('FRESH_POOL',1,0))

def moments(records,texts,stock,audit=False):
    assert len(records)==len(texts)
    base=model.old.base.moments(records,texts,stock,audit);slots=near=0
    for r,text in zip(records,texts):
        words=text.split(' ');assert list(map(len,words))==list(map(len,r['text'].split(' ')))
        slots+=len(words)-1
        if audit:
            for j in range(1,len(words)):
                a,b=words[j-1],words[j]
                if len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1:near+=1
        else:near+=sum(len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1 for a,b in zip(words,words[1:]))
    return base+[slots,near]

def rates(counted):
    assert len(counted)==10 and 0<=counted[9]<=counted[8]
    return model.old.base.rates(counted[:8])[1:]+[counted[9]/counted[8] if counted[8] else 0.]

def generation_assessment(book,audit=False):
    groups=sorted(book);support=dict(groups=len(groups),records=sum(r['records'] for r in book.values()),within_groups=sum(r['observed'][3]>0 for r in book.values()),adjacent_record_groups=sum(r['observed'][6]>0 for r in book.values()),consecutive_word_groups=sum(r['observed'][8]>0 for r in book.values()))
    support['passes']=support['groups']>=20 and support['records']>=200 and min(support[k] for k in ('within_groups','adjacent_record_groups','consecutive_word_groups'))>=20
    observed=[fsum(rates(book[g]['observed'])[k] for g in groups)/len(groups) for k in range(5)]
    generation={}
    for name in model.MODELS:
        assert all(len(book[g]['generation'][name])==19 for g in groups)
        cohorts=[]
        for d in range(19):
            rows=[rates(book[g]['generation'][name][d]['moments']) for g in groups]
            cohorts.append([fsum(r[k] for r in rows)/len(rows) for k in range(5)] if audit else np.array(rows).mean(axis=0).tolist())
        tests={}
        for k,(metric,margin) in enumerate(zip(METRICS,MARGINS)):
            values=[r[k] for r in cohorts];lo,hi=min(values),max(values);mean=fsum(values)/19
            tests[metric]=dict(actual=observed[k],mean=mean,range=[lo,hi],margin=margin,passes=bool(lo-1e-9<=observed[k]<=hi+1e-9 and abs(mean-observed[k])<=margin+1e-9))
        generation[name]=dict(tests=tests,joint=support['passes'] and all(t['passes'] for t in tests.values()),equal_group_cohort_rates=cohorts)
    return dict(support=support,generation=generation)

def assess(book,audit=False):
    forecasts={};records=sum(r['records'] for r in book.values())
    for pi,panel in enumerate(('FULL','UNFAMILIAR','FAMILIAR')):
        selected={g:[w for w in r['words'] if panel=='FULL' or bool(w['unfamiliar'])==(panel=='UNFAMILIAR')] for g,r in book.items()}
        selected={g:ws for g,ws in selected.items() if ws};support=dict(groups=len(selected),words=sum(map(len,selected.values())),records=records)
        support['passes']=support['groups']>=20 and (support['words']>=1000 and records>=200 if panel=='FULL' else support['words']>=150)
        tests={}
        for ci,(name,a,b) in enumerate(CONTRASTS):
            values={g:fsum(w['scores'][a]-w['scores'][b] for w in ws)/len(ws) for g,ws in selected.items()}
            seed=(2241100,2241200,2241300)[pi] if ci==0 else 2241400+100*pi+ci
            tests[name]=model.old.base.estimate(values,seed,.01 if panel=='FULL' else .02,audit) if support['passes'] else dict(status='UNASSESSABLE')
        t=tests['POST_FRESH'];noninferior=bool(support['passes'] and t['mean']>-.02+1e-9 and t['deletion'][0]>-.02+1e-9 and t['range'][0]>-.02+1e-9)
        forecasts[panel]=dict(support=support,tests=tests,noninferior_at_point02=noninferior)
    return dict(forecasts=forecasts,**generation_assessment(book,audit))

def verdict(cells):
    if len(cells)!=4 or not all(x['support']['passes'] and all(x['forecasts'][p]['support']['passes'] for p in ('FULL','UNFAMILIAR')) for x in cells.values()):return 'UNASSESSABLE_POST_EVENT_COMPARISON'
    predictive=all(x['forecasts']['FULL']['tests']['POST_FRESH']['status']=='POSITIVE' and x['forecasts']['UNFAMILIAR']['noninferior_at_point02'] for x in cells.values())
    joint=all(x['generation']['POST_EVENT_IDENTITY']['joint'] for x in cells.values())
    if predictive and joint:return 'POST_EVENT_PREDICTIVE_AND_JOINT'
    if predictive:return 'POST_EVENT_PREDICTIVE_ONLY'
    if joint:return 'POST_EVENT_JOINT_WITHOUT_PREDICTIVE_GAIN'
    return 'POST_EVENT_NOT_RETAINED_BOTH_FAIL'
