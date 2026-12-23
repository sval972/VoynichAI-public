from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/E778/v1/independent_audit.json').read_text());assert a['status']=='PASS_SCOPED_RECORD_AND_PIXEL_AUDIT' and a['P1']=='NOT_READY' and 'PARTIAL' in a['P0'] and a['no_component_measurements']
for tag in ['operational_addendum_v1','final_audit_v2']:
    g=json.loads((R/f'logs/storage_resume_2026_10_03/E778_{tag}_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for n in ['preregistration','code_freeze','annotation_freeze','operational_audit_addendum']:b.update(json.loads((R/f'data/metadata/E778_{n}.json').read_text())['bindings'])
note='E778 CLOSED:fixedSchmitzTab2sevenwordregionsNOT_READY:60/63/65marginfail,61uncertified; all7retained,no recrop/measurement.8views/1render288dpi,223560exactcropchannels/21binding auditPASSrecord-and-pixel-only. P0PARTIAL:guardedrecorderCLIreturned2,fullnotepersistedafterfirstcropview; additivecheckerfrozenafter2views/committedbeforeremaining6,originalfailure/checker preserved. No native/protected/newdistinctpage/encoder claim.'
print(seal('E778','reports/E778_SCHMITZ_WORD_REGION_ADMISSION_REPORT.md',note,[], 'Failed supplied-region admission with explicit operational partial gate, not valid whole-word geometry control',b))
