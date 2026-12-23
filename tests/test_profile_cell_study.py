from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from math import exp,fsum,log,log2
import numpy as np
import pytest
from src.statistics.factored_word_rows import FactoredPrior,compile_stock
from src.statistics.productive_profile_state import productive_prior
from src.statistics.shared_vocabulary_reuse import MutationIndex
from src.statistics.hurdle_edge_cells_fast import fast_hurdle_cell_log_mass
from tools import productive_profile_study as old
from tools import profile_cell_study as study


def fixture():
    alphabet=tuple('ab ');p=FactoredPrior(['aaaa aaab abba bbbb ','ba aa '],alphabet)
    stock=frozenset(('aaaa','abba','bbbb','aa'))
    return dict(prior=p,profiles=[productive_prior(p,[s]) for s in ('aaaa aaab aaaa ','bbbb bbab bbbb ')],
                mixture_prior=[.4,.6],stock=stock,compiled=compile_stock(stock,alphabet),
                light_index=MutationIndex(stock,alphabet),vocabulary_offset=.4,
                return_offsets=[.7,-.3],substitution_weights=[.5,.25,.25])


def test_actual_hurdle_complete_cells_and_mixture_conditioning():
    fit=fixture()
    for audit in (False,True):
        rows,memory=old.histories(fit,audit,True)
        for word in ('aaaa','aaba','babb'):
            for row in rows:row.observe_word(word)
            memory.observe(word,True)
        for width in range(1,6):
            words=[''.join(x) for x in product('ab',repeat=width)]
            laws=[old.reused.make_baseline(r,memory,fit,width,audit) for r in rows]
            masses=[]
            for law in laws:
                cells=defaultdict(float)
                for w in words:
                    u=w not in fit['stock'];key=(w[0],w[-1],u,w in law.parts(int(u))[0])
                    cells[key]+=exp(law.log_probability(w))
                assert abs(fsum(cells.values())-1)<1e-12
                for w in words:
                    u=w not in fit['stock'];key=(w[0],w[-1],u,w in law.parts(int(u))[0])
                    assert abs(exp(fast_hurdle_cell_log_mass(law,w,audit))-cells[key])<1e-12
                masses.append(cells)
            weights=[log(.13),log(.87)]
            for key in masses[0]:
                selected=[w for w in words if (w[0],w[-1],w not in fit['stock'],w in laws[0].parts(int(w not in fit['stock']))[0])==key]
                cm=study.mixture_log([log(masses[z][key]) for z in (0,1)],weights)
                conditional=[study.mixture_log([laws[z].log_probability(w) for z in (0,1)],weights)-cm for w in selected]
                assert abs(fsum(exp(x) for x in conditional)-1)<1e-12
                if width<=2:assert max(abs(x) for x in conditional)<1e-12


def test_exact_cell_only_interior_only_and_misleading_worlds():
    cell={'ax':'A','ay':'A','bx':'B','by':'B'}
    worlds={
        'equal':(dict.fromkeys(cell,F(1,4)),dict.fromkeys(cell,F(1,4))),
        'cell_only':({'ax':F(2,5),'ay':F(2,5),'bx':F(1,10),'by':F(1,10)},dict.fromkeys(cell,F(1,4))),
        'interior_only':({'ax':F(2,5),'ay':F(1,10),'bx':F(2,5),'by':F(1,10)},dict.fromkeys(cell,F(1,4))),
        'misleading':({'ax':F(1,10),'ay':F(7,10),'bx':F(1,10),'by':F(1,10)},dict.fromkeys(cell,F(1,4)))}
    for name,(model,base) in worlds.items():
        truth=model if name!='misleading' else {'ax':F(7,10),'ay':F(1,10),'bx':F(1,10),'by':F(1,10)}
        full=cat=interior=0.
        for w,t in truth.items():
            m=sum(p for u,p in model.items() if cell[u]==cell[w]);b=sum(p for u,p in base.items() if cell[u]==cell[w])
            f=log2(float(model[w]/base[w]));c=log2(float(m/b));i=log2(float((model[w]/m)/(base[w]/b)))
            assert abs(f-c-i)<1e-14
            full+=float(t)*f;cat+=float(t)*c;interior+=float(t)*i
        assert abs(full-cat-interior)<1e-14
        if name=='equal':assert abs(full)<1e-14 and abs(cat)<1e-14 and abs(interior)<1e-14
        elif name=='cell_only':assert full>.02 and abs(interior)<1e-14
        elif name=='interior_only':assert full>.02 and interior>.02 and abs(cat)<1e-14
        else:assert cat>.02 and interior<-.02
    # A target-cell oracle changes mixture weights; the old prior is wrong inside it.
    laws=[{'ax':F(81,100),'ay':F(9,100),'bx':F(1,50),'by':F(2,25)},
          {'ax':F(1,50),'ay':F(9,50),'bx':F(2,5),'by':F(2,5)}]
    prior=(F(2,5),F(3,5));cell_mass=[sum(l[w] for w in ('ax','ay')) for l in laws]
    exact=sum(prior[z]*laws[z]['ax'] for z in (0,1))/sum(prior[z]*cell_mass[z] for z in (0,1))
    wrong=sum(prior[z]*laws[z]['ax']/cell_mass[z] for z in (0,1))
    calculated=exp(study.mixture_log([log(float(l['ax'])) for l in laws],[log(float(p)) for p in prior])-study.mixture_log([log(float(c)) for c in cell_mass],[log(float(p)) for p in prior]))
    assert abs(calculated-float(exact))<1e-14 and abs(float(exact-wrong))>.1


