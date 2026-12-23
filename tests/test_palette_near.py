from collections import Counter
from copy import deepcopy
from itertools import product
from random import Random
import string
import pytest
from tools import palette_near_core as core
UNITS=tuple(string.ascii_lowercase)+('ch','sh','cth')

def test_index_pair_membership_matches_independent_all_segmentation_enumeration():
    words=[''.join(t) for n in range(1,5) for t in product('ab',repeat=n)]+['cha','ta','sha','ctha','ccha','aaach','aaat']
    for x in words:
        for y in words:
            p=core.count(x+' '+y,UNITS);a=core.count(x+' '+y,UNITS,True)
            assert p==a

def test_overlap_duplicates_empty_edits_and_long_boundary_cases():
    assert core.count('cha cha ta tb',UNITS)==[6,1,3]
    assert core.count('cha ch',UNITS)==[1,0,1]
    assert core.count('cha cha',UNITS)==[1,0,0]
    assert core.count('cha ta',UNITS)==[1,0,1] and core.count('aab bb',UNITS)==[1,0,0]
    assert core.count('x'*200+'ch'+'a'*200+' '+'x'*200+'t'+'a'*200,UNITS)==[1,0,1]
    assert core.count('a'*512,UNITS)==[0,0,0]
    with pytest.raises(AssertionError):core.count('Bad',UNITS)
    with pytest.raises(AssertionError):core.count('aa ab',('aa',))

def test_random_differential_counts_width_conservation_and_no_cross_record_pairs():
    rng=Random(2242001)
    for _ in range(200):
        text=' '.join(''.join(rng.choices('abchst',k=rng.randint(1,8))) for _ in range(rng.randint(1,14)))
        assert core.count(text,UNITS)==core.count(text,UNITS,True)
    records=[dict(text='cha ta'),dict(text='cha ta')]
    assert core.records_count(records,['cha ta','cha ta'],UNITS)==[2,0,2]
    with pytest.raises(AssertionError):core.records_count(records,['cha ta'],UNITS)
    with pytest.raises(AssertionError):core.records_count(records,['cha tbx','cha ta'],UNITS)

def books(delta):
    return {'OWN'+str(i):dict(records=10,observed=[1000,50,200],generation={m:[[1000,50,200-delta] for _ in range(19)] for m in ('POOL_BASE','PROFILE_FRESH','POST_EVENT_IDENTITY')}) for i in range(20)}

def test_friendly_opposed_equal_mixed_and_missing_support_outcomes():
    from tools.profile_cell_runner import compare
    for delta,outcome in [(40,'PALETTE_RELATIVE_SHORTFALL'),(-40,'PALETTE_RELATIVE_OVERPREDICTION'),(0,'PALETTE_RELATIVE_WITHIN_BAND')]:
        p=core.assess(books(delta));a=core.assess(books(delta),True);assert compare(p,a)[0]<1e-12
        cells={str(i):deepcopy(p) for i in range(4)};assert core.verdict(cells)==outcome
        assert p['stronger_primary_lower_beyond_margin']==(delta>0)
    cells={str(i):core.assess(books(40)) for i in range(4)};cells['0']=core.assess(books(-40));assert core.verdict(cells)=='OPEN_OR_MIXED_PALETTE_RELATIVE_RESULT'
    bad=books(40);bad.pop('OWN0');assert core.verdict({str(i):core.assess(bad) for i in range(4)})=='UNASSESSABLE_PALETTE_RELATIVE_SUPPORT'

