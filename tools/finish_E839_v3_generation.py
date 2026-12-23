"""Finish interrupted exclusive code generation; verify already-written bytes."""
from pathlib import Path
import json,re,hashlib
R=Path(__file__).resolve().parents[1]
paths=[p for p in sorted((R/'tools').glob('*E839*_v2.py')) if not p.name.startswith('build_')];names=[p.stem for p in paths]
source=(R/'tools/build_E839_v3.py').read_text();body=source[source.index('for p in paths:\n s=p.read_text()'):]
old=" with (R/'tools'/str(p.stem[:-3]+'_v3.py')).open('x',encoding='utf8') as f:f.write(s)"
new=" dest=R/'tools'/str(p.stem[:-3]+'_v3.py')\n if dest.exists():assert dest.read_text()==s,dest.name\n else:\n  with dest.open('x',encoding='utf8') as f:f.write(s)"
assert body.count(old)==1;body=body.replace(old,new)
record=R/'results/E839/source_free_failure_v2/v3_generation_interruption.json'
with record.open('x',encoding='utf8') as f:json.dump(dict(observed_failure='build_E839_v3.py glob included build_E839_v2.py and tried to recreate its own existing path; exclusive write stopped generation',source_request_or_parse=False,previously_written_v3_files_preserved_and_verified_before_skipping=True,not_an_actual_P0_failure=True,original_builder_sha256=hashlib.sha256(source.encode()).hexdigest()),f,indent=2);f.write('\n')
exec(compile(body,'E839v3_remaining_generation','exec'))
