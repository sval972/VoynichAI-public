"""Qualify parameter-free endpoint transport and apply existing standing grant."""
import sys,time,unittest,subprocess,json,gzip
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1164_io import *
from src.statistics.prefix_count_authority import PROJECTION
from src.statistics import prefix_count_separability as u
from tools.prepare_E1163 import invented

def main():
    assert not (R/APPLICATION).exists() and not (R/'results/E1164/v1').exists()
    suite=unittest.TestSuite()
    for pat in ('test_prefix_count_separability.py','test_prefix_count_transport.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pat))
    test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful()
    timings={};sizes={};outputs={}
    for name,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();answers=[];size=0
        def gate():
            if time.monotonic()-start>240:raise TimeoutError('Invented-only admission gate')
        try:
            for vi,total in enumerate((307,702)):
                ps=invented(total,17);assert u.readiness(ps)['ready'];ans=u.reference(ps,1164998+vi,audit,gate)
                size+=len(gzip.compress(json.dumps(ans,separators=(',',':')).encode(),mtime=0));answers.append(ans)
            gate();assert size<32*1024**2
        except BaseException as e:
            write('data/metadata/E1164_qualification_original_partial.json',dict(type=type(e).__name__,message=str(e),phase=name,seconds=time.monotonic()-start,original_partial=True,protected_reads_or_hashes=0));raise
        timings[name]=time.monotonic()-start;sizes[name]=size;outputs[name]=answers;print(name,'invented1009line forecast',round(timings[name],3),size,flush=True)
    assert outputs['producer']==outputs['auditor']
    write('data/metadata/E1164_qualification.json',dict(tests=test.testsRun,feasible=True,phase_forecasts_seconds=timings,compressed_reference_bytes=sizes,protected_reads_or_hashes=0,admission_seconds=240,hard_seconds=300))
    protocol='experiments/E1164_PREFIX_COUNT_VAL_TRANSPORT_PROTOCOL.md';grant=load(GRANT)
    write(MODEL,dict(parameter_free=True,newfit=False,observable='word2_length_fullK_literalpage',margin_r=.10,rank_limit=.05,permutations=1999,seeds=[1164000,1164001],bindings={p:sha(p) for p in ['experiments/E1163_PREFIX_COUNT_SEPARABILITY_PROTOCOL.md','reports/E1163_PREFIX_COUNT_SEPARABILITY_REPORT.md','src/statistics/prefix_count_separability.py']}))
    code=['src/statistics/prefix_count_separability.py','src/statistics/prefix_count_transport.py','src/statistics/prefix_count_authority.py','src/statistics/shared_count_transport.py','src/statistics/shared_word_extent.py','tools/E1135_oracle.py','tools/E1164_io.py','tools/E1164_work.py','tools/prepare_E1164.py','tools/prepare_E1163.py','tools/E1163_io.py','tools/E1151_io.py','tools/audit_E1141.py','tests/test_prefix_count_separability.py','tests/test_prefix_count_transport.py']
    write(CODE,dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_protected_read=True))
    meta=[protocol,GRANT,'data/metadata/folio_split.json','data/metadata/E1164_qualification.json','results/E1163/manifest.json','reports/RESEARCH_CYCLE14_SYNTHESIS_20261031.md','reports/E1117_UNSEEN_BASE_TRANSPORT_PARTIAL_REPORT.md','reports/E1156_INVARIANT_SHAPE_VAL_TRANSPORT_REPORT.md','reports/E1161_COUNT_COHORT_VAL_TRANSPORT_REPORT.md','data/metadata/E1158_exposure_log.json','data/metadata/E1161_exposure_log.json','logs/research_run_20261026/E1164_ZL_history.json','logs/research_run_20261026/E1164_IT_history.json']
    p=dict(protocol_sha256=sha(protocol),sources=grant['sources'],groups=grant['groups'],pages=grant['pages'],projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,phase_seconds=300,output_cap_bytes=32*1024**2,bindings={p:sha(p) for p in meta},protected_reads_or_hashes=0,source_history='UNKNOWN_INDEX_manual_completed_scopes_reviewed');write(PREP,p)
    for args,name in [([], 'producer'),(['--audit'],'auditor')]:
        result=subprocess.run([sys.executable,'-B','-X','utf8','tools/E1164_work.py',*args],cwd=R,capture_output=True,text=True)
        write(f'logs/research_run_20261026/E1164_missing_application_{name}.json',dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr))
        assert result.returncode and 'PermissionError' in result.stderr and not (R/'results/E1164/v1').exists() and not (R/'data/metadata/E1164_preregistration.json').exists()
    app=dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',utc=datetime.now(timezone.utc).isoformat(),standing_grant_sha256=sha(GRANT),original_human_instruction=grant['human_instruction'],original_question_item_id=grant['question_item_id'],not_a_new_human_reply=True,protocol_sha256=p['protocol_sha256'],code_freeze_sha256=sha(CODE),model_freeze_sha256=sha(MODEL),projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,**{k:p[k] for k in ('sources','groups','pages')})
    write(APPLICATION,app);assert authorize()[1]==app
    write('results/E1164_preparation/complete.json',dict(status='READY_STANDING_AUTHORITY_APPLIED',tests=test.testsRun,missing_application_real_entries_refused=True,protected_reads_or_hashes=0,new_human_reply_or_question=False,forecasts_seconds=timings))
    print('E1164READY frozen standing application/no protected hash/body',flush=True)
if __name__=='__main__':main()
