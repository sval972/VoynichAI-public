from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E795/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_POST_RESPONSE_SHAPE_DIAGNOSTIC' and a['checked_bindings']==22 and a['preview_rows']==11 and a['network_requests']==0
d=read('results/E795/v1/diagnostic.json')['diagnostic'];assert d['bounded_preview_finished'] and d['compact_ASCII_characters']==2572
row=next(r for r in d['rows'] if r['path']=='/node/nodetitle');assert row['kind']=='dict' and row['length']==0
assert [r['length'] for r in d['rows'] if r['path'] in ['/node/node/0/page','/node/node/1/page']]==[190,18]
g=read('logs/storage_resume_2026_10_03/E795_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
x=dict(source_role='Post-response exploratory catalogue shape DEVELOPMENT',network_requests=0,source_bytes=15377,preview_rows=11,preview_characters=2572,diagnostic_read_after_terminal_audit=True,scalar_string_or_pointer_values_exposed=False,page_or_node_label_values_exposed=False,page_array_elements_not_previewed=[190,18],sufficient_old_rejection='EMPTY_OBJECT_NODETITLE_NOT_STRING',old_E794_result_unchanged=True,all_deeper_failures_diagnosed=False,manuscript_body_or_image=False,native_or_protected_body=False,external_peer_review=False)
with (R/'data/metadata/E795_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E795_{name}.json')['bindings'])
note='E795 CLOSED:local post-response schema preview only/zeroGET/11rows/2572compactASCIIchars. Root gates pass; /node/nodetitle is empty object, sufficient E794 non-string rejection; all deeper failures NOT diagnosed. Two page arrays190/18elements remain below preview depth/unread values. 22-binding independent audit PASS/18source-free controls/guards clean. No labels/pointers/images/body/native/protected values. Old E794 NOT_READY unchanged. Next separately register exact empty-object node-label allowance with raw type retained; no coercion or image followup.'
print(seal('E795','reports/E795_RETAINED_STRUCTURE_SHAPE_DIAGNOSTIC_REPORT.md',note,[],'Bounded scalar-free shape diagnosis, no leaf index or historical-content admission',b))
