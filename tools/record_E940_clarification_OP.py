from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
reg='data/metadata/E940_preregistration.json';r=read(reg);assert not(R/'results/E940/v1').exists()
p='experiments/E940_PREEXECUTION_CLARIFICATION.md';write('data/metadata/E940_preexecution_clarification.json',dict(utc=now(),base_registration=reg,base_registration_SHA256=sha(reg),base_protocol=r['protocol_path'],base_protocol_SHA256=sha(r['protocol_path']),clarification=p,clarification_SHA256=sha(p),before_implementation_qualification_or_source=True,reason='Resolve refusal-vs-titleMismatch precedence prospectively; no source-driven criterion repair',original_files_preserved=True));print('E940 refusalprecedence clarification registered prospectively; no source or codeexecution.')
