from pathlib import Path
import sys,unittest,random,collections
sys.path.insert(0,str(Path.cwd()))
from src.statistics.exact_char_prior import fit_prior,ExactCharPrior,read_fraction
from src.statistics.finite_prior_reader import rank_literal_lattice
from src.corpus.supplied_context_lattice import build_lattice
from tools.E678_independent_supplied import oracle,projected
from tools.E684_independent_prior import expected_model,score,verify_certificate
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E684_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_exact_prior_reader.py');assert suite.countTestCases()==19;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(684);rows=[];paths=0;counts=collections.Counter()
def literal(s):return dict(kind='LETTER_OR_CHUNK',value=s)
for i in range(1024):
    key={'a':[literal('T')],'b':[literal('A'),literal('Ä')],'g':[literal('H'),literal('K')],'f':[literal('X'),dict(kind='SPACE_OUTPUT',value='SPACE')],':':[dict(kind='CONTEXT_OPERATOR',value='REPEAT_PREVIOUS_CONSONANT')],'c':[literal('SCH')]};codes=[rng.choice(['a','b','g','f',':','c','u','A']) for j in range(rng.randrange(7))];lattice=build_lattice(codes,key);brute=oracle(codes,key);paths+=len(brute['paths']);strings=[''.join(rng.choice('aäthkxschen') for k in range(rng.randrange(8))) for j in range(rng.randrange(1,8))];extra=sorted({c for values in key.values() for v in values if v['kind']=='LETTER_OR_CHUNK' for c in projected(v['value'])});models=[]
    for order in [0,2]:
        model=fit_prior(strings,order,extra);assert model==expected_model(strings,order,extra);result=rank_literal_lattice(lattice,ExactCharPrior(model));counts[result['status']]+=1
        if brute['partial']:assert result['status']=='ABSTAIN_PARTIAL' and result['best_score'] is None
        else:
            scores={s:score(model,s) for s in brute['strings']};best=max(scores.values());tops={s for s,p in scores.items() if p==best};assert read_fraction(result['best_score'])==best and result['status']==('UNIQUE_PRIOR_TOP' if len(tops)==1 else 'AMBIGUOUS_PRIOR_TOP');assert set(result['top_projected_strings'])<=tops and len(result['top_projected_strings'])==min(2,len(tops))
            for certificate in result['top_certificates']:verify_certificate(lattice,model,certificate,best)
        models.append(dict(model_id='U0' if order==0 else 'M2',model=model,result=result))
    rows.append(dict(case=i,codes=codes,key=key,lattice=lattice,training_strings=strings,source_alphabet=extra,exhaustive_paths=len(brute['paths']),models=models))
out=Path('results/E684/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=19,cases=1024,model_questions=2048,exhaustive_paths=paths,statuses=dict(counts),independent_ngram_window_counts_and_exact_string_scores=True,no_real_training_or_probe_text=True));print(dict(fixtures=19,cases=1024,paths=paths,counts=dict(counts)))
