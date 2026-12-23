from pathlib import Path
from fractions import Fraction
import sys,random,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior,ExactCharPrior,fraction_record
from src.statistics.anchored_literal_prior import ProductCountPrior,map_space,enumerate_maps,preference_summary
from tools.E695_independent_literal_oracle import cartesian_maps,IndependentPrior
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E695_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_anchored_literal_prior.py');assert suite.countTestCases()==24 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(695);cases=[];maps_total=0;score_questions=0
for ci in range(1024):
    pool=list('ABCD'[:rng.randint(2,4)]);n=rng.randint(1,4);columns=[f'u{i}' for i in range(n)];units=columns+[rng.choice(columns) for _ in range(rng.randint(0,6))];rng.shuffle(units);domains={u:[dict(kind='LITERAL',text=c) for c in pool] for u in columns}
    if ci%3==0:domains[columns[-1]]=[dict(kind='LITERAL',text='X')]
    q=dict(units=units,domains=domains,literal_values_distinct=True);training=[''.join(rng.choice('ABCDX') for _ in range(rng.randint(0,12))) for _ in range(rng.randint(0,7))];models={name:fit_prior(training,order,'ABCDX') for name,order in [('U0',0),('M2',2)]};actual=list(enumerate_maps(q,1000));expected=list(cartesian_maps(q));assert map_space(q)['maps']==len(actual)==len(expected);by_indices={tuple(r['assignment_indices']):r for r in expected};scores=[]
    for name,model in models.items():
        p=ProductCountPrior(model);direct=ExactCharPrior(model);ind=IndependentPrior(model)
        for r in actual:
            other=by_indices[tuple(r['assignment_indices'])];assert all(r[k]==other[k] for k in ['assignment_indices','observed_key','projected_text']);s=p.score(r['projected_text']);assert s==direct.score(r['projected_text'])==ind.score(r['projected_text']);scores.append(dict(map_index=r['map_index'],model=name,score=fraction_record(s)));score_questions+=1
    rows,best,tops=preference_summary(actual,models)
    for name,model in models.items():
        ind=IndependentPrior(model);values={r['map_index']:ind.score(r['projected_text']) for r in actual}
        if values:assert best[name]==max(values.values()) and tops[name]==[i for i,v in values.items() if v==max(values.values())]
    rename={u:'relabeled_'+str(n-i) for i,u in enumerate(columns)};rq=dict(q,units=[rename[u] for u in q['units']],domains={rename[u]:a for u,a in q['domains'].items()});renamed=list(enumerate_maps(rq,1000));assert sorted(r['projected_text'] for r in renamed)==sorted(r['projected_text'] for r in actual)
    cases.append(dict(case=ci,request=q,training_strings=training,models=models,maps=actual,scores=scores,top_map_ids=tops));maps_total+=len(actual)
out=Path('results/E695/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_questions.jsonl.gz',cases);dump(out/'summary.json',dict(all_complete=True,fixtures=24,cases=1024,full_maps=maps_total,exact_model_scores=score_questions,cartesian_and_two_independent_score_paths_agree=True,all_top_ties_and_code_relabelings_agree=True,no_real_source_values_read=True));print(load(out/'summary.json'))
