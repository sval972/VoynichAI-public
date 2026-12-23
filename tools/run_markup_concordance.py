from pathlib import Path
import sys,subprocess,json
from datetime import datetime,timezone
from xml.dom import minidom
from collections import Counter
from PIL import Image
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,savegz
from src.corpus.alto_markup import extract,inventory,MARKS
reg=load('data/metadata/E100_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
out=root/'results/E100/v1';out.mkdir(parents=True,exist_ok=False)
p=subprocess.run([sys.executable,'-m','unittest','tests.test_alto_markup','-v'],capture_output=True,text=True);(out/'tests.txt').write_text(p.stdout+p.stderr,encoding='utf-8');assert p.returncode==0
summary={};allrows=[];samples={};checks=0
for name in ['biblia_sample1','biblia_sample2']:
 path=f'data/raw/E083_sources/{name}.xml';raw=(root/path).read_bytes();rows=extract(raw);dom=minidom.parseString(raw);dl=dom.getElementsByTagName('TextLine');assert len(rows)==len(dl)
 for row,line in zip(rows,dl):
  assert row['line_id']==(line.getAttribute('ID') or None);ds=line.getElementsByTagName('String');assert len(ds)==len(row['strings'])
  for s,node in zip(row['strings'],ds):
   assert s['content']==node.getAttribute('CONTENT');a=s['content_byte_start'];b=s['content_byte_end'];q=s['quote'];v=raw[a:b];fixture=('<x a='+q).encode()+v+(q+'/>').encode();assert minidom.parseString(fixture).documentElement.getAttribute('a')==s['content'];checks+=1
  allrows.append(dict(source=path,source_sha256=sha(path),**row))
 summary[name]=inventory(rows);samples[name]=rows
savegz(out/'lines.jsonl.gz',allrows);dump(out/'summary.json',summary)
img=Image.open(root/'data/raw/E083_sources/biblia_sample1.jpg');rows=samples['biblia_sample1'];marked=[i for i,r in enumerate(rows) if any(s['marks'] for s in r['strings'])];selected=sorted(set(list(range(min(3,len(rows))))+marked[:3]));crops=[]
for i in selected:
 row=rows[i];a=row['attributes'];x,y,w,h=[float(a[k]) for k in ['HPOS','VPOS','WIDTH','HEIGHT']];box=(max(0,int(x)-20),max(0,int(y)-20),min(img.width,int(x+w)+20),min(img.height,int(y+h)+20));dest=out/f'line_{i:03}.png';img.crop(box).save(dest);crops.append(dict(line_index=i,line_id=row['line_id'],box=box,path=dest.relative_to(root).as_posix(),sha256=sha(dest),content=[s['content'] for s in row['strings']]))
dump(out/'visual_selection.json',crops)
dump(out/'run.json',dict(started_after_registration=True,completed_utc=datetime.now(timezone.utc).isoformat(),raw_span_dom_checks=checks,tests=10,code_sha256=sha('src/corpus/alto_markup.py'),new_native_exposure=False,operations=['XML header/first-line inspection occurred while registration hash audit was still running; protocol and frozen selection rules already existed. No aggregate inventory, visual selection or feature modification occurred before registration completed. This is an already exposed-sample developmental audit, not a blinded experiment.']))
print(json.dumps(summary,ensure_ascii=False));print(crops)
