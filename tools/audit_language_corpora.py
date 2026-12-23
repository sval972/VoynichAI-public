"""E053 source-structure inventory only; preserves markup, no language statistics."""
import sys,re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E053/v1';assert not (out/'source_inventory.json').exists();reg=load('data/metadata/E053_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];prior=prior_checks();assets=load('data/metadata/E053_acquisition.json');assert len([a for a in assets if a['status']==200])<=24 and sum(a.get('bytes',0) for a in assets)<=60000000
for a in assets:
 if a['status']==200:assert sha(a['path'])==a['sha256'] and a['bytes']<=20000000
books=['GEN','EXO','LEV','NUM','DEU'];hebnames=dict(zip(books,['Gen','Exod','Lev','Num','Deut']));inventory=[];samples=[];files=[]
def identity(path,candidate,book,encoding,ids,chapter_ids,markers):
 assert len(ids)==len(set(ids));files.append(path)
 return dict(candidate=candidate,book=book,path=path,sha256=sha(path),encoding=encoding,chapters=chapter_ids,chapter_count=len(chapter_ids),verse_ids=ids,verse_count=len(ids),markup_inventory=markers)
for book in books:
 path='data/raw/E053_sources/heb_'+book+'.xml';raw=(ROOT/path).read_bytes().decode('utf-8');assert '<!DOCTYPE' not in raw;tree=ET.fromstring(raw);ns={'o':'http://www.bibletechnologies.net/2003/OSIS/namespace'};verses=tree.findall('.//o:verse',ns);chs=tree.findall('.//o:chapter',ns);assert tree.find('.//o:div[@type="book"]',ns).attrib['osisID']==hebnames[book]
 ids=[v.attrib['osisID'] for v in verses];chapter_ids=[c.attrib['osisID'] for c in chs];tags=Counter(e.tag.rsplit('}',1)[-1] for e in tree.iter());inventory.append(identity(path,'Hebrew',book,'utf-8',ids,chapter_ids,dict(sorted(tags.items()))))
 if book in ['GEN','EXO']:
  for verse in range(1,6):
   id=f'{hebnames[book]}.1.{verse}';m=re.search(r'<verse\b[^>]*osisID="'+re.escape(id)+r'"[^>]*>.*?</verse>',raw,re.S);assert m;samples.append(dict(candidate='Hebrew',book=book,chapter='1',verse=str(verse),path=path,encoding='utf-8',start=m.start(),end=m.end(),raw=m.group(0),interpretation='OSIS verse markup preserved; no joining notes/variants or choosing word-boundary policy'))
for prefix,candidate in [('arb','Arabic'),('eng','English')]:
 for book in books:
  p=next((ROOT/f'data/raw/E053_sources/extracted_{prefix}').glob('*-'+book+'*.usfm'));path=p.relative_to(ROOT).as_posix();raw=p.read_bytes().decode('utf-8-sig');assert re.search(r'^\\id\s+'+book+r'\b',raw);markers=Counter(re.findall(r'\\([+]?[-a-z0-9]+\*?)',raw));records=[];chapter=None;chapters=[]
  for m in re.finditer(r'^\\([cv])\s+(\S+)',raw,re.M):
   if m.group(1)=='c':chapter=m.group(2);chapters.append(chapter)
   else:assert chapter is not None;records.append((chapter,m.group(2),m.start()))
  ids=[book+'.'+c+'.'+v for c,v,_ in records];inventory.append(identity(path,candidate,book,'utf-8-sig',ids,[book+'.'+c for c in chapters],dict(sorted(markers.items()))))
  if book in ['GEN','EXO']:
   for verse in range(1,6):
    i=next(i for i,(c,v,_) in enumerate(records) if c=='1' and v==str(verse));start=records[i][2];end=records[i+1][2] if i+1<len(records) else len(raw);samples.append(dict(candidate=candidate,book=book,chapter='1',verse=str(verse),path=path,encoding='utf-8-sig',start=start,end=end,raw=raw[start:end],interpretation='USFM block to next verse marker; intervening paragraph/section/note markers retained, not plaintext'))
for book in books:
 path='data/raw/E053_sources/lat_'+book+'.html';raw=(ROOT/path).read_bytes().decode('cp1252');assert 'charset=windows-1252' in raw;matches=list(re.finditer(r'\{(\d+):(\d+)\}',raw));ids=[book+'.'+m.group(1)+'.'+m.group(2) for m in matches];chapters=sorted({int(m.group(1)) for m in matches});inventory.append(identity(path,'Latin',book,'cp1252',ids,[book+'.'+str(c) for c in chapters],dict(sorted(Counter(re.findall(r'<([A-Za-z][A-Za-z0-9]*)\b',raw)).items()))))
 if book in ['GEN','EXO']:
  for verse in range(1,6):
   m=next(m for m in matches if (m.group(1),m.group(2))==('1',str(verse)));end=raw.index('<BR>',m.end())+4;samples.append(dict(candidate='Latin',book=book,chapter='1',verse=str(verse),path=path,encoding='cp1252',start=m.start(),end=end,raw=raw[m.start():end],interpretation='Original HTML verse line; ligatures/entities/case unnormalized'))
dump(out/'source_inventory.json',inventory);dump(out/'samples.json',samples);dump(out/'audit_run.json',dict(status='inventory_complete_pending_documentary_review',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),protocol_sha256=reg['sha256'],script_sha256=sha('tools/audit_language_corpora.py'),remote_payloads=sum(a['status']==200 for a in assets),downloaded_bytes=sum(a.get('bytes',0) for a in assets),books=len(inventory),samples=len(samples),source_hashes={p:sha(p) for p in files},native_text_accessed=False,new_language_statistics=False));print([(x['candidate'],x['book'],x['chapter_count'],x['verse_count']) for x in inventory])
