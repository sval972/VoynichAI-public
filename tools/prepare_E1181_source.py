"""Owned-only source-operation qualification and standing application freeze."""
import sys,time,gzip,json,subprocess,contextlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1181_io as io,E1181_owned as owned
from tools.E1181_source import extend
from src.statistics.count_hidden_transport import project
OUT=io.BASE+'/source_qualification'

def main():
    assert not (R/OUT).exists() and not (R/io.BASE/'source').exists()
    tests=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_count_hidden','tests.test_count_hidden_pipeline','tests.test_count_hidden_transport','-v'],capture_output=True,text=True,encoding='utf8');log='logs/research_run_20261026/E1181_scientific_checks.txt';(R/log).write_text(tests.stdout+tests.stderr,encoding='utf8');assert tests.returncode==0,tests.stderr
    model=OUT+'/owned_models.json.gz';io.write(model,dict(models=owned.models()),True);sources={model:io.sha(model)}
    for v,N in zip(io.VIEWS,(307,702)):
        path=OUT+f'/{v}_owned_ledger.jsonl.gz';q=R/path
        with q.open('xb') as dest:
            with gzip.GzipFile(fileobj=dest,mode='wb',mtime=0) as f:
                for row in owned.ledger(N):f.write(row)
        sources[path]=io.sha(path)
    timings={};charged=16*1024**2+sum((R/p).stat().st_size for p in sources);sizes={};active=None
    for phase,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();reader=None
        def budget():assert time.monotonic()-start<900 and charged<128*1024**2,'Owned source-operation cap'
        def progress(x):
            nonlocal active
            active=x
        try:
            reader=io.Reader('source_qualification',phase,dict(sources=sources));ms=reader.read(model)['models'];frames={};scope=dict(groups=io.GROUPS,pages=io.PAGES)
            for v in io.VIEWS:
                path=OUT+f'/{v}_owned_ledger.jsonl.gz';b=reader.buffer(path);raw=gzip.decompress(b);assert len(raw)<=64*1024**2;reader.total+=len(raw);assert reader.total<=256*1024**2;frames[v]=project(iter(raw.splitlines(keepends=True)),scope,owned.split(),io.ALPHABET,audit);support=io.validate_G(frames[v],scope,owned.split());assert support['max_glyphs']==4096;budget()
            extended,diagnostics=extend(ms,{v:4097 for v in io.VIEWS},audit,budget,progress);obj=dict(owned_only=True,frames=frames,models=extended)
            if audit:io.near(obj,io.readgz(OUT+'/producer_outputs.json.gz'))
            target=OUT+'/'+phase+'_outputs.json.gz';io.write(target,obj,True);charged+=(R/target).stat().st_size;io.write(OUT+'/'+phase+'_diagnostics.json.gz',diagnostics,True);charged+=(R/(OUT+'/'+phase+'_diagnostics.json.gz')).stat().st_size;budget()
            timings[phase]=time.monotonic()-start;sizes[phase]=charged;io.write(OUT+'/'+phase+'_complete.json',dict(seconds=timings[phase],decoded_bytes=reader.total,sources_read=sorted(reader.seen),owned_only=True));print('E1181 source qualification',phase,timings[phase],flush=True)
        except BaseException as ex:
            if active:io.write(OUT+'/'+phase+'_original_active_partial.json',active)
            io.write(OUT+'/'+phase+'_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,owned_only=True));raise
    forecasts={k:1.5*(v+31) for k,v in timings.items()};q=dict(stage='source',scientific_tests=10,owned_only=True,all1009lines_maximum63noninitialrecords_and4096tailletters=True,all40kernels_extended_from64_to4097=True,phase_seconds=timings,forecast_seconds=forecasts,charged_bytes=charged,feasible=all(x<=750 for x in forecasts.values()) and charged<=128*1024**2,actual_protected_or_TRAIN_parameter_body_hash_reads=0,actual_G_likelihoods=0,final_scientific_cost_gate_still_required=True)
    io.write('data/metadata/E1181_source_qualification.json',q)
    if not q['feasible']:print('E1181 PARKED_SOURCE_COST',q,flush=True);return
    old=io.load('data/metadata/E1180_native_registration.json');paths=set(old['bindings'])|{'src/statistics/count_hidden_transport.py','tools/E1181_io.py','tools/E1181_source.py','tools/E1181_work.py','tools/E1181_owned.py','tools/prepare_E1181_source.py','tests/test_count_hidden_transport.py',io.PROTOCOL,'experiments/20261101_CYCLE22_COUNT_TRANSPORT_DECISION.md','data/metadata/E1181_source_qualification.json',io.STANDING,log,*[f'data/metadata/E1181_{x}_source_history.json' for x in ('model','ZL','IT')]}
    bindings={p:io.sha(p) for p in sorted(paths)};io.check(bindings);code='data/metadata/E1181_code_freeze.json';io.write(code,dict(bindings=bindings,status='ENTIRE_SCIENTIFIC_PIPELINE_FROZEN_BEFORE_PROTECTED_PROJECTION',actual_source_body_hash_reads=0))
    shared=dict(sources=io.ORIGINAL,groups=io.GROUPS,pages=io.PAGES,protocol_sha256=io.sha(io.PROTOCOL),standing_sha256=io.sha(io.STANDING),code_freeze_sha256=io.sha(code));standing=io.load(io.STANDING)
    io.write(io.APP,dict(**shared,status='APPLIED_EXISTING_STANDING_HUMAN_GRANT',new_human_reply=False,human_instruction=standing['human_instruction'],question_item_id=standing['question_item_id'],source_stage_only_no_actual_G_likelihood=True,no_source_role_page_or_external_expansion=True))
    io.write('data/metadata/E1181_source_registration.json',dict(**shared,stage='source',passes_per_file=dict(producer=1,auditor=1),bindings=bindings,qualification=q,source_history='UNKNOWN/manual known E1111/E1116/E1117partial/E1135/E1151/E1161/E1164/E1179 reused VAL; E1180 model parentage; original closures/partials unchanged',status='FROZEN_BEFORE_SOURCE_HASH_READ'))
    io.authorize('source');print('E1181 SOURCE READY',q,flush=True)
if __name__=='__main__':main()
