"""Static archival-type correction; no natural score consultation."""
from pathlib import Path
from datetime import datetime,timezone
import ast,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
assert not Path('results/E345/v1/predictions_frozen.json').exists() and not Path('results/E345/v1/aggregate.json').exists();assert not Path('logs/storage_resume_2026_10_03/E345_independent_natural_MAP_v1_guard.json').exists()
original='tools/verify_E345_natural_MAP_contrast.py';new='tools/verify_E345_natural_MAP_contrast_v2.py';assert not Path(new).exists();source=Path(original).read_text(encoding='utf-8');old='assert dec(snapshot(ref))==old_fit';assert source.count(old)==1;source=source.replace(old,'assert dec(encode(snapshot(ref)))==old_fit');binding="T=time.perf_counter();reg=load('data/metadata/E345_preregistration.json')";assert source.count(binding)==1;source=source.replace(binding,"from tools.E269_control_spec import encode\namend=load('data/metadata/E345_natural_snapshot_amendment_v3.json')\nfor p,h in amend['bindings'].items():assert sha(p)==h,p\n"+binding);ast.parse(source);Path(new).write_text(source,encoding='utf-8')
note=Path('experiments/E345_natural_snapshot_amendment_v3.md');assert not note.exists();note.write_text('''# E345 static natural-snapshot archive correction v3

Before the producer's predictions are frozen and before any new aggregate or independent natural audit, static code comparison with qualified E339 reveals a tuple/list mismatch in the audit-only snapshot identity check. The reference holds fit pairs as tuples; JSON archives hold lists. Original auditor has not been executed. No new score files are consulted to design this correction.

Use the original qualified archival encoder before decoding/comparing the reference snapshot, as E339 did. This preserves ordering, duplicate occurrences and every dictionary/field/value, without weakening the equality requirement or changing any fitted/scored result. The new auditor is versioned separately and binds this amendment; original registered auditor stays unchanged. It also retains the earlier v1 STOP-position audit failure and successful v2 qualification. No parameter, source, split, iteration, tolerance, margin or prediction change.
''',encoding='utf-8')
out=Path('data/metadata/E345_natural_snapshot_amendment_v3.json');assert not out.exists();dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in (original,new,note.as_posix(),'data/metadata/E345_preregistration.json','data/metadata/E345_archive_audit_amendment_v2.json','tools/E269_control_spec.py')},before_natural_prediction_freeze_aggregate_or_audit=True,static_archive_only_change_no_score_consultation=True));registration_commit('E345_snapshot_v3',[new,note.as_posix(),out.as_posix(),'tools/prepare_E345_natural_snapshot_amendment_v3.py'],'Freeze audit-only natural snapshot archival type correction before grading');print('Static snapshot correction frozen before natural aggregate and audit')
