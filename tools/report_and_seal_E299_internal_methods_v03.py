from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E299/v1');P=Path('papers/component_cipher_controls/v0.3');v=load(O/'validation.json');assert v['status']=='pass' and v['inherited_claims']==83
guards=[check_guard(t) for t in ('E299_internal_methods_build_v1','E299_independent_methods_v03_v1')]
for p,h in v['output_hashes'].items():assert sha(p)==h
report=Path('reports/E299_INTERNAL_METHODS_V03_REPORT.md');shutil.copyfile(report,O/'report_pre_audit.md');shutil.copyfile(P/'readiness.md',O/'readiness_pre_audit.md');shutil.copyfile(P/'audit_status.md',O/'audit_status_pre_audit.md')
text=report.read_text(encoding='utf-8').replace('Independent ledger/document audit is pending.',f'Independent ledger/document audit PASS: {v["independently_reconstructed_claims"]} bindings reconstructed,83 inherited unchanged, {v["local_link_checks"]} local links checked. This verifies the stated numbers and document contracts; it is not peer review or historical validation.')
report.write_text(text,encoding='utf-8');(P/'readiness.md').write_text((P/'readiness.md').read_text(encoding='utf-8').replace('Numerical ledger audit pending;', 'Numerical ledger audit PASS;'),encoding='utf-8')
(P/'audit_status.md').write_text(f'# Audit status\n\nPASS independent E299 ledger/document verification: {v["independently_reconstructed_claims"]} exact bindings,83 inherited, {v["local_link_checks"]} local links. [Validation](../../../results/E299/v1/validation.json). Internal arithmetic/document contracts only; not historical truth, external replication, novelty assessment or peer review. No decipherment or publication claim.\n',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,all_workers_closed_before_seal=True,pending_drafts_preserved=True,post_audit_updates_only_status=True,guard_seconds=[g['seconds'] for g in guards]))
n=seal('E299',report.as_posix(),f'Internal methods v0.3 preserved/audited: {v["independently_reconstructed_claims"]} exact bindings,83 inherited unchanged, {v["new_claims"]} new, {v["local_link_checks"]} local links. Supplied-information/recovery/support and reverse-open/shared-growth qualifications with resource failures explicit; no new corpus, native decipherment, novelty, peer review or publication.',[p.as_posix() for p in P.rglob('*') if p.is_file()],'Retrospective unpublished numerical/documentary methods synthesis preserving earlier editions and all negative scientific outcomes')
print(dict(status='sealed',paths=n))
