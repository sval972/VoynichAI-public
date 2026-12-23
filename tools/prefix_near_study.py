"""Observed-prefix calibration of unchanged full word laws; no source I/O."""
from collections import Counter
from math import comb,exp,fsum,log
import numpy as np
from tools import profile_cell_study as cells
from tools import productive_profile_study as old
from src.statistics.productive_profile_state import ProfileSchedules

MODELS=old.MODELS
METRICS=('NEAR','EXACT','ADJACENT_EXACT','UNFAMILIAR')
MARGINS=(.002,.002,.002,.02)

def neighbors(word,letters):
    for position,original in enumerate(word):
        for char in letters:
            if char!=original:yield word[:position]+char+word[position+1:]

def component_expectations(laws,donors,previous,width,letters,audit=False):
    """Target spelling is deliberately absent from this interface."""
    assert all(len(w)==width and n>0 for w,n in donors.items())
    assert all(len(w)==width and n>0 for w,n in previous.items())
    result=[];query_count=0
    if not audit:
        coefficients=Counter()
        for donor,n in donors.items():
            for word in neighbors(donor,letters):coefficients[word]+=n
        candidates=sorted(set(coefficients)|set(donors)|set(previous))
        query_count=len(candidates)*len(laws)
        for law in laws:
            probabilities={w:exp(law.log_probability(w)) for w in candidates}
            result.append([fsum(n*probabilities[w] for w,n in coefficients.items()),
                fsum(n*probabilities[w] for w,n in donors.items()),
                fsum(n*probabilities[w] for w,n in previous.items()),
                law.kernel.fresh.adjusted(law.vocabulary_offset)[0]])
    else:
        # Separate donor sums preserve multiplicity without a weighted union.
        for law in laws:
            near=[]
            for donor,n in sorted(donors.items()):
                mass=[]
                for position in range(width):
                    for char in reversed(letters):
                        if char!=donor[position]:
                            mass.append(exp(law.log_probability(donor[:position]+char+donor[position+1:])))
                near.append(n*fsum(mass));query_count+=len(mass)
            result.append([fsum(near),fsum(n*exp(law.log_probability(w)) for w,n in sorted(donors.items())),
                fsum(n*exp(law.log_probability(w)) for w,n in sorted(previous.items())),
                law.kernel.fresh.adjusted(law.vocabulary_offset)[0]])
            query_count+=len(donors)+len(previous)
    out=np.array(result,dtype=float)
    assert out.shape==(len(laws),4) and np.all(np.isfinite(out)) and np.min(out)>=0
    for i in (0,1):assert np.max(out[:,i],initial=0)<=sum(donors.values())+1e-8
    assert np.max(out[:,2],initial=0)<=sum(previous.values())+1e-8
    assert np.max(out[:,3],initial=0)<=1+1e-8
    return out,query_count

def forecast(records,fit,audit,budget):
    page=None;ledger=[];previous=[];denominators=[0,0,0,0];queries=0
    letters=tuple(fit['prior'].alphabet[:-1])
    for r in records:
        if r['page']!=page:
            rows,memory=old.histories(fit,audit,True);states=ProfileSchedules(fit['mixture_prior'],audit)
            page=r['page'];previous=[]
        for row in rows:row.reset_context()
        states.begin_record();words=r['text'].split(' ');prefix=[]
        denominators[0]+=comb(len(words),2);denominators[1]+=comb(len(words),2)
        denominators[2]+=len(words)*len(previous);denominators[3]+=len(words)
        for j,word in enumerate(words):
            width=len(word);laws=[old.reused.make_baseline(row,memory,fit,width,audit) for row in rows]
            donors=Counter(w for w in prefix if len(w)==width)
            adjacent=Counter(w for w in previous if len(w)==width)
            components,n=component_expectations(laws,donors,adjacent,width,letters,audit);queries+=n
            states.states['WORD_RESET'].reset()
            weights=np.array([[exp(x) for x in cells.state_log_weights(states.states[m],audit)] for m in MODELS[:3]])
            expected=np.vstack((weights@components[:2],components[2]))
            # Read target spelling only AFTER the target-blind expectation.
            if audit:
                observed=[sum(len(d)==width and sum(a!=b for a,b in zip(d,word))==1 for d in prefix),
                    sum(d==word for d in prefix),sum(d==word for d in previous),int(word not in fit['stock'])]
            else:
                observed=[sum(n for d,n in donors.items() if sum(a!=b for a,b in zip(d,word))==1),donors[word],adjacent[word],int(word not in fit['stock'])]
            logs=[float(law.log_probability(word)) for law in laws]
            scores=states.observe(logs[:2])+logs[2:]
            ledger.append(dict(locus=r['locus'],position=j,width=width,unfamiliar=bool(observed[3]),
                observed=observed,component_expectations=components.tolist(),expected=expected.tolist(),scores=[x/log(2) for x in scores]))
            for row in rows:row.observe_word(word)
            memory.observe(word,j+1<len(words));prefix.append(word);budget()
        previous=words
    return ledger,denominators,queries

