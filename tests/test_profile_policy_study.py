from collections import Counter
from copy import deepcopy
from fractions import Fraction
from math import fsum
import pytest
from tools import profile_policy_study as s

def test_every_finite_convex_policy_stays_below_preword_maximum():
    laws=((Fraction(1,10),Fraction(9,10)),(Fraction(3,5),Fraction(2,5)),(Fraction(1,2),Fraction(1,2)))
    assert all(sum(p)==1 for p in laws)
    for word in (0,1):
        values=[p[word] for p in laws];raw,guard=s.ceiling([float(x) for x in values],1)
        for a in range(21):
            for b in range(21-a):
                weights=(Fraction(a,20),Fraction(b,20),Fraction(20-a-b,20))
                assert sum(w*x for w,x in zip(weights,values))<=max(values)
                assert float(sum(w*x for w,x in zip(weights,values)))<=guard
        assert raw==float(max(values))
    # Different prefix selectors can beat every fixed component's summed value.
    perword=((.9,.1,.2),(.1,.9,.2))
    assert sum(max(x) for x in perword)>max(sum(row[i] for row in perword) for i in range(3))

def test_guarded_maximum_ties_empty_and_mathematical_caps_preserve_raw():
    for values,q in (([0.,0.,0.],0),([.1,.1,.1],1),([.2,.4,.3],2),([1.,1.,1.],1)):
        p=s.ceiling(values,q);a=s.ceiling(values,q,True)
        assert p[0]==a[0] and abs(p[1]-a[1])<1e-15 and p[1]<=q
        assert 0<=p[1]-p[0]<=s.EPS*q+1e-15
    for values,q in (([1.,0.,0.],0),([-.1,0.,0.],1),([2.,0.,0.],1),([0.,0.],1)):
        with pytest.raises(AssertionError):s.ceiling(values,q)

def row_fixture():
    widths=[2,2,2,3,2];loci=['r.1']*3+['r.2']*2;obs=[0,1,1,0,0]
    words=[];prefix=Counter();locus=None
    for i,(width,loc,y) in enumerate(zip(widths,loci,obs)):
        if loc!=locus:prefix=Counter();locus=loc;j=0
        q=prefix[width];components=[[q*x,0.,0.,.5] for x in (.1,.2,.3)]
        words.append(dict(locus=loc,position=j,width=width,component_expectations=components,observed=[y,0,0,0],expected=[[q*.15,0,0,.5]]*4))
        prefix[width]+=1;j+=1
    row=dict(words=words,same_width_pairs=3,observed=[2,5,0,4,0,2,6,0],denominators=[4,4,6,5])
    frames=[dict(locus='r.1',source_word_indices=[1,2,3]),dict(locus='r.2',source_word_indices=[1,2])]
    return row,frames

def test_projection_pair_accounting_and_inherited_gap_identity():
    row,frames=row_fixture();p=s.project_group(row,frames,False,lambda:None);a=s.project_group(row,frames,True,lambda:None)
    assert p['observed_near_pairs']==2 and p['same_width_pairs']==3 and p['records']==2
    assert [w['donors'] for w in p['words']]==[0,1,2,0,0]
    assert abs(p['gap']-a['gap'])<1e-15
    assert abs(p['gap']-(p['original_WORD_RESET_gap']-p['envelope_uplift']))<1e-15
    bad=deepcopy(row);bad['words'][2]['position']=4
    with pytest.raises(AssertionError):s.project_group(bad,frames,False,lambda:None)

def book(gaps):
    return {str(i):dict(gap=g,records=8,observed_near_pairs=4,same_width_pairs=8,
        original_WORD_RESET_gap=g+.001,envelope_uplift=.001,numerical_guard_rate=s.EPS) for i,g in enumerate(gaps)}

