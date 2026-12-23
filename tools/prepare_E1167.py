"""Full invented length-statistic frames, never native output payloads."""
import sys,time,json,gzip,unittest,ast
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1167_io import *
from src.statistics import witness_gap_accounting as u

def invented(total,view):
    samples=[];observed=[];split={}
    def m(first):return dict(K=3,N=8,first=first,last=2,interior_total=6-first,numerator=2*first-6,denominator=1)
    for i in range(total):
        group=f'g{i%(43 if i<682 else 45)}';row=dict(source_index=i+view*10000,locus=f'invented_{i}',page=group+'r',group=group,fold=int(group[1:])%5);split[group]=dict(split='train',pages=[group+'r'])
        observed.append(dict(**row,observed=m(3+(i+view)%2)));samples.append(dict(**row,samples=[m(2+2*((i+r)%2)) for r in range(39)]))
    return dict(rows=samples),observed,split

def main():
    assert not (R/REG).exists() and not (R/'results/E1167/v1').exists()
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_witness_gap_accounting.py'));assert test.wasSuccessful()
    ast.parse((R/'tools/E1167_work.py').read_text());fixtures=[invented(682,0),invented(1575,1)];compressed=[]
    for s,o,split in fixtures:compressed.append((gzip.compress(json.dumps(s).encode(),mtime=0),gzip.compress(json.dumps(o).encode(),mtime=0),split))
    timings={};outputs={};sizes={}
    for name,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();frames=[]
        for vi,(s,o,split) in enumerate(compressed):frames.append(u.validate(json.loads(gzip.decompress(s)),json.loads(gzip.decompress(o)),split,(682,43) if vi==0 else (1575,45)))
        assert u.readiness(*frames)['ready'];tables=[u.calculate(f,audit) for f in frames];result=u.encode(u.decompose(*tables,audit));outputs[name]=result
        size=sum(len(gzip.compress(json.dumps(u.encode(t),separators=(',',':')).encode(),mtime=0)) for t in tables)+len(gzip.compress(json.dumps(result,separators=(',',':')).encode(),mtime=0))
        timings[name]=time.monotonic()-start;sizes[name]=size;assert timings[name]<=240 and size<32*1024**2
        print(name,'invented2257×39accounting',round(timings[name],3),size,flush=True)
    assert outputs['producer']==outputs['auditor']
    write('data/metadata/E1167_qualification.json',dict(tests=test.testsRun,feasible=True,phase_forecasts_seconds=timings,compressed_output_forecasts=sizes,native_payload_reads_or_hashes=0,hard_seconds=300))
    protocol='experiments/E1167_WITNESS_GAP_ACCOUNTING_PROTOCOL.md';code=['src/statistics/witness_gap_accounting.py','tools/E1167_io.py','tools/E1167_work.py','tools/prepare_E1167.py','tests/test_witness_gap_accounting.py','tools/E1151_io.py']
    write('data/metadata/E1167_code_freeze.json',dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_payload_hash_read=True))
    meta=[protocol,'data/metadata/E1167_code_freeze.json','data/metadata/E1167_qualification.json','data/metadata/folio_split.json','results/E1166/production_output_freeze.json','results/E1166/manifest.json','data/metadata/E1166_exposure_log.json','reports/E003_SPACING_REPORT.md','reports/E1166_LOCAL_COMPOSITION_POSITION_REPORT.md','reports/RESEARCH_CYCLE15_SYNTHESIS_20261031.md']+[f'logs/research_run_20261026/E1167_{name}_history.json' for name in ['ZL_samples','ZL_original','IT_samples','IT_original']]
    parent=load('results/E1166/production_output_freeze.json')['bindings']
    for p,h in SOURCES.items():assert parent[p]==h
    write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_native_payload_hash_or_read=True,sources=SOURCES,producer_passes_per_file=1,auditor_passes_per_file=1,bindings={p:sha(p) for p in meta+code},phase_seconds=300,output_cap_bytes=32*1024**2,exploratory_descriptive_only=True,no_subset_adequacy_or_new_model_flag=True))
    authorize();print('E1167READY four new length-only TRAINoutputs unopened/unhashed',flush=True)
if __name__=='__main__':main()
