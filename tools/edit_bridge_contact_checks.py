"""Exhaustive finite controls for the one-hidden-form relaxation."""

from itertools import product

from src.statistics import edit_bridge_contact as model
from tools.edit_seed_component_checks import distance


def direct_options(observed,targets,grounded,literal):
    alphabet = sorted({u for word in observed for u in word} | {model.UNSEEN})
    options = {(0,False)}
    for n in range(1,2+max(map(len,observed))):
        for seq in product(alphabet,repeat=n):
            if literal and seq in observed:
                continue
            touched = set().union(*(groups for w,groups in observed.items() if distance(w,seq)<=1))
            options.add((sum(1<<i for i,c in enumerate(targets) if c in touched),bool(touched & grounded)))
    return options


def qualify():
    src = [
        {tuple('aaa'):{0},tuple('abb'):{1},tuple('bbb'):{2},tuple('ba'):{3},tuple('aa'):{0}},
        {tuple('aa'):{1},tuple('bb'):{2},tuple('b'):{0,3}},
        {tuple('aaa'):{0,1},tuple('bb'):{2},tuple('bbba'):{3}},
    ]
    exact_cases = 0
    for targets,grounded in (((0,1,2),{3}),((0,3),{1,2}),((1,),set()),((),{0,1,2,3})):
        producer,auditor,full = [],[],[]
        for i,observed in enumerate(src):
            p,a = [model.ContactIndex(observed,b).patterns(targets,grounded,i==0) for b in (False,True)]
            assert p==a
            truth = direct_options(observed,targets,grounded,i==0)
            assert {(m,r) for m,r in p if m}=={(m,r) for m,r in truth if m}
            assert bool([r for _,r in p if r])==bool([r for _,r in truth if r])
            producer.append(p)
            auditor.append(a)
            full.append(dict.fromkeys(sorted(truth)))
            exact_cases += 1
        result = model.optimize(targets,producer)
        assert result==model.optimize(targets,auditor,True)
        assert result['remaining']==model.optimize(targets,full,True)['remaining']
    assert model.residual(3,3,False)==2 and model.residual(3,3,True)==1
    assert model.residual(3,0,True)==3
    control = {(0,False):None,(1,False):('a',)}
    assert model.optimize((0,1),[control],True)['remaining']==2
    rescued = control | {(3,True):('new',)}
    assert model.optimize((0,1),[rescued],True)['remaining']==0
    return dict(status='PASS',source_payload_reads=0,exhaustive_channel_comparisons=exact_cases,
                unseen_alphabet_equivalence=True,single_hidden_root_and_grounded_merge=True,
                exact_combination_against_full_candidate_universe=True)
