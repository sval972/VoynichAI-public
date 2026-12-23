from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
source=Path('tools/verify_E560_sources.py');target=Path('tools/verify_E560_sources_runtime_recovery.py');assert not target.exists();text=source.read_text(encoding='utf8');text=text.replace("check_guard('E560_QUALIFIED_FIRST_HEADERS')","check_guard('E560_QUALIFIED_FIRST_HEADERS_RUNTIME_RECOVERY')");target.write_text(text,encoding='utf8');runtime=load('data/metadata/E560_runtime_recovery.json');paths=[target.as_posix(),source.as_posix(),'data/metadata/E560_runtime_recovery.json','logs/storage_resume_2026_10_03/E560_QUALIFIED_FIRST_HEADERS_RUNTIME_RECOVERY_guard.json']+[runtime['local_package']+'/'+name for name in runtime['copied_source_hashes']];out=Path('data/metadata/E560_audit_runtime_binding.json');assert not out.exists();dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,only_audit_change='Use successful unchanged inspection guard after missing dependency recovery; preserve original failed guard',bindings={s:sha(s) for s in paths}))
