"""Only traceback-reported path metadata; no runtime-file retry, source body or remote prose."""
from pathlib import Path
import sys,re,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
p='logs/storage_resume_2026_10_03/OP_E1073_source_v1.log';text=(R/p).read_text(encoding='utf8');lines=[x for x in text.splitlines()if x.startswith('PermissionError:')];assert len(lines)==1
line=lines[0];m=re.search(r"('[^\r\n]*'|\"[^\r\n]*\")$",line);path=ast.literal_eval(m[1])if m else None;assert path is None or type(path)is str
relative=None
if path is not None:
    candidate=Path(path)
    if not candidate.is_absolute():candidate=R/candidate
    candidate=candidate.resolve()
    if candidate.is_relative_to(R):relative=candidate.relative_to(R).as_posix()
value=dict(utc=now(),traceback_reported_path=path,project_relative_path=relative,basename=None if path is None else Path(path).name,path_is_traceback_metadata_not_full_OS_cause=True,no_runtime_file_open_or_permission_repair=True,no_source_request=True,original_log_SHA256=sha(p))
write('data/metadata/E1073_runtime_path_observation.json',value);print(__import__('json').dumps(dict(project_relative_path=relative,basename=value['basename'],underlying_OS_cause='NOT_VERIFIED',runtime_file_retried=False)))
