import pytest
from tools import internal_template_study as study


def fixture():
    groups=['OWN'+str(i).zfill(2) for i in range(45)]
    split={g:{'split':'train','pages':[g+'r']} for g in groups}
    folds={g:0 for g in groups}  # Deliberately insufficient reserve allocation.
    views={};digests={}
    for vi,view in enumerate(study.VIEWS):
        n,total,ng=(682,5000,43) if vi==0 else (1575,12676,45)
        records=[]
        for i in range(n):
            g=groups[i%ng];k=total//n+int(i<total%n)
            records.append(dict(group=g,page=g+'r',fold=0,start=i,locus=g+'r.P.'+str(i),
                text=' '.join(['aaaaa']*k),source_word_indices=list(range(1,k+1))))
        records.sort(key=lambda r:(r['page'],r['start'],r['locus']))
        views[view]={'frames':records};digests[view]=study.base.digest(records)
    archive=dict(source_role='DERIVED_TRAIN_COUNT_EXTENT_WIDTH_COMPARISON',protected_access=False,
        raw_frames_preserved=True,original_MS_first_words_omitted=True,supplied_counts_extents_layout=True,
        individual_widths_predicted=True,original_parameters_changed=False,new_fits=0,views=views)
    packet=dict(new_fits=0,original_parameters_changed=False,frame_digests=digests,return_fits={},
        original_models=dict(role='FROZEN_TRAIN_MODEL_DEFINITION',protected_data_in_model_definitions=False,
            alphabet=list(study.base.ALPHABET),original_native_block_sha256='OWNED_INVENTED_NOT_NATIVE'))
    return archive,packet,split,folds


def test_last_witness_protected_role_refused_before_any_fitting(monkeypatch):
    archive,packet,split,folds=fixture();split['OWN44']['split']='val';calls=[]
    def forbidden(*args,**kwargs):
        calls.append('FIT');raise RuntimeError('Feature fitting happened before full role validation')
    monkeypatch.setattr(study,'FactoredPrior',forbidden)
    with pytest.raises(AssertionError):study.project(archive,packet,split,folds,True,False,lambda:None)
    assert calls==[]


def test_insufficient_reserve_is_scientific_gate_not_a_retryable_worker_bug(monkeypatch):
    archive,packet,split,folds=fixture();sealed=[]
    def forbidden(*args,**kwargs):raise RuntimeError('No feature or effect calculation permitted')
    monkeypatch.setattr(study,'FactoredPrior',forbidden)
    result=study.evaluate(archive,packet,split,folds,False,True,lambda:None,
        lambda x:None,sealed.append,forbidden)
    assert result['outcome']=='UNASSESSABLE_INTERNAL_TEMPLATE_RESERVE'
    assert len(sealed)==1 and sealed[0]['new_alpha_scalars']==0
    assert result['views']=={}
    assert result['gate_frames']=={v:archive['views'][v]['frames'] for v in study.VIEWS}
