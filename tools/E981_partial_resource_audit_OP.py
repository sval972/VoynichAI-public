from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
m='results/E981/report_artifact_manifest.json';v=read(m);paths=set(v['tracked_artifact_paths'])|{m}
for tail in ['.log','_guard.json']:paths.add('logs/storage_resume_2026_10_03/OP_E981_partial_closure_v1'+tail)
total=sum((R/p).stat().st_size for p in paths);assert total+2**20<32*2**20
write('data/metadata/E981_postclosure_resource_snapshot.json',dict(utc=now(),counted_paths=len(paths),counted_bytes=total,checkpoint_and_notice_reserve=2**20,scope_cap=32*2**20,bound_pass=True,source_archive_SHA256=sha('results/E981/v1/retained_source/archive.zip'),metadata_only_resource_check=True,no_source_or_original_view_rerun=True))
print('E981 scoped artifact size within registered32MiB bound; raw archive retained unchanged.')
