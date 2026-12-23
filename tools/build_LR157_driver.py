from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/run_LR154.py').read_text(encoding='utf8').replace('LR154','LR157').replace('URLS,CAP,plan,analyze','URLS,CAPS,plan,analyze').replace('per_entity_cap=CAP,total_entity_cap=2*CAP','per_entity_caps=CAPS,total_entity_cap=81920').replace('second_request_requires_first_identity=True','second_request_requires_first_document=True')
needle="analysis.append(value)"
s=s.replace(needle,needle+"\n  if value['ready']:io.local(out+f'/document_{i:02}.txt').open('xb').write(b)")
with (R/'tools/run_LR157.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
s=(R/'tools/LR154_verify.py').read_text(encoding='utf8').replace('LR154','LR157').replace('per_entity_cap=524288,total_entity_cap=1048576','per_entity_caps=[65536,16384],total_entity_cap=81920').replace('second_request_requires_first_identity=True','second_request_requires_first_document=True').replace('bytes_total<=1048576','bytes_total<=81920')
s=s.replace("analyses.append(expected)","analyses.append(expected)\n  if expected['ready']:assert io.local(out+f'/document_{i:02}.txt').read_bytes()==b")
start=s.index(" return dict(P0=")
s=s[:start]+" return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='PINNED_DOCUMENT_BYTES_ONLY' if len(analyses)==2 and all(x['ready'] for x in analyses) else 'NOT_READY_OR_PARTIAL',P2='DOCUMENTARY_REVIEW_PENDING',P3='NO_MODEL_OR_NATIVE_ADMISSION',analyses=analyses,actual_request_starts=len(requests),entity_bytes=bytes_total,all_owned_children_ended=True)\n"
with (R/'tools/LR157_verify.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
for name in ['LR155_reader','record_LR155_reading','prepare_LR155_reading']:
 s=(R/f'tools/{name}.py').read_text(encoding='utf8').replace('LR155','LR157')
 with (R/f'tools/{name.replace("LR155","LR157")}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
