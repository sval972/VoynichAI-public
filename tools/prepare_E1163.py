"""Source-free tests and full invented-frame timing before any new query I/O."""
import sys,time,unittest,json,gzip
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1163_io import *
from src.statistics import prefix_count_separability as u

def invented(total,groups):
    # Unequal literal pages, <=31 lines/page; includes singleton and ties.
    rows=[]
    for i in range(total):
        g=i%groups;j=i//groups;pn=j//9
        rows.append(dict(page=f'page_{g}_{pn}',group=f'g{g}',fold=g%5,source_index=i,K=3+(i*7+j)%17,L2=1+(i*3+j*j)%9))
    return u.pages(rows)

def main():
    assert not (R/REG).exists() and not (R/'results/E1163/v1').exists()
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_prefix_count_separability.py'));assert test.wasSuccessful()
    timings={};sizes={};outputs={}
    for phase,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();answers=[];size=0
        def gate():
            if time.monotonic()-start>240:raise TimeoutError('Invented-only 240s admission gate')
        try:
            for vi,(total,groups) in enumerate([(682,43),(1575,45)]):
                ps=invented(total,groups);assert u.readiness(ps)['ready'];ans=u.reference(ps,1163998+vi,audit,gate)
                size+=len(gzip.compress(json.dumps(ans,separators=(',',':')).encode(),mtime=0));answers.append(ans)
            gate();assert size<32*1024**2
        except BaseException as e:
            write('data/metadata/E1163_qualification_original_partial.json',dict(phase=phase,type=type(e).__name__,message=str(e),original_partial=True,seconds=time.monotonic()-start,query_reads_or_hashes=0));raise
        timings[phase]=time.monotonic()-start;sizes[phase]=size;outputs[phase]=answers;print(phase,'invented full frame',round(timings[phase],3),size,flush=True)
    assert outputs['producer']==outputs['auditor']
    write('data/metadata/E1163_qualification.json',dict(feasible=True,tests=test.testsRun,phase_forecasts_seconds=timings,compressed_reference_bytes=sizes,invented_lines=2257,query_reads_or_hashes=0,admission_seconds=240,hard_seconds=300))
    protocol='experiments/E1163_PREFIX_COUNT_SEPARABILITY_PROTOCOL.md'
    # All parent data hashes obtained from metadata only. Never hash query here.
    parent=load('results/E1155/production_output_freeze.json')['bindings'];pt=(R/protocol).read_text()
    for p,h in SOURCES.values():assert parent[p]==h and h in pt
    code=['src/statistics/prefix_count_separability.py','tools/E1163_io.py','tools/E1163_work.py','tools/prepare_E1163.py','tests/test_prefix_count_separability.py','tools/E1151_io.py','tools/audit_E1141.py']
    write('data/metadata/E1163_code_freeze.json',dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_new_query_hash_read=True))
    meta=[protocol,'data/metadata/E1163_code_freeze.json','data/metadata/E1163_qualification.json','data/metadata/folio_split.json','data/metadata/E1155_preregistration.json','data/metadata/E1155_exposure_log.json','data/metadata/E1157_exposure_log.json','results/E1155/manifest.json','results/E1155/production_output_freeze.json','results/E1155/audit.json','logs/research_run_20261026/E1163_ZL_length_history.json','logs/research_run_20261026/E1163_IT_length_history.json']
    write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_new_query_hash_or_read=True,sources={p:h for p,h in SOURCES.values()},producer_passes_per_file=1,auditor_passes_per_file=1,fit_groups=load('data/metadata/E1155_preregistration.json')['fit_groups'],bindings={p:sha(p) for p in meta+code},phase_seconds=300,output_cap_bytes=32*1024**2,seed_by_view=dict(zip(u.VIEWS,[1163000,1163001])),newfit=False))
    authorize();print('E1163READY minimal TRAIN query frames unopened/unhashed',flush=True)
if __name__=='__main__':main()