def test_stronger_robust_rule_cannot_be_replaced_by_positive_cohort_gap():
    p=s.assess(book([.02]*25),0);assert p['robust']
    weak=s.assess(book([.0015]*20+[.009]*5),0)
    assert weak['test']['status']=='POSITIVE' and not weak['robust'] and 0<weak['test']['range'][0]<.002
    for result,outcome in ((p,'GROUP_ROBUST_PROFILE_POLICY_SHORTFALL'),(weak,'COHORT_PROFILE_POLICY_SHORTFALL_NOT_ROBUST')):
        assert s.verdict(dict(ZL_EVA=dict(assessment=result),IT_EVA=dict(assessment=result)))==outcome
    for gap,status,outcome in ((-.02,'NEGATIVE','UPPER_CAPACITY_NOT_OBSTRUCTED_AT_MARGIN'),(0.,'EQUIVALENT','UPPER_GAP_WITHIN_PRACTICAL_BAND')):
        r=s.assess(book([gap]*25),0);assert r['test']['status']==status
        assert s.verdict(dict(ZL_EVA=dict(assessment=r),IT_EVA=dict(assessment=r)))==outcome
    assert s.verdict({})=='UNASSESSABLE_PROFILE_POLICY_CAPACITY'
    assert s.assess(book([.02]*3),0)['test']['status']=='UNASSESSABLE'
    assert s.assess(book([.02]*25),0,True)==p

def test_both_views_role_barrier_precedes_any_numeric_projection():
    data=dict(source_role='DERIVED_TRAIN_OBSERVED_PREFIX_NEAR',protected_access=False,original_parameters_changed=False,
        raw_frames_preserved=True,new_generation=False,actual_target_characters_used_in_expectation=False,
        all_histories_actual_observed_prefix=True,original_MS_first_words_omitted=True,views={})
    split={};folds={}
    for view,n,ng,nw in (('ZL_EVA',682,43,5000),('IT_EVA',1575,45,12676)):
        frames=[]
        for i in range(n):
            g='OWN'+str(i%ng);page=g+'r';split[g]=dict(split='train',pages=[page]);folds[g]=i%ng%5
            frames.append(dict(locus=view+'.'+str(i),page=page,group=g,fold=folds[g],source_word_indices=list(range(1,nw//n+1+int(i<nw%n)))))
        data['views'][view]=dict(frames=frames,book={g:{} for g in {r['group'] for r in frames}})
    s.shape_check(data,split,folds,True)
    bad=deepcopy(split);bad[data['views']['IT_EVA']['frames'][-1]['group']]['split']='val'
    with pytest.raises(AssertionError):s.shape_check(data,bad,folds,True)
    with pytest.raises(AssertionError):s.shape_check(data,split,folds,False)
    bad=deepcopy(data);bad['actual_target_characters_used_in_expectation']=True
    with pytest.raises(AssertionError):s.shape_check(bad,split,folds,True)

def test_output_proof_recounts_slots_and_uses_exact_binary_rationals():
    from tools.profile_policy_verify import reconstruct
    row,frames=row_fixture();p=s.project_group(row,frames,False,lambda:None);v=reconstruct(p,frames)
    for key in ('gap','raw_upper_rate','guarded_upper_rate','original_WORD_RESET_gap','envelope_uplift','numerical_guard_rate'):
        assert abs(p[key]-v[key])<1e-15
    bad=deepcopy(p);bad['words'][2]['donors']=1
    with pytest.raises(AssertionError):reconstruct(bad,frames)
    bad=deepcopy(p);bad['all_pairs']=5
    with pytest.raises(AssertionError):reconstruct(bad,frames)

def test_new_single_source_dispatch_refuses_old_or_protected_scopes():
    from tools.profile_policy_runner import validate,NATIVE_SOURCES
    spec=dict(owned=False,status='FROZEN_READY',id='E999999',out='results/E999999',source_role='DERIVED_TRAIN_PROFILE_POLICY_CAPACITY',
        sources=NATIVE_SOURCES.copy(),source_order=list(NATIVE_SOURCES),bindings={})
    assert validate(spec,False)[0]==NATIVE_SOURCES
    for field,value in (('source_role','DERIVED_TRAIN_OBSERVED_PREFIX_NEAR'),('sources',{'results/E2236/producer.json.gz':'OLD'})):
        bad=deepcopy(spec);bad[field]=value
        with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(spec);bad['source_order']*=2
    with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(spec);bad.update(owned=True,status='OWNED_FROZEN',owned_root='results/preparation/20261122_profile_policy/owned/x',
        out='results/preparation/20261122_profile_policy/owned/x/study',layout='results/preparation/20261122_profile_policy/owned/x/layout.json',
        source_role='OWNED_INVENTED_PROFILE_POLICY_CAPACITY');bad['bindings'][bad['layout']]='BOUND'
    with pytest.raises(AssertionError):validate(bad,True)
