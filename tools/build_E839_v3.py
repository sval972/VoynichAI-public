"""Preserve v2 failed PNG qualification; restore the fixed PNG IHDR byte offset."""
from pathlib import Path
import json,hashlib,re
R=Path(__file__).resolve().parents[1];out=R/'results/E839/source_free_failure_v2';out.mkdir(exist_ok=False);snap=out/'code_snapshot';snap.mkdir();bindings={}
paths=sorted((R/'tools').glob('*E839*_v2.py'));names=[p.stem for p in paths]
for p in paths:
 dest=snap/p.name;dest.write_bytes(p.read_bytes());bindings[dest.relative_to(R).as_posix()]=hashlib.sha256(dest.read_bytes()).hexdigest()
for suffix in ['.log','_guard.json']:
 p=R/'logs/storage_resume_2026_10_03'/str('E839_qualification_v2'+suffix);bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
with (out/'preservation.json').open('x',encoding='utf8') as f:json.dump(dict(reason='Global page-count12to8 adaptation changed PNG IHDR fixed offset12to8; actual source-free rendered PNG validation correctly rejected it before source parsing',actual_source_parse_render_views=0,actual_P0_failure=False,bindings=bindings),f,indent=2);f.write('\n')
for p in paths:
 s=p.read_text()
 for old in sorted(names,key=len,reverse=True):s=re.sub(r'\b'+re.escape(old)+r'\b',old[:-3]+'_v3',s)
 s=s.replace('E839_qualification_v2','E839_qualification_v3')
 if p.stem=='audit_E839_v2':
  assert "b[8:16]!=b'IHDR'" in s;s=s.replace("b[8:16]!=b'IHDR'","b[12:16]!=b'IHDR'")
  s=s.replace("d=read(O+'/instruction_decision.json');assert previous<=d['utc'];", "d=read(O+'/instruction_decision.json');assert previous<=d['utc'] and d['printed_identity']==printed_identity(observations);")
 if p.stem in ['qualify_E839_v2','qualify_E839_driver_v2']:s=s.replace('qualification_v2','qualification_v3')
 if p.stem=='qualify_E839_driver_v2':
  s=s.replace('from pypdf import PdfWriter','from pypdf import PdfWriter\nfrom tools.decide_E839_v3 import decide')
  lines=s.splitlines();hit=[i for i,l in enumerate(lines) if "io.write(o+'/instruction_decision.json'" in l];assert len(hit)==1
  lines[hit[0]]="                stage_obs=[io.read(x.relative_to(root).as_posix()) for x in sorted(io.local(o).glob('*_observation.json'))];result=decide(stage_obs,fields,mode=='partial_view');io.write(o+'/instruction_decision.json',dict(utc=io.now(),**result))"
  s='\n'.join(lines)+'\n'
 with (R/'tools'/str(p.stem[:-3]+'_v3.py')).open('x',encoding='utf8') as f:f.write(s)
print('E839 failed v2 PNG check/code preserved; additive v3 generated, no source access.')
