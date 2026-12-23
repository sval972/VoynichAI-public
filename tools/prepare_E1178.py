"""Complete full-sized invented-only qualification before native payload access."""
import sys,time,subprocess,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1178_io as io
from tools.E1178_owned import full_data
from tools.E1178_work import evaluate
OUT='results/E1178_preparation'

def main():
    assert not (R/OUT).exists() and not (R/io.OUT).exists() and not (R/io.REG).exists()
    checks=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_tail_hidden_spaces','-v'],capture_output=True,text=True,encoding='utf8');log='logs/research_run_20261026/E1178_scientific_checks.txt';(R/log).write_text(checks.stdout+checks.stderr,encoding='utf8');assert checks.returncode==0,checks.stderr
    data=full_data();io.write(f'{OUT}/owned_inputs.json.gz',data,True);timings={};sizes={};charged=16*1024**2+(R/OUT/'owned_inputs.json.gz').stat().st_size
    for phase,is_audit in [('producer',False),('auditor',True)]:
        start=time.monotonic();active=None;phase_bytes=0
        def budget():assert time.monotonic()-start<900 and charged<128*1024**2,'Frozen complete phase or output cap'
        def output(path,x):
            nonlocal charged,phase_bytes
            if is_audit:io.near(x,io.readgz(f'{OUT}/producer/{path}'),path)
            target=f'{OUT}/{phase}/{path}';io.write(target,x,True);size=(R/target).stat().st_size;charged+=size;phase_bytes+=size;budget()
        def progress(x):
            nonlocal active
            active=x
        try:
            # Load/validate full owned source packet inside the measured phase.
            packet=io.readgz(f'{OUT}/owned_inputs.json.gz');support={v:io.validate_frame(rows,packet['split'],packet['folds'],io.ALPHABET) for v,rows in packet['frames'].items()};output('source_support.json.gz',support)
            summary=evaluate(packet['frames'],packet['models'],packet['fit_groups'],is_audit,output,budget,progress);output('summary.json.gz',summary)
            timings[phase]=time.monotonic()-start;sizes[phase]=phase_bytes;io.write(f'{OUT}/{phase}_complete.json',dict(seconds=timings[phase],compressed_outputs_bytes=phase_bytes,owned_only=True,complete_run=True));print('E1178 OWNED',phase,timings[phase],flush=True)
        except BaseException as ex:
            if active:io.write(f'{OUT}/{phase}_original_active_partial.json.gz',active,True)
            io.write(f'{OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,owned_only=True,original_partial=True));raise
    forecasts={phase:1.5*(s+30) for phase,s in timings.items()};projected=2*max(sizes.values())+16*1024**2
    q=dict(study='E1178',scientific_checks=6,owned_only=True,fullsize=True,lines=2257,words=19933,groups=88,alphabet=list(io.ALPHABET),K_limit_exercised=64,word_length_limit_exercised=64,all_final_coefficients_and_line_group_filters_bootstraps_agree=True,native_payload_hashes_or_reads=0,owned_analytic_normalizers_independently_tested=True,phase_seconds=timings,forecast_seconds=forecasts,projected_output_bytes=projected,admission_seconds=750,hard_seconds=900,output_cap_bytes=128*1024**2,feasible=all(x<=750 for x in forecasts.values()) and projected<=128*1024**2)
    io.write('data/metadata/E1178_qualification.json',q)
    if not q['feasible']:print('E1178 PARKED_COST',flush=True);return
    original=io.load('data/metadata/E1176_v2_preregistration.json');paths=list(original['bindings'])
    paths+=['src/statistics/tail_hidden_spaces.py','tools/E1177_oracle.py','tools/E1177_owned.py','src/statistics/hidden_spaces.py','tools/E1178_oracle.py','tools/E1178_io.py','tools/E1178_work.py','tools/E1178_owned.py','tools/prepare_E1178.py','tests/test_tail_hidden_spaces.py','src/statistics/emission_main_effect.py','tools/E1149_oracle.py','experiments/E1178_TAIL_HIDDEN_SPACES_PROTOCOL.md','experiments/20261101_CYCLE20_HIDDEN_SPACE_DECISION.md','data/metadata/E1178_qualification.json','data/metadata/E1178_model_source_history.json','data/metadata/E1178_ZL_source_history.json','data/metadata/E1178_IT_source_history.json',log]
    io.write(io.REG,dict(study='E1178',sources=io.SOURCES,passes_per_file=dict(producer=1,auditor=1),fit_groups=original['fit_groups'],qualification=q,bindings={p:io.sha(p) for p in sorted(set(paths))},status='FROZEN_BEFORE_NEW_NATIVE_PARAMETER_FRAME_HASH_READ',old_source_scopes_unchanged=True,no_original_teacher_or_nested_binding_access=True,source_history='UNKNOWN/manual known E1151/1165/1176 original and exact-exception reuse; new target/E1177positive source reuse; new six passes/new missing-information target, no pristine claim'))
    io.authorize();print('E1178 READY',q,flush=True)
if __name__=='__main__':main()
