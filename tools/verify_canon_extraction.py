from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import sys,hashlib,xml.etree.ElementTree as E,re
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
OUT=Path('results/E112/v1');reg=load('data/metadata/E112_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
raw=Path('data/raw/E111_sources/canon_current.xml').read_bytes();root=E.fromstring(raw);ns={'t':'http://www.tei-c.org/ns/1.0'};body=root.find('t:text/t:body',ns);lookup={};direct={};meta={};local=lambda t:t.rsplit('}',1)[-1]
def walk(el,path,book=None,anns=(),paragraph=None):
 tag=local(el.tag)
 if tag=='div' and el.attrib.get('type')=='book':book=path
 if tag in ['add','choice','sic','corr']:anns=anns+(path,)
 if tag=='p':paragraph=path
 lookup[path]=el;meta[path]=dict(book=book,anns=list(anns),paragraph=paragraph);direct[path]=(el.text or '')+''.join(ch.tail or '' for ch in el)
 cc=Counter()
 for child in el:
  t=local(child.tag);cc[t]+=1;walk(child,path+'/'+t+'['+str(cc[t])+']',book,anns,paragraph)
walk(root,'/TEI[1]');nodes=readgz(OUT/'nodes.jsonl.gz');events=readgz(OUT/'body_text_events.jsonl.gz');ids={r['id'] for r in nodes};assert len(ids)==len(nodes)==75354
expected={p for p,e in lookup.items() if '/body[1]/' in p and local(e.tag) in ['div','p','head','add','choice','sic','corr','lb','pb','milestone']};assert ids==expected
annotations=[r for r in nodes if r['tag'] in ['add','choice','sic','corr']];assert annotations==load(OUT/'annotations.json')
for r in nodes:
 el=lookup[r['id']];frag=raw[r['byte_start']:r['byte_end']];assert hashlib.sha256(frag).hexdigest()==r['raw_sha256'];f=E.fromstring(b'<wrapper xmlns="http://www.tei-c.org/ns/1.0">'+frag+b'</wrapper>')[0]
 assert f.tag==el.tag and f.attrib==el.attrib==r['attrs'] and ''.join(f.itertext())==''.join(el.itertext());assert r['tag']==local(el.tag) and r['book_path']==meta[r['id']]['book'] and r['parent_path']==r['id'].rsplit('/',1)[0]
 if 'inclusive_text' in r:assert r['inclusive_text']==''.join(el.itertext()) and r['model_reading'] is False
 expectedanns=[a['id'] for a in annotations if a['id'].startswith(r['id']+'/')] if r['tag']=='p' else []
 assert r['annotation_ids']==expectedanns
agg=defaultdict(list);last=0
for r in events:
 a,z=r['byte_start'],r['byte_end'];assert a>=last and z>=a;last=z;frag=raw[a:z];assert hashlib.sha256(frag).hexdigest()==r['raw_sha256'];decoded=E.fromstring(b'<x>'+frag+b'</x>').text or '';assert decoded==r['text'];m=meta[r['parent_path']];assert r['book_path']==m['book'] and r['annotation_ids']==m['anns'] and r['paragraph_id']==m['paragraph'];agg[r['parent_path']].append(r['text'])
for path,el in lookup.items():
 if '/body[1]' in path:assert ''.join(agg.get(path,[]))==direct[path]
full=''.join(body.itertext());assert full==''.join(r['text'] for r in events)
s=load(OUT/'summary.json');assert s['nodes']==len(nodes) and s['body_text_events']==len(events) and s['body_characters']==len(full) and s['body_text_sha256']==hashlib.sha256(full.encode()).hexdigest();assert s['tags']==dict(Counter(r['tag'] for r in nodes))
assert s['books']==sorted({r['book_path'] for r in nodes if r['book_path']});assert s['paragraphs_with_annotations']==sum(r['tag']=='p' and bool(r['annotation_ids']) for r in nodes)==1;assert s['events_with_annotations']==sum(bool(r['annotation_ids']) for r in events)==6
old=load('results/E111/v1/xml_nodes.json')
for r in old:assert r['decoded_text_sha256']==hashlib.sha256(''.join(lookup[r['path']].itertext()).encode()).hexdigest()
assert 'Ran 18 tests' in (OUT/'tests.txt').read_text(encoding='utf-8-sig') and 'OK' in (OUT/'tests.txt').read_text(encoding='utf-8-sig')
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),nodes=len(nodes),events=len(events),body_characters=len(full),node_fragments=len(nodes),event_fragments=len(events),prior_node_hashes=len(old),tests=18,prior_unique_hash_checks=len(prior),main_holdout_used=False,limitations='Independent ElementTree tree/fragment reconstruction shares underlying XML engine with production Expat callbacks; inclusive text is diagnostic and retains alternatives.'));print(load(OUT/'validation.json'))
