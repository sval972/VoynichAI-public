from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['code_freeze','v2_code_freeze','v2_output_freeze']:verify_bindings(load('data/metadata/E698_'+n+'.json')['bindings'])
stress=load('results/E698/v1/QUALIFICATION_V2/uniform_stress_cases.json');assert stress['log_error4096']>1e-10
lim=Path('results/E698/v1/V2_LOG_STRESS_LIMITATION.json');assert not lim.exists();dump(lim,dict(v2_exact_cases_and_witnesses_pass=True,v2_long_log_qualified=False,registered_tolerance=1e-10,observed_error=stress['log_error4096'],runner_stress_assertion_wrongly_used=1e-8,no_tolerance_relaxation_allowed=True))
paths=['experiments/E698_V3_NORMALIZED_LOG_CORRECTION.md','tools/prepare_E698_v3_log_fix.py',lim.as_posix()];dest=Path('data/metadata/E698_v3_correction_binding.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_v3_code_and_results=True,exact_model_and_tolerance_unchanged=True))
old=Path('tests/test_soft_boundary_prior_v2.py').read_text(encoding='utf8');new=old.replace('from src.statistics.soft_boundary_prior_v2 import','from src.statistics.soft_boundary_prior_v3 import');regression="""    def test_registered_long_log_tolerance(self):
        p=SoftBoundaryPrior(fit_prior([],2,['A',' ']));actual=p.log_mass('A'*4096);expected=4097*math.log(0.25)+4095*math.log1p(0.25);self.assertLess(abs(actual-expected),1e-10)
""";new=new.replace("if __name__=='__main__':",regression+"if __name__=='__main__':");p=Path('tests/test_soft_boundary_prior_v3.py');assert not p.exists();p.write_text(new,encoding='utf8')
old=Path('tools/run_E698_boundary_qualification_v2.py').read_text(encoding='utf8');new=old.replace('from src.statistics.soft_boundary_prior_v2 import','from src.statistics.soft_boundary_prior_v3 import').replace("'v2_code_freeze']","'v2_code_freeze','v3_code_freeze']").replace('test_soft_boundary_prior_v2.py','test_soft_boundary_prior_v3.py').replace('countTestCases()==26','countTestCases()==27').replace('fixtures=26','fixtures=27').replace('QUALIFICATION_V2','QUALIFICATION_V3').replace('abs(log-formula)<1e-8','abs(log-formula)<1e-10');p=Path('tools/run_E698_boundary_qualification_v3.py');assert not p.exists();p.write_text(new,encoding='utf8')