def definition_fixture():
    from tools.prepare_unit_edit_reference import SPEC,validate
    letters='123456789abcdefghijklmnopqrstuvwxyz';inventory={}
    for v,(alphabet,n,total,filename) in SPEC.items():
        extra=['a'+c for c in string.ascii_lowercase[:18]]+['ch','sh'] if v=='ZL' else ['a'+c for c in string.ascii_lowercase]+['ba','bb','ch','aaaaa']
        spellings=list(string.ascii_lowercase[:25])+extra;assert len(spellings)==n
        inventory[v]=dict(input_alphabet=alphabet,target='STA1 detailed',all_rules=total,mapping_file='data/raw/E008_sources/'+filename,source_sha256='a'*64,scoped_rules=[dict(code=chr(65+j//35)+letters[j%35],spelling=s,source_line=j+5) for j,s in enumerate(spellings)])
    return dict(role='REFERENCE_RULE_DEFINITIONS_NOT_CORPUS',source_sha256='bb91fd7b68e1042eda554b7802ffbda08fd7bea5cab95c06729bee2e1455a746',all_segmentations_allowed=True,external_manuscript_informed_rule_palette=True,source_inventory=inventory,palettes=validate(inventory))

def miniature():
    import hashlib
    from tools import palette_near_study as s
    from tools.profile_cell_runner import encode
    groups=['OWN'+format(i,'02') for i in range(43)];folds={g:i%5 for i,g in enumerate(groups)}
    split={g:dict(split='train',pages=[g+'r']) for g in groups}
    frames={v:[dict(page=g+'r',locus=g+'r.1',group=g,fold=folds[g],start=1,text='cha ta',source_word_indices=[1,2]) for g in groups] for v in s.VIEWS}
    matched,disposition=s.common.match_locations(frames,split,folds);rows=[];panels={}
    for fi,fv in enumerate(s.VIEWS):
        for oi,ov in enumerate(s.VIEWS):
            key=fv+'__'+ov;panels[key]={}
            for gi,g in enumerate(groups):
                entry=dict(records=1,words=[{},{}],observed=[1,2,0,1,0,0,0,0,1,0],generation={})
                for mi,m in enumerate(s.MODELS):
                    entry['generation'][m]=[]
                    for d in range(19):
                        identity=dict(cell=key,group=g,model=m,draw=d,texts=['cha ta'],seed=224100000+1000000*fi+100000*oi+10000*mi+100*gi+d,operation_counts=dict(operation_0=2,fallbacks=0))
                        rows.append(identity);entry['generation'][m].append(dict(moments=[1,2,0,1,0,0,0,0,1,0],generated_record_sha256=hashlib.sha256(encode(identity)).hexdigest()))
                panels[key][g]=entry
    main=dict(source_role='DERIVED_TRAIN_POST_EVENT_IDENTITY',protected_access=False,global_parameters_unchanged_after_query=True,raw_frames_preserved=True,original_MS_first_words_omitted=True,models=list(s.MODELS),generation_cohorts=19,original_frames=frames,matching_disposition=disposition,matched_record_digests={v:s.common.qualified.old.base.digest(rs) for v,rs in matched.items()},common_groups=groups,panels=panels,new_generation_words=19608,outcome='OWNED_UNASSESSED')
    return main,definition_fixture(),rows,split,folds

def test_complete_miniature_replay_checker_and_corruptions(monkeypatch):
    from tools import palette_near_study as s
    from tools.profile_cell_runner import compare
    main,defs,rows,split,folds=miniature()
    # ONLY strict full-size geometry is stubbed here; full OWNED must use the
    # original2257/17676/682/43/1201218 check without any patch.
    monkeypatch.setattr(s,'geometry',lambda *args:None)
    results=[]
    for audit in (False,True):
        data=s.evaluate(main,defs,iter(rows),split,folds,True,audit,lambda:None,lambda x:None)
        assert data['outcome']=='UNASSESSABLE_PALETTE_RELATIVE_SUPPORT' and data['words_from_existing_GENERATION']==19608
        rebuilt,checks=s.verify_new_output(data,defs,iter(rows),split,folds,True,lambda:None,lambda x:None,owned=True)
        assert compare(rebuilt,data['assessment'])[0]<1e-12 and checks['generated_record_rows']==9804
        results.append(data)
    assert compare(*results)[0]<1e-12
    bad=deepcopy(main);bad['panels']['ZL_EVA__ZL_EVA']['OWN00']['observed'][5]=1
    with pytest.raises(AssertionError):s.evaluate(bad,defs,iter(rows),split,folds,True,False,lambda:None,lambda x:None)
    badrows=rows[:-1]+[rows[0]]
    with pytest.raises(AssertionError):s.evaluate(main,defs,iter(badrows),split,folds,True,False,lambda:None,lambda x:None)
    bad=deepcopy(results[0]);bad['panels']['ZL_EVA__ZL_EVA']['OWN00']['observed'][2]+=1
    with pytest.raises(AssertionError):s.verify_new_output(bad,defs,iter(rows),split,folds,True,lambda:None,lambda x:None,owned=True)
    badsplit=deepcopy(split);badsplit['OWN00']['split']='val'
    with pytest.raises(AssertionError):s.evaluate(main,defs,iter(rows),badsplit,folds,True,False,lambda:None,lambda x:None)

def test_dispatch_refuses_old_original_sources_and_reversed_scope():
    from tools import palette_near_runner as r
    spec=dict(owned=False,status='FROZEN_READY',role=r.ROLE,id='E9999',out='results/E9999',sources=r.SOURCES.copy(),source_order=list(r.SOURCES),bindings={})
    assert r.validate(spec,False)[0]==r.SOURCES
    bad=deepcopy(spec);bad['source_order'].reverse()
    with pytest.raises(AssertionError):r.validate(bad,False)
    bad=deepcopy(spec);bad['sources']['results/E2240/producer.json.gz']='a'*64
    with pytest.raises(AssertionError):r.validate(bad,False)
    with pytest.raises(AssertionError):r.phase_permission('producer',None,True)
