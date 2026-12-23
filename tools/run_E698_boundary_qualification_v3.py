from pathlib import Path
from fractions import Fraction
import sys,random,unittest,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior,read_fraction,fraction_record
from src.statistics.soft_boundary_prior_v3 import SoftBoundaryPrior
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows
for n in ['preregistration','code_freeze','v2_code_freeze','v3_code_freeze']:verify_bindings(load('data/metadata/E698_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_soft_boundary_prior_v3.py');assert suite.countTestCases()==27 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(698);cases=[];total=ties=0;maxerror=0.0
for ci in range(1024):
    alphabet=list('ABCD'[:rng.randint(2,4)]);training=[' '.join(''.join(rng.choice(alphabet) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(0,6))];model=fit_prior(training,2,alphabet+[' ']);text=''.join(rng.choice(alphabet) for _ in range(rng.randint(1,8)));p=SoftBoundaryPrior(model);result=p.exact(text);renderings=enumerate_renderings(text,model);independent=result_from_rows(renderings)
    for k in independent:assert result[k]==independent[k],k
    mass=read_fraction(independent['marginal_probability']);log=p.log_mass(text);error=abs(log-(math.log(mass.numerator)-math.log(mass.denominator)));assert error<1e-10 and 0<mass<=1 and result['peak_forward_states']<=2;maxerror=max(maxerror,error);total+=len(renderings);ties+=int(result['best_rendering_count']>1);cases.append(dict(case=ci,alphabet=alphabet,training_strings=training,model=model,observed_letters=text,all_renderings=renderings,producer_exact=result,producer_log_mass=log,log_error=error))
uniform=fit_prior([],2,['A',' ']);p=Fraction(1,len(uniform['alphabet']));prior=SoftBoundaryPrior(uniform);n=64;result=prior.exact('A'*n);expected=p**(n+1)*(1+p)**(n-1);assert read_fraction(result['marginal_probability'])==expected;log=prior.log_mass('A'*4096);formula=4097*math.log(float(p))+4095*math.log1p(float(p));assert math.isfinite(log) and abs(log-formula)<1e-10
out=Path('results/E698/v1/QUALIFICATION_V3');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases_and_renderings.jsonl.gz',cases);dump(out/'uniform_stress_cases.json',dict(model=uniform,exact_length64=result,exact_formula64=fraction_record(expected),log_length4096=log,independent_log_formula4096=formula,log_error4096=abs(log-formula)));dump(out/'summary.json',dict(all_complete=True,fixtures=27,cases=1024,exhaustive_renderings=total,multiple_best_rendering_cases=ties,maximum_log_error=maxerror,uniform_stress_cases=2,all_exact_masses_maxima_tie_counts_and_cut_witnesses_equal=True,sourcefree_only=True));print(load(out/'summary.json'))
