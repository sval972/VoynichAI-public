"""Reuse exact sampler qualification on invented45character lines, no native pilot."""
import sys,time,random,json,hashlib,unittest,ast
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1168_io import *
from src.statistics.local_typeclass import LocalTypeclass
from tools.E1137_typeclass_oracle import TypeOracle

def main():
    assert not (R/REG).exists() and not (R/'results/E1168/v1').exists();suite=unittest.TestSuite()
    for pat in ('test_local_typeclass.py','test_uncertain_local_position.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pat))
    test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful();ast.parse((R/'tools/E1168_work.py').read_text())
    line=('aabaacaa '*5).strip()+'a';assert len(line)==45;timings={};digests={};states={}
    for name,cls in [('producer',LocalTypeclass),('auditor',TypeOracle)]:
        start=time.monotonic()
        for _ in range(1050):p=cls(line)
        build=time.monotonic()-start;start=time.monotonic();rng=random.Random(1168999);digest=hashlib.sha256()
        for _ in range(4000):digest.update(json.dumps(p.sample(rng),sort_keys=True,separators=(',',':')).encode())
        draws=time.monotonic()-start;forecast=1.5*(build+draws*40950/4000);digests[name]=digest.hexdigest();states[name]=rng.getstate();timings[name]=dict(build_1050_seconds=build,draw_4000_seconds=draws,forecast_seconds=forecast)
        print(name,'1050build/40950draw forecast',round(forecast,3),flush=True)
    assert digests['producer']==digests['auditor'] and states['producer']==states['auditor']
    size=40950*(len(line)*10+180)+1050*2048+686*256;feasible=all(t['forecast_seconds']<=750 for t in timings.values()) and size<=128*1024**2
    write('data/metadata/E1168_qualification.json',dict(tests=test.testsRun,feasible=feasible,invented_only=True,synthetic_characters=len(line),phase_forecasts=timings,forecast_output_bytes=size,full_4000_sample_digests=digests,native_payload_reads_or_hashes=0,admission_seconds=750,hard_seconds=900))
    if not feasible:print('E1168PARKED_COST nativeabsent',flush=True);return
    protocol='experiments/E1168_UNCERTAIN_LOCAL_POSITION_PROTOCOL.md';code=['src/statistics/uncertain_local_position.py','src/statistics/uncertain_line_counts.py','src/statistics/local_composition_position.py','src/statistics/local_typeclass.py','tools/E1137_typeclass_oracle.py','tools/E1112_word_oracle.py','tools/E1168_io.py','tools/E1168_work.py','tools/prepare_E1168.py','tests/test_local_typeclass.py','tests/test_uncertain_local_position.py','tools/E1151_io.py','tools/audit_E1141.py']
    write('data/metadata/E1168_code_freeze.json',dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_native_source_hash_read=True))
    meta=[protocol,'data/metadata/E1168_code_freeze.json','data/metadata/E1168_qualification.json','data/metadata/folio_split.json','data/metadata/E1152_preregistration.json','data/metadata/E1162_exposure_log.json','data/metadata/E1137_exposure_log.json','results/E1152/production_output_freeze.json','results/E1152/manifest.json','results/E1167/manifest.json','reports/E1162_UNCERTAIN_LINE_COUNT_REPORT.md','reports/E1166_LOCAL_COMPOSITION_POSITION_REPORT.md','reports/E1167_WITNESS_GAP_ACCOUNTING_REPORT.md','logs/research_run_20261026/E1168_variable_frame_history.json']
    scope=load('data/metadata/E1152_preregistration.json')['scope']
    write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_new_source_body_or_hash=True,sources={SOURCE:HASH},producer_passes_per_file=1,auditor_passes_per_file=1,bindings={p:sha(p) for p in meta+code},scope=scope,phase_seconds=900,output_cap_bytes=128*1024**2,no_old_source_or_sampler_entry=True,no_strict_union_or_IT_subset=True))
    authorize();print('E1168READY1050newpolicyclasses/sourceunopened-unhashed',flush=True)
if __name__=='__main__':main()
