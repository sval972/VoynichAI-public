from pathlib import Path
from fractions import Fraction
import sys,unittest,random,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.exact_char_prior import fit_prior,read_fraction
from src.statistics.soft_boundary_viterbi import SoftBoundaryViterbi
from src.statistics.soft_boundary_prior_v3 import SoftBoundaryPrior
from tools.E703_reverse_boundary_oracle import reverse_viterbi
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E703_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_soft_boundary_viterbi.py');assert suite.countTestCases()==26 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rows=[];fields=['maximum_rendering_probability','best_rendering_count','best_cut_witnesses','admissible_renderings','peak_forward_states']
for c in read('results/E698/v1/QUALIFICATION_V3/all_cases_and_renderings.jsonl.gz'):
    model=c['model'];text=c['observed_letters'];actual=SoftBoundaryViterbi(model).viterbi(text);independent=reverse_viterbi(text,model)
    for field in fields:assert actual[field]==c['producer_exact'][field]==independent[field],field
    rows.append(dict(case=c['case'],model=model,observed_letters=text,adapter_result=actual,independent_reverse_result=independent))
uniform=fit_prior([],2,['A',' ']);stress=[]
for n in [64,4096]:
    actual=SoftBoundaryViterbi(uniform).viterbi('A'*n);independent=reverse_viterbi('A'*n,uniform);expected=Fraction(1,4)**(n+1);assert read_fraction(actual['maximum_rendering_probability'])==expected and actual['best_rendering_count']==1 and actual['best_cut_witnesses']==[[n]]
    for field in fields:assert actual[field]==independent[field]
    stress.append(dict(length=n,model=uniform,adapter_result=actual,independent_reverse_result=independent,uniform_maximum_formula='(1/4)^(n+1)',unique_unspaced=True))
rng=random.Random(703);alphabet=list('ABCDE');training=[' '.join(''.join(rng.choice(alphabet) for _ in range(rng.randint(1,7))) for _ in range(12)) for _ in range(200)];timing_model=fit_prior(training,2,alphabet+[' ']);timings=[]
for n in [64,256]:
    text=('ABCDE'*((n+4)//5))[:n];start=time.perf_counter();full=SoftBoundaryPrior(timing_model).exact(text);full_seconds=time.perf_counter()-start;start=time.perf_counter();adapter=SoftBoundaryViterbi(timing_model).viterbi(text);adapter_seconds=time.perf_counter()-start;independent=reverse_viterbi(text,timing_model)
    for field in fields:assert full[field]==adapter[field]==independent[field]
    timings.append(dict(length=n,full_exact_seconds=full_seconds,viterbi_only_seconds=adapter_seconds,all_maximum_fields_equal=True,full_exact=full,adapter=adapter,reverse=independent,local_timing_not_benchmark=True))
out=Path('results/E703/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_finite_viterbi_cases.jsonl.gz',rows);dump(out/'uniform_stress_cases.json',stress);dump(out/'fixed_synthetic_timing.json',dict(seed=703,training_strings=training,model=timing_model,probes=timings));dump(out/'summary.json',dict(all_complete=True,fixtures=26,cases=len(rows),uniform_stress_cases=2,nonuniform_timing_cases=2,all_maximum_tie_count_and_cut_witness_outputs_equal=True,independent_reverse_oracle_agrees=True,no_total_marginal_computation_in_adapter=True,sourcefree_only=True));print(load(out/'summary.json'));print([dict(length=t['length'],full=t['full_exact_seconds'],adapter=t['viterbi_only_seconds']) for t in timings])
