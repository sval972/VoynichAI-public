"""Bounded diagnostic classification only: never print remote error prose or parse PDF."""
from pathlib import Path
import sys,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
gpath='logs/storage_resume_2026_10_03/OP_E1073_source_v1_guard.json';g=read(gpath);assert g['worker_returncode']==1
lp='logs/storage_resume_2026_10_03/OP_E1073_source_v1.log';raw=(R/lp).read_bytes();assert len(raw)<=1048576;text=raw.decode('utf8','replace');classes=re.findall(r'^([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception))(?::|\s*$)',text,re.M);frames=[]
for path,line in re.findall(r'File "([^"]+)", line ([0-9]+)',text):
    p=Path(path)
    if p.is_relative_to(R):frames.append(dict(path=p.relative_to(R).as_posix(),line=int(line)))
spec=read('data/metadata/E1073_input_spec.json');paths=['results/E1073/v1/request_intent.json','results/E1073/v1/acquisition.json',spec['raw_root']+'/retained_entity.bin','results/E1073/v1/analysis_config.json','results/E1073/v1/run','results/E1073/v1/independent_audit.json','results/E1073/v1/reading','results/E1073/v1/source_original_tool_chain.json'];presence=[]
for p in paths:
    q=R/p;presence.append(dict(path=p,exists=q.exists(),is_file=q.is_file(),bytes=q.stat().st_size if q.is_file()else None,SHA256=sha(p)if q.is_file()else None))
value=dict(utc=now(),status='BOUNDED_FAILURE_METADATA_ONLY',exception_classes=classes,owned_code_frames=frames,guard_SHA256=sha(gpath),private_log_SHA256=sha(lp),private_log_bytes=len(raw),paths=presence,no_source_error_message_or_body_display=True,no_PDF_parse_or_retry=True)
write('data/metadata/E1073_source_failure_diagnostic.json',value);print(__import__('json').dumps(dict(exception_classes=classes,owned_code_frames=frames,path_presence=[dict(path=x['path'],exists=x['exists'],bytes=x['bytes'])for x in presence])))
