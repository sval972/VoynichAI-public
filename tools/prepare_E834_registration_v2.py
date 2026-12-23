from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
pages={'E822':[25],'E824':[29,30,31,32,33,34],'E826':[16,31],'E830':[46,51,52],'E831':[57,59],'E832':[61,67,68],'E833':[69,70,71]}
inputs=[]
for scope,values in pages.items():
 for page in values:inputs.append(f'results/{scope}/v1/observations/{page:02}_observation.json')
 inputs += [f'results/{scope}/v1/independent_audit.json',f'results/{scope}/report_artifact_manifest.json']
for scope in ['E824','E831','E832','E833']:inputs.append(f'results/{scope}/v1/observations/instruction_decision.json')
inputs.append('results/E826/v1/observations/form_decision.json')
inputs += ['experiments/E834_REGISTRATION_PATH_ADDENDUM_v2.md','tools/prepare_E834_registration.py','logs/storage_resume_2026_10_03/E834_registration_v1.log','logs/storage_resume_2026_10_03/E834_registration_v1_guard.json']
protocol='experiments/E834_WILLIS_READINESS_AUDIT_PROTOCOL.md'
assert all((R/p).is_file() for p in inputs),[p for p in inputs if not (R/p).is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),source_record_inputs=inputs,known_source_informed=True,before_new_implementation_and_actual_comparison=True,no_new_raw_body_parse_or_view=True,requirement_ids=[f'R{i:02}' for i in range(1,11)],expected_physical_readiness='NOT_READY',expected_inverse_native_readiness='NOT_READY',bindings={p:sha(p) for p in inputs+[protocol,'tools/prepare_E834_registration_v2.py','tools/build_E834_registration_v2.py']})
with (R/'data/metadata/E834_preregistration.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
for p in ['EXPERIMENTS.md','HYPOTHESES.md','experiments/ROADMAP.md']:
 with (R/p).open('ab') as f:f.write(('\n## E834\n\nREGISTERED: ten source-bound physical-control readiness requirements from existing1602records, no new page/body/native/protected access. Predict missing physical inventory/derivations/lineinitial carrier and inverse vocabulary; permitted encoder policy choices are not historical uniqueness requirements. Separate checker/source-free negative cases/actual guarded chronology/freeze before comparison. E833stop73/E831-E832nulls/E829P0partial unchanged. [Protocol]('+('../' if p.startswith('experiments/') else '')+protocol+').\n').encode())
print('E834 registered from existing records; no new analysis or source exposure.')