def test_forecast_preserves_full_scores_and_updates_once_with_full_words():
    fit=fixture();records=[dict(page='OWNr',locus='OWNr.P.1',text='aaaa aaba bbbb'),dict(page='OWNr',locus='OWNr.P.2',text='babb ba aa')]
    p,c=study.forecast(records,fit,False,lambda:None);a,ca=study.forecast(records,fit,True,lambda:None)
    original=old.forecast(records,fit,False,lambda:None)
    for row,other,earlier in zip(p,a,original):
        assert row['unfamiliar']==earlier['unfamiliar']
        assert max(abs(x-y) for x,y in zip(row['scores']['FULL'],earlier['scores']))<1e-12
        for mode in range(4):
            assert abs(row['scores']['FULL'][mode]-row['scores']['CELL'][mode]-row['scores']['INTERIOR'][mode])<1e-12
        for k in study.COMPONENTS:assert max(abs(x-y) for x,y in zip(row['scores'][k],other['scores'][k]))<1e-12
    poisoned=deepcopy(records)
    for r in poisoned:r.update(query_Currier='IGNORED',cell='IGNORED')
    assert study.forecast(poisoned,fit,False,lambda:None)[0]==p
    assert max(abs(x) for r in p if r['width']<=2 for x in r['scores']['INTERIOR'])<1e-12


def test_primary_outcome_conjunction_ignores_companion_winners():
    def view(status):return dict(assessment={'UNFAMILIAR':dict(support=dict(passes=True),components={'INTERIOR':{'WORD_BASE':dict(status=status)}})})
    assert study.verdict({})=='UNASSESSABLE_CONDITIONAL_INTERIOR'
    for status,name in (('POSITIVE','RESIDUAL_PRODUCTIVE_INTERIOR_GAIN'),('NEGATIVE','REFERENCE_INTERIOR_ADVANTAGE'),('EQUIVALENT','INTERIOR_GAIN_WITHIN_PRACTICAL_BAND')):
        assert study.verdict({'ZL_EVA':view(status),'IT_EVA':view(status)})==name
    assert study.verdict({'ZL_EVA':view('POSITIVE'),'IT_EVA':view('EQUIVALENT')})=='OPEN_OR_MIXED_CONDITIONAL_INTERIOR'
    v=view('POSITIVE');v['assessment']['UNFAMILIAR']['support']['passes']=False
    assert study.verdict({'ZL_EVA':view('POSITIVE'),'IT_EVA':v})=='UNASSESSABLE_CONDITIONAL_INTERIOR'


def test_dispatch_refuses_old_sources_native_into_owned_and_duplicate_passes():
    from tools.profile_cell_runner import validate,NATIVE_SOURCES
    spec=dict(owned=False,status='FROZEN_READY',id='E2236',sources=NATIVE_SOURCES.copy(),source_order=list(NATIVE_SOURCES),
              out='results/E2236',source_role='DERIVED_TRAIN_PROFILE_CELL_ATTRIBUTION',bindings={})
    assert validate(spec,False)[0]==NATIVE_SOURCES
    wrong=deepcopy(spec);wrong['sources']={'results/E2234/producer.json.gz':'OLD','results/E2234/producer_models.json.gz':'OLD'};wrong['source_order']=list(wrong['sources'])
    with pytest.raises(AssertionError):validate(wrong,False)
    wrong=deepcopy(spec);wrong['source_order']=[next(iter(NATIVE_SOURCES))]*2
    with pytest.raises(AssertionError):validate(wrong,False)
    wrong=deepcopy(spec);wrong.update(owned=True,status='OWNED_FROZEN',owned_root='results/preparation/20261121_profile_cell/owned/x',layout='results/preparation/20261121_profile_cell/owned/x/layout.json',out='results/preparation/20261121_profile_cell/owned/x/study',source_role='OWNED_INVENTED_PROFILE_CELL_ATTRIBUTION')
    wrong['bindings'][wrong['layout']]='L'
    with pytest.raises(AssertionError):validate(wrong,True)


def test_both_witness_roles_precede_lexical_features():
    class ForbiddenText:
        def split(self,*args):raise RuntimeError('Lexical feature before all role checks')
    rows={v:[dict(page=f'f{k}r',group=f'f{k}',locus=f'f{k}r.P.{j:04}',start=j,fold=0,text=ForbiddenText()) for j in range(n)] for k,(v,n) in enumerate(zip(study.VIEWS,(682,1575)))}
    archive=dict(source_role='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE',protected_access=False,raw_frames_preserved=True,
                 original_MS_first_words_omitted=True,supplied_individual_widths_counts_layout_page=True,
                 original_parameters_changed=False,views={v:dict(frames=rs) for v,rs in rows.items()})
    packet=dict(original_parameters_changed=False,original_models=dict(role='FROZEN_TRAIN_MODEL_DEFINITION',protected_data_in_model_definitions=False,
        alphabet=list(old.base.ALPHABET),original_native_block_sha256='213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2'))
    split={'f0':dict(split='train',pages=['f0r']),'f1':dict(split='val',pages=['f1r'])}
    with pytest.raises(AssertionError):study.rebuild(archive,packet,split,{'f0':0,'f1':0},False,False,lambda:None)
