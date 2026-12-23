"""Additive completed-log correction; preserve the original premature log binding."""
from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
oldpath='results/OP007/operational_manifest.json';m=read(oldpath);bad={p:dict(original=h,completed=sha(p))for p,h in m['hashes'].items()if sha(p)!=h}
log='logs/storage_resume_2026_10_03/OP007_closure_v1.log';assert set(bad)=={log}
gp='logs/storage_resume_2026_10_03/OP007_closure_v1_guard.json';g=read(gp);assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
note='data/metadata/OP007_closure_manifest_live_log_erratum.json';report='reports/OP007_OPERATIONAL_MANIFEST_ADDENDUM.md'
write(note,dict(utc=now(),original_manifest=oldpath,original_manifest_SHA256=sha(oldpath),original_manifest_unchanged=True,mismatches=bad,cause='Closure worker included its own still-open log in the inventory before its final stdout print. The worker then completed successfully. Original manifest log hash is therefore premature.',failed_stage_helper='tools/stage_OP007_OP.py',failed_stage_helper_SHA256=sha('tools/stage_OP007_OP.py'),first_stage_check_direct_base_exitcode=1,first_stage_check_message='AssertionError: logs/storage_resume_2026_10_03/OP007_closure_v1.log',original_stage_tool_return_not_separately_saved_as_file=True,qualification_and_independent_audit_unchanged=True,no_scientific_P0_partial_or_source_access=True,correction_only_completed_log_hash=True))
(R/report).open('x',encoding='utf8').write('''# OP007 — Additive completed-log preservation correction

21 October2026. Original report, operational manifest, code, qualification and
independent audit remain unchanged. New v2 operational inventory is authoritative
for the completed closure log; original inventory retains its premature hash.

## Plain-language explanation

**Question.** Were all operational artifact hashes final when recorded?
**Approach.** The explicit staging helper rechecked every inventory file.
**Finding.** It refused one mismatch: the closing worker had hashed its own log
before printing its final message. The log changed as that worker finished.
All other original bindings still match, and the closure guard ended0 normally.
The original manifest and failed staging helper remain. An additive notice records
both hashes and the exact mismatch; v2 binds the completed log and original notice.
**Limitations.** This repairs a preservation inventory, not a scientific result.
The first staging failure's tool return was not separately saved as a local file;
the metadata notice records the observed assertion without inventing a raw log.
**Next step.** Stage/commit from the explicit v2 inventory, and finalize inventories
only after included workers finish. No launcher qualification is rerun or altered.

No source/oldtail/native/protected access or new research-scope partial. OP007
continues to mean process reliability only; E954/E952 originals remain absent.
Research checkpoint170/254closed/19partials unchanged. No language/key/decipherment.
''')
paths=set(m['hashes'])|{oldpath,note,report,'tools/finalize_OP007_manifest_OP.py',gp}
v2='results/OP007/operational_manifest_v2.json';write(v2,dict(utc=now(),status='PASS_OPERATIONAL_PRESERVATION_ADDENDUM',original_manifest=oldpath,original_manifest_SHA256=sha(oldpath),original_manifest_mismatches=bad,hashes={p:sha(p)for p in sorted(paths)},all_included_workers_ended=True,qualification_and_independent_audit_unchanged=True,no_research_scope_increment=True))
print(json.dumps(dict(status='COMPLETED_LOG_ADDITIVE_INVENTORY_READY',original_mismatches=len(bad),paths=len(paths))))
