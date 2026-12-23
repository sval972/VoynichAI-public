"""E053 independent source hashes, archive safety, Git objects and structure checks."""
import sys,re,hashlib,zipfile,stat,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import urlparse,unquote
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
prior=prior_checks();reg=load('data/metadata/E053_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];assets=load('data/metadata/E053_acquisition.json');assert len([r for r in assets if r['status']==200])==20 and sum(r.get('bytes',0) for r in assets)<=60000000
for r in assets:
 assert r['status']==200 and (ROOT/r['path']).stat().st_size==r['bytes']<=20000000 and sha(r['path'])==r['sha256'];assert r['retrieved_utc']>reg['frozen_utc']
commit=load('data/raw/E053_sources/heb_commit.json');tree=load('data/raw/E053_sources/heb_tree.json');assert not tree['truncated'] and tree['sha']==commit['commit']['tree']['sha'];table={e['path']:e for e in tree['tree']};children=defaultdict(list)
for path,e in table.items():parent,_,name=path.rpartition('/');children[parent].append((name,e))
for parent,entries in children.items():
 entries.sort(key=lambda ne:(ne[0]+('/' if ne[1]['type']=='tree' else '')).encode());payload=b''.join(e['mode'].lstrip('0').encode()+b' '+name.encode()+b'\0'+bytes.fromhex(e['sha']) for name,e in entries);actual=hashlib.sha1(b'tree '+str(len(payload)).encode()+b'\0'+payload).hexdigest();assert actual==(table[parent]['sha'] if parent else commit['commit']['tree']['sha'])
blobs=0
for r in assets:
 if 'raw.githubusercontent.com' not in r['url']:continue
 pieces=urlparse(r['url']).path.strip('/').split('/');assert pieces[2]==commit['sha'];path=unquote('/'.join(pieces[3:]));raw=(ROOT/r['path']).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==table[path]['sha'];blobs+=1
members=extracted=0
for record in load('results/E053/v1/archive_inventory.json'):
 assert sha(record['archive'])==record['archive_sha256'];manifest={r['name']:r for r in record['members']};assert sum(r['bytes'] for r in manifest.values())==record['expanded_bytes']<=100000000
 with zipfile.ZipFile(ROOT/record['archive']) as z:
  assert len(z.infolist())==len(manifest);seen=set()
  for item in z.infolist():
   name=item.filename;assert not name.startswith(('/', '\\')) and '\\' not in name and ':' not in name and '..' not in Path(name).parts and name.casefold() not in seen and not stat.S_ISLNK(item.external_attr>>16);seen.add(name.casefold());b=z.read(item);r=manifest[name];assert len(b)==r['bytes']==item.file_size and item.CRC==r['crc32'] and hashlib.sha256(b).hexdigest()==r['sha256'];members+=1
   if 'extracted_path' in r:assert (ROOT/r['extracted_path']).read_bytes()==b;extracted+=1
inventory=load('results/E053/v1/source_inventory.json');assert len(inventory)==20;sample=load('results/E053/v1/samples.json');assert len(sample)==40;ns={'o':'http://www.bibletechnologies.net/2003/OSIS/namespace'}
for r in inventory:
 assert sha(r['path'])==r['sha256'];raw=(ROOT/r['path']).read_bytes().decode(r['encoding']);book=r['book'];ids=[];chapters=[]
 if r['candidate']=='Hebrew':
  # Independent textual ID extraction, checked also against XML shape.
  ids=re.findall(r'<verse\s+osisID="([^"]+)"',raw);chapters=re.findall(r'<chapter\s+osisID="([^"]+)"',raw);t=ET.fromstring(raw);assert len(ids)==len(t.findall('.//o:verse',ns));markers=dict(sorted(Counter(e.tag.rsplit('}',1)[-1] for e in t.iter()).items()))
 elif r['candidate']=='Latin':
  ids=[book+'.'+a+'.'+b for a,b in re.findall(r'\{([0-9]+):([0-9]+)\}',raw)];chapters=[book+'.'+str(c) for c in sorted({int(x.split('.')[1]) for x in ids})];markers=dict(sorted(Counter(re.findall(r'<([A-Za-z][A-Za-z0-9]*)\b',raw)).items()))
 else:
  parts=re.split(r'^\\c\s+(\S+)[^\n]*\n',raw,flags=re.M)
  for i in range(1,len(parts),2):
   ch=parts[i];chapters.append(book+'.'+ch);ids.extend(book+'.'+ch+'.'+v for v in re.findall(r'^\\v\s+(\S+)',parts[i+1],re.M))
  markers=dict(sorted(Counter(re.findall(r'\\([+]?[-a-z0-9]+\*?)',raw)).items()))
 assert ids==r['verse_ids'] and chapters==r['chapters'] and len(ids)==r['verse_count']==len(set(ids)) and len(chapters)==r['chapter_count'] and markers==r['markup_inventory']
for s in sample:
 raw=(ROOT/s['path']).read_bytes().decode(s['encoding']);assert raw[s['start']:s['end']]==s['raw'] and s['chapter']=='1' and s['verse'] in list('12345')
 if s['candidate']=='Hebrew':assert 'osisID="'+('Gen' if s['book']=='GEN' else 'Exod')+'.1.'+s['verse']+'"' in s['raw']
 elif s['candidate']=='Latin':assert s['raw'].startswith('{1:'+s['verse']+'}')
 else:assert s['raw'].startswith('\\v '+s['verse']+' ')
assert len({(s['candidate'],s['book'],s['chapter'],s['verse']) for s in sample})==40
anchor_checks=0
for r in load('results/E053/v1/documentary_anchors.json'):
 assert sha(r['path'])==r['sha256'];raw=(ROOT/r['path']).read_bytes().decode(r['encoding'])
 for term,pos in r['anchors'].items():assert pos>=0 and raw.find(term)==pos;anchor_checks+=1
ready=load('results/E053/v1/readiness.json')
for language,r in ready.items():
 rows=[x for x in inventory if x['candidate']==language];assert len(rows)==5 and r['books']==[x['book'] for x in rows] and r['chapter_total']==sum(x['chapter_count'] for x in rows) and r['verse_total']==sum(x['verse_count'] for x in rows);assert r['acquisition_data_ready']==all(v=='pass' for v in r['gates'].values()) and not r['benchmark_ready']
# Verify concrete contamination and language caveats from saved sample/primary markup.
eng=next(s for s in sample if (s['candidate'],s['book'],s['verse'])==('English','GEN','1'));assert '\\f ' in eng['raw'] and any('\u0590'<=c<='\u05ff' for c in eng['raw'])
heb=next(s for s in sample if (s['candidate'],s['book'],s['verse'])==('Hebrew','EXO','3'));assert '<note' in heb['raw'] and 'BHS' in heb['raw']
t=ET.fromstring((ROOT/'data/raw/E053_sources/heb_GEN.xml').read_bytes());v=t.find('.//o:verse[@osisID="Gen.31.47"]',ns);assert sum(w.get('morph','').startswith('A') for w in v.findall('.//o:w',ns))==2
run=load('results/E053/v1/audit_run.json');assert run['script_sha256']==sha('tools/audit_language_corpora.py') and not run['native_text_accessed'] and not run['new_language_statistics'];discovery=load('results/E053/v1/discovery.json');assert discovery['search_queries_used']==4 and discovery['follow_up_candidates']==0
result=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),payloads=len(assets),downloaded_bytes=sum(a['bytes'] for a in assets),git_trees=len(children),git_blobs=blobs,archive_members=members,extracted_members=extracted,books=len(inventory),samples=len(sample),documentary_anchor_checks=anchor_checks,readiness_arithmetic_verified=True,documentary_judgments_independently_proven=False,verifier_sha256=sha('tools/verify_language_corpora.py'));dump(ROOT/'results/E053/v1/validation.json',result);print(result)
