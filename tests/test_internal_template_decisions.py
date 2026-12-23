from copy import deepcopy
from tools import internal_template_study as study


def panels(winner):
    chosen={'PAGE':{'PAGE_RECORD':'POSITIVE','PAGE_WORD':'POSITIVE','PAGE_BASE':'POSITIVE'},
            'RECORD':{'PAGE_RECORD':'NEGATIVE','RECORD_WORD':'POSITIVE','RECORD_BASE':'POSITIVE'},
            'WORD_RESET':{'PAGE_WORD':'NEGATIVE','RECORD_WORD':'NEGATIVE','WORD_BASE':'POSITIVE'}}[winner]
    result={}
    for view in study.VIEWS:
        full={name:{'status':chosen.get(name,'OPEN')} for name,_,_ in study.CONTRASTS}
        unknown={name:{'status':'EQUIVALENT'} for name,_,_ in study.CONTRASTS}
        result[view]={'support':{'passes':True},'assessment':{
            'forecasts':{'FULL':{'support':{'passes':True},'tests':full},
                         'UNFAMILIAR':{'support':{'passes':True},'tests':unknown}},
            'generation':{m:{'conditional_joint':True} for m in study.MODELS}}}
    return result


def test_joint_claim_requires_both_views_generation_and_unfamiliar_guard():
    for mode in study.MODELS[:3]:
        original=panels(mode)
        assert study.verdict(original)==mode+'_PREDICTIVE_AND_CONDITIONAL_JOINT'
        for view in study.VIEWS:
            data=deepcopy(original)
            data[view]['assessment']['generation'][mode]['conditional_joint']=False
            assert study.verdict(data)==mode+'_PREDICTIVE_ONLY'
            data=deepcopy(original)
            key={'PAGE':'PAGE_BASE','RECORD':'RECORD_BASE','WORD_RESET':'WORD_BASE'}[mode]
            data[view]['assessment']['forecasts']['UNFAMILIAR']['tests'][key]['status']='OPEN'
            assert study.verdict(data)==mode+'_PREDICTIVE_ONLY'


def test_opposed_views_and_missing_support_do_not_force_a_state_winner():
    data=panels('PAGE');data['IT_EVA']=panels('RECORD')['IT_EVA']
    assert study.verdict(data)=='OPEN_OR_MIXED_INTERNAL_TEMPLATE_STATE'
    data['IT_EVA']['support']['passes']=False
    assert study.verdict(data)=='UNASSESSABLE_INTERNAL_TEMPLATE_OPPORTUNITIES'
    data=panels('PAGE');data['ZL_EVA']['assessment']['forecasts']['UNFAMILIAR']['support']['passes']=False
    assert study.verdict(data)=='UNASSESSABLE_INTERNAL_TEMPLATE_FORECASTS'