def assess(book,vi,audit=False):
    support=dict(groups=len(book),records=sum(r['records'] for r in book.values()),
        observed_near_pairs=sum(sum(w['observed'][0] for w in r['words']) for r in book.values()),
        same_width_groups=sum(r['same_width_pairs']>0 for r in book.values()))
    support['passes']=support['groups']>=20 and support['records']>=200 and support['observed_near_pairs']>=50 and support['same_width_groups']>=20
    tests={}
    for mi,m in enumerate(MODELS):
        tests[m]={}
        for ki,k in enumerate(METRICS):
            values={g:(fsum(w['observed'][ki]-w['expected'][mi][ki] for w in r['words'])/r['denominators'][ki]
                if r['denominators'][ki]>0 else 0.) for g,r in book.items()}
            seed=2237100+100000*vi if mi==0 and ki==0 else 2237200+100000*vi+10*ki+mi
            result=old.base.estimate(values,seed,MARGINS[ki],audit) if support['passes'] and len(values)>=20 else dict(status='UNASSESSABLE')
            result['groups_with_positive_denominator']=sum(r['denominators'][ki]>0 for r in book.values())
            tests[m][k]=result
    return dict(support=support,tests=tests)

def verdict(views):
    if len(views)!=2 or not all(x['assessment']['support']['passes'] for x in views.values()):return 'UNASSESSABLE_OBSERVED_PREFIX_NEAR'
    statuses=[x['assessment']['tests']['WORD_RESET']['NEAR']['status'] for x in views.values()]
    for status,name in (('POSITIVE','OBSERVED_PREFIX_NEAR_SHORTFALL'),('NEGATIVE','OBSERVED_PREFIX_NEAR_OVERPREDICTION'),('EQUIVALENT','OBSERVED_PREFIX_NEAR_WITHIN_PRACTICAL_BAND')):
        if statuses==[status,status]:return name
    return 'OPEN_OR_MIXED_OBSERVED_PREFIX_NEAR'

def parent(frames):
    return dict(source_role='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE',protected_access=False,
        original_parameters_changed=False,raw_frames_preserved=True,original_MS_first_words_omitted=True,
        supplied_individual_widths_counts_layout_page=True,views={v:dict(frames=rs) for v,rs in frames.items()})

def evaluate(archive,packet,split,folds,audit,owned,budget,checkpoint):
    assert archive['source_role']=='DERIVED_TRAIN_PROFILE_CELL_ATTRIBUTION' and archive['protected_access'] is False
    assert archive['original_parameters_changed'] is False and archive['raw_frames_preserved'] is True
    frames,fits=cells.rebuild(cells.parent_from_output(archive),packet,split,folds,owned,audit,budget)
    views={};maximum=0.;totalqueries=0
    for vi,v in enumerate(old.VIEWS):
        book={}
        for g in sorted({r['group'] for r in frames[v]}):
            records=[r for r in frames[v] if r['group']==g];fit=fits[v][folds[g]]
            words,denominators,queries=forecast(records,fit,audit,budget);totalqueries+=queries
            previous=archive['views'][v]['book'][g]['words']
            assert len(words)==len(previous)
            for w,p in zip(words,previous):
                assert (w['locus'],w['position'],w['width'],w['unfamiliar'])==(p['locus'],p['position'],p['width'],p['unfamiliar'])
                maximum=max(maximum,max(abs(x-y) for x,y in zip(w['scores'],p['scores']['FULL'])))
                assert maximum<1e-8
            observed=old.base.moments(records,[r['text'] for r in records],fit['stock'],audit)
            counted=old.pairs.pair_counts([r['text'] for r in records],fit['stock'],audit)
            assert sum(w['observed'][0] for w in words)==counted['near_pairs']
            assert denominators[0]==counted['all_pairs']
            assert denominators==[observed[3],observed[3],observed[6],observed[1]]
            assert [sum(w['observed'][k] for w in words) for k in range(4)]==[observed[5],observed[4],observed[7],observed[2]]
            book[g]=dict(words=words,records=len(records),denominators=denominators,same_width_pairs=counted['same_width_pairs'],
                observed=observed,original_cell_words=previous)
            checkpoint(dict(stage='GROUP_COMPLETE',view=v,group=g,words=len(words),candidate_density_queries=queries))
        views[v]=dict(frames=frames[v],book=book,assessment=assess(book,vi,audit))
    return dict(source_role='DERIVED_TRAIN_OBSERVED_PREFIX_NEAR',protected_access=False,original_parameters_changed=False,
        raw_frames_preserved=True,original_MS_first_words_omitted=True,supplied_individual_widths_counts_layout_page=True,
        actual_target_characters_used_in_expectation=False,all_histories_actual_observed_prefix=True,new_generation=False,
        original_full_score_maximum_delta=maximum,candidate_density_queries=totalqueries,views=views,outcome=verdict(views))
