from pathlib import Path
from itertools import permutations
from fractions import Fraction
import sys,random,unittest,math,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior,fraction_record
from src.statistics.soft_boundary_prior_v3 import SoftBoundaryPrior
from src.statistics.space_aware_key_search import search_space_aware
from tools.E701_independent_matrix_prior import MatrixSpacePrior
from tools.E701_independent_space_replay import replay_space
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows
from tools.E696_independent_search import decoded
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E701_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_space_aware_key_search.py');assert suite.countTestCases()==27 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();matrixerror=0.0
for c in read('results/E698/v1/QUALIFICATION_V3/all_cases_and_renderings.jsonl.gz'):
    value=c['producer_exact']['marginal_probability'];p=Fraction(int(value['numerator']),int(value['denominator']));log=MatrixSpacePrior(c['model']).log_mass(c['observed_letters']);error=abs(log-(math.log(p.numerator)-math.log(p.denominator)));assert error<1e-10;matrixerror=max(matrixerror,error)
uniform=fit_prior([],2,['A',' ']);stress=[]
for n in [64,4096]:
    actual=MatrixSpacePrior(uniform).log_mass('A'*n);expected=(n+1)*math.log(0.25)+(n-1)*math.log1p(0.25);assert abs(actual-expected)<1e-10;stress.append(dict(length=n,actual=actual,uniform_formula=expected,error=abs(actual-expected)))
rng=random.Random(701);cases=[];key_count=rendering_count=proposal_count=found_count=0;replayerror=0.0
for ci in range(512):
    A=rng.randint(2,4);n=rng.randint(1,min(3,A));alphabet=list('ABCD'[:A]);columns=[f'u{i}' for i in range(n)];units=columns+[rng.choice(columns) for _ in range(rng.randint(0,6))];rng.shuffle(units);training=[' '.join(''.join(rng.choice(alphabet) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(0,6))];model=fit_prior(training,2,alphabet+[' ']);matrix=MatrixSpacePrior(model);exact={};keyrows=[]
    for key in permutations(range(A),n):
        text=decoded(units,alphabet,columns,key);renderings=enumerate_renderings(text,model);rec=result_from_rows(renderings)['marginal_probability'];value=Fraction(int(rec['numerator']),int(rec['denominator']));exact[key]=value;error=abs(matrix.log_mass(text)-(math.log(value.numerator)-math.log(value.denominator)));assert error<1e-10;matrixerror=max(matrixerror,error);keyrows.append(dict(key_indices=list(key),projected_text=text,exact_marginal=rec,renderings=len(renderings)));key_count+=1;rendering_count+=len(renderings)
    result=search_space_aware(units,alphabet,model,701000+ci,3,120);audit=replay_space(units,alphabet,model,result);retained={tuple(c['key_indices']) for c in result['retained_candidates']};best=max(exact[k] for k in retained);globalbest=max(exact.values());true_best={k for k in retained if exact[k]==best};possible={tuple(c['key_indices']) for c in result['possible_best_retained']};assert true_best<=possible
    if len(possible)==1:assert possible==true_best
    success=best==globalbest;found_count+=int(success);proposal_count+=audit['proposal_count'];replayerror=max(replayerror,audit['maximum_log_delta_discrepancy']);cases.append(dict(case=ci,alphabet=alphabet,units=units,training_strings=training,model=model,all_keys_exact_marginals=keyrows,search_result=result,independent_replay=audit,best_retained_exact=fraction_record(best),global_exhaustive_best=fraction_record(globalbest),found_global_optimum=success,all_exact_best_retained_in_interval_frontier=True))
timing_model=fit_prior(['AB C A','BC AB'],2,list('ABC '));timings=[]
for length in [256,1024]:
    text=('ABC'*((length+2)//3))[:length];prior=SoftBoundaryPrior(timing_model);start=time.perf_counter()
    for _ in range(100):value=prior.log_mass(text)
    timings.append(dict(length=length,calls=100,seconds=time.perf_counter()-start,last_log_mass=value,synthetic_pattern='ABC_cycle',local_timing_not_benchmark=True))
out=Path('results/E701/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases_exact_maps_and_search_traces.jsonl.gz',cases);dump(out/'matrix_qualification.json',dict(cases=1024,maximum_log_error=matrixerror,uniform_stresses=stress,independent_two_state_matrix=True));dump(out/'local_timing_probes.json',dict(model=timing_model,probes=timings));dump(out/'summary.json',dict(all_complete=True,fixtures=27,cases=512,full_keys=key_count,exhaustive_renderings=rendering_count,search_proposals=proposal_count,global_optimum_found_cases=found_count,global_optimum_missed_cases=512-found_count,maximum_matrix_log_error=matrixerror,maximum_replay_delta_discrepancy=replayerror,all_retained_exact_best_keys_in_conservative_frontiers=True,sourcefree_only=True,no_global_optimum_claim_for_future_inputs=True));print(load(out/'summary.json'));print(timings)
