"""Source-free qualification then prospective freeze; never reads query frames."""
import sys,time,math,unittest,ast
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1165_io import *
from src.statistics import binary_word_recombination as prod
from tools import binary_recombination_oracle as other

def main():
    assert not (R/REG).exists() and not (R/'results/E1165/v1').exists()
    suite=unittest.TestSuite()
    for pat in ('test_binary_word_recombination.py','test_boundary_preserving_edits.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pat))
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful()
    for path in ('tools/E1165_work.py','tools/E1165_io.py'):ast.parse((R/path).read_text())
    alphabet=tuple(chr(97+i) for i in range(25))
    def form(i):
        digits=[];value=i
        for _ in range(3):digits.append(alphabet[value%25]);value//=25
        return (''.join(digits)+'abcdefghijklmnopqrstuvwxy'*3)[:2+i%63]
    donors=[form(i) for i in range(2000)];assert len(set(donors))==2000 and max(map(len,donors))==64
    queries=[donors[i%2000] if i%2 else 'b'+donors[i%2000][1:] for i in range(25000)];timings={}
    for name,module,arrays in [('producer',prod,61.3865),('auditor',other,41.7279)]:
        t=time.monotonic();mem=module.PartModel(Counter(donors));mem.snapshot();mem.novelty()
        build=time.monotonic()-t;t=time.monotonic()
        for w in queries:mem.score(w);mem.copy_log(w)
        scoring=time.monotonic()-t;t=time.monotonic();rate=module.IntegratedRate()
        for i in range(5000):rate.add(-math.inf if i%3==0 else (1.2 if i%3==1 else -.4))
        value=rate.log_integral();rate_seconds=time.monotonic()-t
        forecast=arrays+20*build+scoring+16*rate_seconds
        timings[name]=dict(build_2000type_max64_seconds=build,score_25000_seconds=scoring,rate_5000_seconds=rate_seconds,rate_log_integral=value,qualified_array_allowance_seconds=arrays,forecast_seconds=forecast)
        print(name,'invented-only forecast',round(forecast,3),flush=True)
    feasible=all(t['forecast_seconds']<750 for t in timings.values());write('data/metadata/E1165_qualification.json',dict(tests=tests.testsRun,invented_only=True,native_reads_or_hashes=0,timings=timings,feasible=feasible,phase_gate_seconds=750,hard_phase_seconds=900))
    if not feasible:print('E1165PARKED_COST no native',flush=True);return
    assert abs(timings['producer']['rate_log_integral']-timings['auditor']['rate_log_integral'])<1e-8
    protocol='experiments/E1165_BINARY_WORD_RECOMBINATION_PROTOCOL.md';code=['tools/prepare_E1165.py','tools/E1165_io.py','tools/E1165_work.py','src/statistics/binary_word_recombination.py','tools/binary_recombination_oracle.py','tests/test_binary_word_recombination.py','tests/test_boundary_preserving_edits.py','src/statistics/boundary_preserving_edits.py','tools/boundary_edit_oracle.py','src/statistics/wholeword_cache.py','tools/E1133_word_oracle.py','src/statistics/full_line_carry.py','tools/E1153_oracle.py','src/statistics/word_budget_sampling.py','tools/E1131_sampling_oracle.py','src/statistics/eligible_line.py','tools/E1124_line_oracle.py','tools/E1128_count_oracle.py','src/statistics/persistent_profiles.py','tools/E1142_profile_oracle.py','src/statistics/profile_joint_generation.py','tools/E1144_oracle.py','src/statistics/continuous_line.py','tools/audit_E1141.py','tools/E1151_io.py']
    write('data/metadata/E1165_code_freeze.json',dict(bindings={p:sha(p) for p in code},before_native_frames=True,tests=tests.testsRun))
    meta=[protocol,'data/metadata/E1165_code_freeze.json','data/metadata/E1165_qualification.json','data/metadata/E1165_prefreeze_invented_length_correction.json','logs/research_run_20261026/E1165_initial_bad_invented_length_helper.py','data/metadata/folio_split.json','data/metadata/E1151_model_freeze.json','data/metadata/E1153_preregistration.json','data/metadata/E1159_exposure_log.json','results/E1134/manifest.json','results/E1153/manifest.json','logs/research_run_20261026/E1165_ZL_frame_history.json','logs/research_run_20261026/E1165_IT_frame_history.json','reports/E1133_WHOLEWORD_CACHE_REPORT.md','reports/E1159_BOUNDARY_PRESERVING_EDIT_REPORT.md','reports/E1137_LOCAL_TRANSITION_RECURRENCE_REPORT.md','reports/E009_SURFACE_MODELS_REPORT.md']
    bindings={p:sha(p) for p in meta};bindings.update(load('data/metadata/E1165_code_freeze.json')['bindings']);bindings.update(load('data/metadata/E1151_model_freeze.json')['bindings'])
    write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_native_query_body_or_checksum=True,sources=SOURCES,producer_passes_per_file=1,auditor_passes_per_file=1,bindings=bindings,fit_groups=load('data/metadata/E1153_preregistration.json')['fit_groups'],phase_seconds=900,output_cap_bytes=128*1024**2,coefficient_update_cap=250000000,rate_degree_cap=5000,old_closed_scopes_unchanged=True))
    assert authorize()['sources']==SOURCES;print('E1165READY no native source read/hash',flush=True)
if __name__=='__main__':main()
