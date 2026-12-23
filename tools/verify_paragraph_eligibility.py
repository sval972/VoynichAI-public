from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,hashlib,xml.etree.ElementTree as E
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
out=Path('results/E113/v1');reg=load('data/metadata/E113_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
raw=Path('data/raw/E111_sources/canon_current.xml').read_bytes();rows=readgz(out/'paragraphs.jsonl.gz');original=[r for r in readgz('results/E112/v1/nodes.jsonl.gz') if r['tag']=='p'];assert len(rows)==len(original)==2961
for r,old in zip(rows,original):
 assert r['path']==old['id'] and r['byte_start']==old['byte_start'] and r['byte_end']==old['byte_end'] and r['book_path']==old['book_path'];b=raw[r['byte_start']:r['byte_end']];assert hashlib.sha256(b).hexdigest()==r['raw_sha256'];p=E.fromstring(b'<w xmlns="http://www.tei-c.org/ns/1.0">'+b+b'</w>')[0];t=''.join(p.itertext());counts={c:t.count(c) for c in '<>[]'};tags=[x.tag.rsplit('}',1)[-1] for x in p.iter() if x is not p];reason=[]
 if '<' in t or '>' in t:reason.append('literal_angle')
 if '[' in t or ']' in t:reason.append('literal_square')
 if any(k in tags for k in ['add','choice','sic','corr']):reason.append('explicit_annotation')
 assert r['characters']==len(t) and r['brackets']==counts and r['reasons']==reason and r['eligible']==(len(reason)==0) and r['annotation_ids']==old['annotation_ids']
s=load(out/'summary.json')
def check(rr,v):
 n=len(rr);ch=sum(r['characters'] for r in rr);ee=[r for r in rr if r['eligible']];ec=sum(r['characters'] for r in ee);expected=dict(paragraphs=n,characters=ch,eligible_paragraphs=len(ee),eligible_characters=ec,eligible_paragraph_fraction=len(ee)/n,eligible_character_fraction=ec/ch,excluded_paragraphs=n-len(ee),reasons=dict(Counter(x for r in rr for x in r['reasons'])),empty_paragraphs=sum(r['characters']==0 for r in rr));assert v==expected
check(rows,s['overall'])
for b,v in s['books'].items():check([r for r in rows if r['book_path']==b],v)
assert len(s['books'])==5 and s['model_ready'] is False and s['main_holdout_used'] is False
assert sum(x['paragraphs'] for x in s['books'].values())==s['overall']['paragraphs'];assert sum(x['characters'] for x in s['books'].values())==s['overall']['characters'];assert 'Ran 8 tests' in (out/'tests.txt').read_text(encoding='utf-8-sig')
prior=prior_checks();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),paragraph_fragments=len(rows),books=5,tests=8,prior_unique_hash_checks=len(prior),main_holdout_used=False,model_ready=False));print(load(out/'validation.json'))
