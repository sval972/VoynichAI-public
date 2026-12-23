"""Full owned qualification then exact standing-grant application; no native I/O."""
import sys,time,json,gzip,subprocess,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1179_io as io,E1179_oracle as audit_engine
from tools.E1179_owned import data as owned_data
from tools.E1179_work import evaluate
from src.statistics import tail_space_transport as producer
OUT='results/E1179_preparation';PROTOCOL='experiments/E1179_TAIL_HIDDEN_SPACE_TRANSPORT_PROTOCOL.md'

def main():
    assert not (R/OUT).exists() and not (R/io.REG).exists() and not (R/io.APP).exists() and not (R/io.OUT).exists()
    result=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_tail_space_transport','-v'],capture_output=True,text=True,encoding='utf8');log='logs/research_run_20261026/E1179_scientific_checks.txt';(R/log).write_text(result.stdout+result.stderr,encoding='utf8');assert result.returncode==0,result.stderr
    data=owned_data();inputs={};io.write(f'{OUT}/models.json.gz',dict(models=data['models'],owned_only=True),True);io.write(f'{OUT}/geometry.json',data['geometry']);io.write(f'{OUT}/scope_split.json',dict(scope=data['scope'],split=data['split'],owned_only=True))
    for key in ('packets','io_packets'):
        inputs[key]={}
        for v,lines in data[key].items():
            path=f'{OUT}/{key}_{v}.jsonl.gz';q=R/path
            with q.open('xb') as f:f.write(gzip.compress(b''.join(lines),mtime=0))
            inputs[key][v]=dict(path=path,sha256=io.sha(path),records=len(lines),owned_only=True)
    io.write(f'{OUT}/owned_input_manifest.json',inputs);del data
    timings={};sizes={};charged=16*1024**2+sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())
    def owned_lines(packet):
        assert packet['owned_only'] and packet['path'].startswith(OUT+'/');b=(R/packet['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==packet['sha256'];raw=gzip.decompress(b);assert len(raw)<=64*1024**2;return raw.splitlines(keepends=True)
    for phase,audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();active=None;phasebytes=0
        def budget():assert time.monotonic()-start<900 and charged<128*1024**2,'Frozen phase/output cap'
        def output(path,x):
            nonlocal charged,phasebytes
            if audit:io.near(x,io.readgz(f'{OUT}/producer/{path}'),path)
            target=f'{OUT}/{phase}/{path}';io.write(target,x,True);size=(R/target).stat().st_size;charged+=size;phasebytes+=size;budget()
        def progress(x):
            nonlocal active
            active=x
        try:
            scope=io.load(f'{OUT}/scope_split.json');models=io.readgz(f'{OUT}/models.json.gz')['models'];engine=audit_engine if audit else producer
            # Additional full I/O-envelope projection included in measured cost.
            for v in io.VIEWS:output(f'{v}/IO_envelope_projection.json.gz',engine.project(owned_lines(inputs['io_packets'][v]),scope['scope'],scope['split'],io.ALPHABET))
            summary=evaluate(models,{v:owned_lines(inputs['packets'][v]) for v in io.VIEWS},scope['scope'],scope['split'],audit,output,budget,progress);assert len(summary['configurations'])==2;output('summary.json.gz',summary);timings[phase]=time.monotonic()-start;sizes[phase]=phasebytes;io.write(f'{OUT}/{phase}_complete.json',dict(seconds=timings[phase],owned_only=True,complete_run=True,compressed_outputs_bytes=phasebytes));print('E1179 OWNED',phase,timings[phase],flush=True)
        except BaseException as ex:
            if active:io.write(f'{OUT}/{phase}_original_active_partial.json.gz',active,True)
            io.write(f'{OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),owned_only=True,seconds=time.monotonic()-start,original_partial=True));raise
    forecasts={phase:1.5*(t+30) for phase,t in timings.items()};projected=2*max(sizes.values())+16*1024**2
    qual=dict(study='E1179',owned_only=True,scientific_checks=7,fullsize_lines=1009,visible_glyphs=37524,groups_per_view=17,views=2,io_envelope_records=37524,max_G=4096,max_original_K=64,all_20_component_coefficients_leaf_count_class_fold_mixtures_draws_compared=True,protected_and_original_TRAIN_parameter_hashes_or_reads=0,phase_seconds=timings,forecast_seconds=forecasts,projected_output_bytes=projected,admission_seconds=750,hard_seconds=900,output_cap_bytes=128*1024**2,feasible=all(x<=750 for x in forecasts.values()) and projected<=128*1024**2)
    io.write('data/metadata/E1179_qualification.json',qual)
    if not qual['feasible']:print('E1179 PARKED_COST',flush=True);return
    previous=io.load('data/metadata/E1178_preregistration.json');paths=set(previous['bindings'])
    paths.update(['src/statistics/tail_space_transport.py','tools/E1179_oracle.py','tools/E1179_io.py','tools/E1179_owned.py','tools/E1179_work.py','tools/prepare_E1179.py','tests/test_tail_space_transport.py','src/statistics/noninitial_transport.py','src/statistics/noninitial_projection.py','src/statistics/shared_count_transport.py','src/statistics/profile_joint_generation.py','src/statistics/persistent_profiles.py','src/statistics/shared_word_extent.py','tools/E1151_oracle.py','tools/E1135_oracle.py','tools/E1150_oracle.py','tools/E1142_profile_oracle.py','tools/E1144_oracle.py',PROTOCOL,log,'data/metadata/E1179_qualification.json','data/metadata/E1179_model_source_history.json','data/metadata/E1179_ZL_source_history.json','data/metadata/E1179_IT_source_history.json',io.STANDING,'results/E1178/audit.json','data/metadata/E1178_exposure_and_closure.json','reports/E1178_TAIL_HIDDEN_SPACES_REPORT.md','logs/research_run_20261026/E1179_PROTOCOL_before_resource_clarification.md'])
    bindings={p:io.sha(p) for p in sorted(paths)};io.write(io.CODE,dict(bindings=bindings,model_source={io.MODEL:io.SOURCES[io.MODEL]},protected_sources=io.PROTECTED,scope='E1179',before_original_body_read=True))
    standing=io.load(io.STANDING);protocol_sha=io.sha(PROTOCOL);standing_sha=io.sha(io.STANDING);code_sha=io.sha(io.CODE)
    application=dict(status='APPLIED_EXISTING_STANDING_HUMAN_GRANT',human_instruction=standing['human_instruction'],question_item_id=standing['question_item_id'],standing_sha256=standing_sha,protocol_sha256=protocol_sha,code_freeze_sha256=code_sha,protected_sources=io.PROTECTED,model_source={io.MODEL:io.SOURCES[io.MODEL]},groups=io.GROUPS,pages=io.PAGES,producer_passes_per_file=1,auditor_passes_per_file=1,new_human_reply=False,no_scope_expansion=True,old_source_passes_still_closed=True)
    io.write(io.APP,application);bindings.update({io.CODE:code_sha,io.APP:io.sha(io.APP)})
    io.write(io.REG,dict(study='E1179',status='FROZEN_BEFORE_PROTECTED_HASH_READ',sources=io.SOURCES,protected_sources=io.PROTECTED,groups=io.GROUPS,pages=io.PAGES,passes_per_file=dict(producer=1,auditor=1),qualification=qual,bindings=bindings,protocol_sha256=protocol_sha,standing_sha256=standing_sha,code_freeze_sha256=code_sha,standing_authority_applied=True,new_human_reply=False,old_scopes_unchanged=True,source_history='UNKNOWN/manual known E1111/16/17partial/1135/1151/53 and TRAINmodel reuse; reusedVALnotpristine'))
    io.authorize();print('E1179 READY under existing standing grant',qual,flush=True)
if __name__=='__main__':main()
