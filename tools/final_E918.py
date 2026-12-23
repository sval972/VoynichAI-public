from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E918_io as io
from tools.E918_reference import verify_case
io.permit();io.guard('OP_E918_pipeline_v1')
e=io.read(io.BASE+'/execution.json');cases=io.read('data/metadata/E918_owned_cases.json')['cases'];assert e['all_outer_controllers_ended']
assert len(e['strict_decoder_refusals'])==4 and e['duplicate_pair_list_rejected_before_write']and e['positive_strict_decode']
verifications=[];failure=None
for spec,run in zip(cases,e['controllers']):
 assert spec['name']==run['name']
 try:row=verify_case(spec,io.read(run['terminal']),run['out'])
 except(AssertionError,ValueError,KeyError,TypeError,FileNotFoundError)as err:failure=dict(case=spec['name'],error_type=type(err).__name__);break
 verifications.append(row)
complete=e['all_cases_attempted']and len(verifications)==12 and failure is None
bindings=dict(io.read(io.FREEZE)['bindings']);bindings[io.FREEZE]=io.sha(io.FREEZE)
for p in io.local(io.BASE).rglob('*'):
 if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE'if e['all_cases_attempted']else'PARTIAL_REQUIRED_FIXTURE_STAGE',
 P1='FULL_FINAL_OUTPUT_PATH_MATCHES_OWNED_CASES'if complete else'OWNED_CASE_VERIFICATION_FAILED',prediction_pass=complete,
 cases=verifications,verification_failure=failure,bindings=bindings,all_owned_children_ended=True,owned_fixtures_only=True,
 no_actual_E917_source_replay_or_final_backfill=True,shared_runtime_agent_and_claim_helpers_not_external_review=True))
print('E918 original independent final retained; no real source consumed.')
