from pathlib import Path
from datetime import datetime,timezone
from xml.dom import minidom
import sys,subprocess,gzip,json
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E143/v1');r=load('data/metadata/E143_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_qualified_lines','tests.test_alto_markup'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 22 tests' in x.stderr
raw=Path('data/raw/E083_sources/biblia_sample1.xml').read_bytes();assert b'<!DOCTYPE' not in raw;nodes=minidom.parseString(raw).getElementsByTagName('TextLine');rows=load(O/'line_contract.json');geometry=load('results/E141/v1/geometry.json');polygons=load('results/E142/v1/source_polygons.json');old=[]
with gzip.open('results/E100/v1/lines.jsonl.gz','rt',encoding='utf-8') as f:
 for line in f:
  if 'biblia_sample1.xml' in line:old.append(json.loads(line))
assert len(nodes)==len(rows)==len(old)==65
eligible=[];groups=[np.zeros((4931,4063),dtype=bool),np.zeros((4931,4063),dtype=bool)];alphabet=set()
for i,(node,row,rec,poly) in enumerate(zip(nodes,rows,old,polygons)):
 strings=node.getElementsByTagName('String');assert row['source_strings']==rec['strings'] and row['line_id']==node.getAttribute('ID')==rec['line_id'];assert len(strings)==1
 text=strings[0].getAttribute('CONTENT');unknown=sorted({f'U+{ord(c):04X}' for c in text if c!=' ' and c!='\ufb4f' and not (0x5d0<=ord(c)<=0x5ea)});reasons=[]
 if any(c in text for c in '<>[]'):reasons.append('editorial_delimiter')
 if unknown:reasons.append('outside_declared_export_alphabet')
 if not any(c=='\ufb4f' or 0x5d0<=ord(c)<=0x5ea for c in text):reasons.append('no_letter_content')
 e=row['eligibility'];assert e['target']==text and e['codepoints']==list(map(ord,text)) and e['unknown_codepoints']==unknown and e['reasons']==reasons and e['eligible']==(not reasons)
 for s in row['source_strings']:assert raw[s['content_byte_start']:s['content_byte_end']].decode('utf-8')==s['raw_content_utf8']
 g=next(g for g,indices in enumerate(geometry['components']) if i in indices);assert row['development_group']==g and row['role']==('fit' if g==0 else 'development') and not row['glyph_truth_certified'];assert row['mask_sha256']==sha(row['mask_path'])==poly['mask_sha256'] and row['source_sha256']==sha(row['source']) and row['image_sha256']==sha(row['image'])
 x0,y0,x1,y1=row['original_rectangle'];groups[g][y0:y1,x0:x1]|=np.asarray(Image.open(row['mask_path']))>0
 if e['eligible']:eligible.append(i);alphabet.update(map(ord,text));assert row['CTC_minimum_steps_if_used']==len(text)+sum(a==b for a,b in zip(text,text[1:]))
 else:assert row['CTC_minimum_steps_if_used'] is None
assert not np.any(groups[0]&groups[1]);assert all(rows[a]['development_group']==rows[b]['development_group'] for a,b in geometry['edges']);summary=load(O/'summary.json');assert summary['eligible']==len(eligible)==42 and summary['excluded']==23 and summary['eligible_export_alphabet']==sorted(alphabet) and summary['primary_engineering_prediction_pass'] and not summary['normalization_applied']
for g in summary['groups']:assert g['indices']==[i for i in eligible if rows[i]['development_group']==g['group']] and g['eligible']==len(g['indices'])
assert summary['groups'][0]['eligible']==19 and summary['groups'][1]['eligible']==23 and r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=22,exact_line_exports=65,eligible=42,whole_line_exclusions=23,fit_lines=19,development_lines=23,cross_group_mask_pixels=0,all_65_source_supports_checked=True,prior_unique_hash_checks=len(prior),historically_pristine_evaluation=False,glyph_truth_certified=False));print(load(O/'validation.json'))
