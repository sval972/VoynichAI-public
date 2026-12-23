from pathlib import Path
import sys,unittest,random,collections
sys.path.insert(0,str(Path.cwd()))
from src.statistics.distinct_language_mass import distinct_language_mass,edit_distance
from src.statistics.exact_char_prior import ExactCharPrior,fit_prior,read_fraction
from src.corpus.supplied_context_lattice import build_lattice
from tools.E678_independent_supplied import oracle,projected
from tools.E684_independent_prior import score
from tools.E684_reverse_prior_oracle import ReversePriorOracle
from tools.E685_residual_language_oracle import mass_oracle,distance_oracle
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E685_code_freeze.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_distinct_language_mass.py');assert suite.countTestCases()==20;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
rng=random.Random(685);rows=[];counts=collections.Counter();paths=0
for i in range(1024):
    key={'a':[dict(kind='LETTER_OR_CHUNK',value=s) for s in ['A','AA','A']], 'b':[dict(kind='LETTER_OR_CHUNK',value=s) for s in ['B','K']], 'x':[dict(kind='LETTER_OR_CHUNK',value='X'),dict(kind='SPACE_OUTPUT',value='SPACE')], ':':[dict(kind='CONTEXT_OPERATOR',value='REPEAT_PREVIOUS_CONSONANT')]}
    codes=[rng.choice(['a','b','x',':','u']) for _ in range(rng.randrange(7))];lattice=build_lattice(codes,key);brute=oracle(codes,key);paths+=len(brute['paths']);training=[''.join(rng.choice('abkx') for _ in range(rng.randrange(9))) for _ in range(rng.randrange(1,7))];models=[]
    for order in [0,2]:
        model=fit_prior(training,order,'abkx');result=distinct_language_mass(lattice,ExactCharPrior(model));counts[result['status']]+=1;independent=ReversePriorOracle(model);mass,n=mass_oracle(lattice,independent)
        if brute['partial']:assert result['status']=='ABSTAIN_PARTIAL' and mass is None
        else:
            expected=sum((score(model,s) for s in brute['strings']),start=__import__('fractions').Fraction(0));assert expected==mass==read_fraction(result['mass']);assert n==len(brute['strings'])==result['distinct_strings']
        a=''.join(rng.choice('ab') for _ in range(rng.randrange(9)));b=''.join(rng.choice('ab') for _ in range(rng.randrange(9)));d=edit_distance(a,b);assert d==distance_oracle(a,b)
        models.append(dict(model=model,result=result,edit_question=[a,b],distance=d))
    rows.append(dict(case=i,codes=codes,key=key,lattice=lattice,training_strings=training,models=models,exhaustive_paths=len(brute['paths'])))
out=Path('results/E685/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=20,cases=1024,model_questions=2048,exhaustive_paths=paths,statuses=dict(counts),distinct_string_mass_exhaustively_verified=True));print(load(out/'summary.json'))
