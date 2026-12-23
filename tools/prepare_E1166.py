"""Source-free D/conservation and bounded decode benchmark, no native payload I/O."""
import sys,time,unittest,json,gzip,ast
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1166_io import *
from src.statistics import local_composition_position as u

def main():
    assert not (R/REG).exists() and not (R/'results/E1166/v1').exists()
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_local_composition_position.py'));assert test.wasSuccessful()
    for p in ('tools/E1166_work.py','tools/E1166_io.py'):ast.parse((R/p).read_text())
    line='abcdefghij klmnopqrst uvwxyabcde fghijklmno pqrstuvwxy abcdefghij klmnopqrst uvwxyabcde fghijklmno'
    raw=json.dumps(dict(records=[dict(line=line,unused_edge_ids=list(range(256)),source_index=i) for i in range(2000)]),separators=(',',':')).encode();compressed=gzip.compress(raw,mtime=0);timings={}
    for name,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic()
        for _ in range(88023):u.validate(line,line,audit)
        linecost=time.monotonic()-start;start=time.monotonic()
        for _ in range(4):obj=json.loads(gzip.decompress(compressed));assert len(obj['records'])==2000
        decode=(time.monotonic()-start)/4;forecast=linecost+decode*(2*1024**3/len(raw))
        timings[name]=dict(invented_line_characters=len(line),checks=88023,line_seconds=linecost,decode_benchmark_bytes=len(raw),decode_seconds=decode,forecast_seconds=forecast)
        print(name,'invented D/conservation +2GiBdecode forecast',round(forecast,3),flush=True)
    size=88023*200+2257*1024;feasible=all(t['forecast_seconds']<=240 for t in timings.values()) and size<32*1024**2
    write('data/metadata/E1166_qualification.json',dict(tests=test.testsRun,feasible=feasible,invented_only=True,native_payload_reads_or_hashes=0,timings=timings,forecast_output_bytes=size,admission_seconds=240,hard_seconds=300))
    if not feasible:print('E1166PARKED_COST nativeabsent',flush=True);return
    protocol='experiments/E1166_LOCAL_COMPOSITION_POSITION_PROTOCOL.md';code=['src/statistics/local_composition_position.py','tools/E1166_io.py','tools/E1166_work.py','tools/prepare_E1166.py','tests/test_local_composition_position.py','tools/E1151_io.py','tools/audit_E1141.py']
    write('data/metadata/E1166_code_freeze.json',dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_native_payload_hash_read=True))
    meta=[protocol,LIST,'data/metadata/E1166_code_freeze.json','data/metadata/E1166_qualification.json','data/metadata/folio_split.json','data/metadata/E1137_exposure_log.json','data/metadata/E1165_exposure_log.json','results/E1137/production_output_freeze.json','results/E1137/audit.json','results/E1165/production_output_freeze.json','results/E1165/audit.json','reports/E1137_LOCAL_TRANSITION_RECURRENCE_REPORT.md','reports/E1141_FREE_POSITIONAL_ADEQUACY_REPORT.md','reports/E1143_PROFILE_JOINT_GENERATION_REPORT.md','logs/research_run_20261026/E1166_typeclass_parent_history.json','logs/research_run_20261026/E1166_observed_parent_history.json']
    write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_native_payload_hash_or_read=True,sources=load(LIST)['sources'],producer_passes_per_file=1,auditor_passes_per_file=1,bindings={p:sha(p) for p in meta+code},no_original_input_or_sampler_access=True,old_C_outcome_unchanged=True,phase_seconds=300,output_cap_bytes=32*1024**2))
    authorize();print('E1166READY392TRAINoutputs unopened/unhashed',flush=True)
if __name__=='__main__':main()
