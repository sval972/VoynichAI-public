from pathlib import Path
import sys,json,hashlib,gzip
from collections import Counter
from xml.dom import minidom
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import dump,load,sha,prior_checks
out=root/'results/E100/v1'
selection=load('results/E100/v1/visual_selection.json')
dump(out/'visual_review.json',dict(reviewed=[dict(line_index=x['line_index'],line_id=x['line_id'],path=x['path'],assessment='Expected text band visible; exact glyph fidelity not certified',markup_assessment='Punctuation-like marks visible; no correction inferred' if x['line_index'] in [2,9] else 'Bracketed region visible; deletion/filler interpretation unresolved' if x['line_index']==3 else 'No target editorial mark selected',source_cropping_limit='Adjacent lines may intrude; first line at clipped image edge') for x in selection],sample2_reviewed=False,extra_visual_selection=False,gates_changed=[]))
reg=load('data/metadata/E100_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
rows=[json.loads(s) for s in gzip.open(out/'lines.jsonl.gz','rt',encoding='utf-8')];summary=load('results/E100/v1/summary.json');checks=0
for name in ['biblia_sample1','biblia_sample2']:
 path=f'data/raw/E083_sources/{name}.xml';raw=(root/path).read_bytes();dom=minidom.parseString(raw);lines=dom.getElementsByTagName('TextLine');rr=[r for r in rows if r['source']==path];assert len(lines)==len(rr)==summary[name]['lines'];counts=Counter()
 for i,(line,r) in enumerate(zip(lines,rr)):
  assert r['line_index']==i and r['line_id']==line.getAttribute('ID');ss=line.getElementsByTagName('String');assert len(ss)==len(r['strings'])
  for s,x in zip(r['strings'],ss):
   v=x.getAttribute('CONTENT');assert s['content']==v;counts.update(v);a,b=s['content_byte_start'],s['content_byte_end'];assert raw[a:b].decode()==s['raw_content_utf8'];q=s['quote'];assert minidom.parseString(('<x a='+q+s['raw_content_utf8']+q+'/>').encode()).documentElement.getAttribute('a')==v;checks+=1
 assert {f'U+{ord(c):04X}':n for c,n in sorted(counts.items())}==summary[name]['codepoints']
 assert sum(counts.values())==summary[name]['decoded_codepoints']
 if name=='biblia_sample1':
  marks="[]()/':·\ufb4f";marked=[i for i,l in enumerate(lines) if any(c in l.getElementsByTagName('String')[0].getAttribute('CONTENT') for c in marks)];assert [x['line_index'] for x in selection]==sorted(set([0,1,2]+marked[:3]))
for x in selection:assert sha(x['path'])==x['sha256']
assert checks==115 and sum(x['decoded_codepoints'] for x in summary.values())==2129
assert (out/'tests.txt').read_text(encoding='utf-8').rstrip().endswith('OK')
prior=prior_checks();assert len(prior)==5836
dump(out/'validation.json',dict(status='pass',verifier_sha256=sha('tools/verify_markup_concordance.py'),prior_unique_hash_checks=len(prior),line_string_raw_span_checks=checks,decoded_codepoints=2129,tests=10,visual_crops=5,parser_independence='Separate DOM traversal shares Expat engine; byte span and fixture checks separate',gates_changed=[]));print('E100 verified')
