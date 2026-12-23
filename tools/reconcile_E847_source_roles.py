"""Operational split reconciliation only; no new scientific experiment or source body."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io
base='results/E847/role_reconciliation';io.local(base).mkdir(exist_ok=False);metadata=io.read('data/metadata/folio_split.json');rows=[]
for label in ['57v','93v']:
 canonical='f'+label;matches=[(k,v) for k,v in metadata.items() if canonical in v['pages']];assert len(matches)==1
 group,row=matches[0];assert row['split'] in ['train','validation','test'];rows.append(dict(source_label=label,canonical_page=canonical,group=group,split=row['split']))
s=io.owned(['pwsh','-NoProfile','-NonInteractive','-File','tools/verify_E847_roles.ps1'],base+'/independent_PS_child',20);io.write(base+'/independent_PS_terminal.json',s);assert s['child_ended'] and s['returncode']==0 and not s['timeout'];q=json.loads(s['stdout']);assert q['rows']==rows and q['metadata_only'] and not q['local_corpus_body_opened']
out=dict(utc=io.now(),scope='Operational source-label-to-split metadata only, not a new empirical result',original_E847_final_unchanged_sha256=io.sha(io.BASE+'/independent_audit.json'),source_exposure_log_sha256=io.sha('data/metadata/E847_exposure_log.json'),split_metadata_path='data/metadata/folio_split.json',split_metadata_sha256=io.sha('data/metadata/folio_split.json'),matching_rule='Literal f prefix only; exact case-sensitive page membership',rows=rows,independent_PowerShell_comparison_equal=True,source_folio_to_actual_local_raw_frame_identity='NOT_VERIFIED',source_assertion_not_independent_foliation_truth=True,all_public_examples_still_quarantined=True,unlocated_specimens_remain_unreconciled=True,feature_design_or_fresh_confirmation_permission=False,native_corpus_text_or_pixels_opened=False,native_role_reassignment=False,prior_original_roles_and_final_gates_unchanged=True,all_owned_children_ended=True)
io.write('data/metadata/E847_source_role_reconciliation_v1.json',out);print(json.dumps(dict(rows=rows,no_body=True,no_adoption_permission=True)))
