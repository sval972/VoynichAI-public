"""Offline E085 hashes, Git objects, independent structural/sampling audits."""
import sys,hashlib,itertools,re,html,json,subprocess,urllib.parse
from pathlib import Path
from datetime import datetime,timezone
from xml.dom import minidom
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.verify_historical_readiness_v2 import verify_tree,git_object
OUT=ROOT/'results/E085/v1';RAW=ROOT/'data/raw/E085_sources'
def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E085_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];prior=prior_checks();m=load('data/metadata/E085_acquisition.json');assert len(m['attempts'])<=48 and m['body_bytes']==sum(r.get('body',{}).get('bytes',0) for r in m['attempts'])<=100000000
 trees={'HE':verify_tree(RAW/'sefaria_tree.json'),'AR':verify_tree(RAW/'openiti_tree.json'),'LA':verify_tree(RAW/'perseus_tree.json')};blobs=0
 for r in m['attempts']:
  assert r['started_utc']>reg['frozen_utc'] and r['fetcher_sha256']==sha('tools/fetch_text_family_readiness.py')
  for role in ['body','headers']:
   if role in r:a=r[role];assert sha(a['path'])==a['sha256'] and (ROOT/a['path']).stat().st_size==a['bytes']
  assert r.get('body',{}).get('bytes',0)<=r['byte_cap']<=20000000
  if r['url'].startswith('https://raw.githubusercontent.com/') and r['response'].startswith('200 '):
   p='/'.join(r['url'].split('/')[6:]);assert git_object('blob',(ROOT/r['body']['path']).read_bytes())==trees[r['candidate']][p]['sha'];blobs+=1
 for candidate in ['HE','AR','LA','EN']:assert sum(r['candidate']==candidate and r['kind']=='sample' for r in m['attempts'])<=2
 discovery=load(OUT/'discovery.json');assert len(discovery['queries'])==8<=12 and len(discovery['pages'])<=40
 for lang,filename in [('HE','selection_HE_v2.json'),('AR','selection_AR.json'),('LA','selection_LA.json'),('EN','selection_EN.json')]:
  s=load(OUT/filename);assert reg['frozen_utc']<s['frozen_utc']<min(r['started_utc'] for r in m['attempts'] if r['candidate']==lang and r['kind']=='sample')
 # GCS export isn't a Git blob: independently compare its listing MD5 and exact key.
 listing=ET.parse(RAW/'sefaria_main_listing.xml').getroot();items={e.findtext('{*}Key'):e for e in listing.findall('{*}Contents')};selected=load(OUT/'selection_HE_v2.json');assert len(selected['eligible'])==1 and selected['edition']==min(selected['eligible_editions'])
 assert listing.findtext('{*}IsTruncated')=='false';key=selected['selected'][0];payload=(RAW/'sefaria_sample1.json').read_bytes();assert hashlib.md5(payload).hexdigest()==items[key].findtext('{*}ETag').strip('"') and len(payload)==int(items[key].findtext('{*}Size'))
 he=load(RAW/'sefaria_sample1.json');hi=load(OUT/'hebrew_inventory.json');assert hi['paragraphs']==len(he['text'])==44 and hi['raw_work_objects']==len(items)==712 and hi['selected_paragraphs']==[dict(id=i+1,text=t) for i,t in enumerate(he['text'][:2])]
 # Independent regex heading extraction; exact original bytes, no universal-newline changes.
 text=(RAW/'culpeper.html').read_bytes().decode('utf-8');saved=load(OUT/'culpeper_structure.json');matches=list(re.finditer(r'<(h[123])\b[^>]*>(.*?)</\1\s*>',text,re.S|re.I));assert len(matches)==len(saved['headings'])==452
 for match,row in zip(matches,saved['headings']):
  label=' '.join(html.unescape(re.sub('<[^>]*>','',match.group(2))).split());assert (match.start(),match.end(),match.group(1),label)==(row['char_start'],row['char_end'],row['tag'],row['label'])
 main=next(i for i,r in enumerate(saved['headings']) if r['tag']=='h2' and r['label']=='THE ENGLISH PHYSICIAN ENLARGED.');indices=[i for i,r in enumerate(saved['headings']) if i>main and r['tag']=='h3'][:2];assert indices==[r['heading_index'] for r in saved['selected']]
 for row,sample in zip(saved['selected'],load(OUT/'culpeper_samples.json')):
  a,b=row['char_start'],row['char_end'];assert sample['text']==text[a:b] and (RAW/'culpeper.html').read_bytes()[sample['byte_start']:sample['byte_end']].decode('utf-8')==sample['text']
 # Independent line walk reconstructs every OpenITI paragraph offset.
 text=(RAW/'openiti_qanun.txt').read_bytes().decode('utf-8');position=0;starts=[];after=False
 for line in text.splitlines(keepends=True):
  if after and line.startswith('# '):starts.append(position)
  if line.startswith('#META#Header#End#'):after=True
  position+=len(line)
 os=load(OUT/'openiti_structure.json');assert len(starts)==len(os['records'])==5922 and not re.search(r'(?m)^### ',text)
 for i,row in enumerate(os['records']):assert row==dict(ordinal=i+1,kind='paragraph',level=None,label=None,char_start=starts[i],char_end=starts[i+1] if i+1<len(starts) else len(text))
 assert os['selected_ordinals']==[1,2]
 for row in load(OUT/'openiti_samples.json'):assert (RAW/'openiti_qanun.txt').read_bytes()[row['byte_start']:row['byte_end']].decode('utf-8')==row['text']
 # DOM reconstruction, independent from the ElementTree inventory maker.
 dom=minidom.parse(str(RAW/'perseus_pliny.xml'));body=dom.getElementsByTagNameNS('*','body')[0];divs=body.getElementsByTagNameNS('*','div');books=[d for d in divs if d.getAttribute('subtype')=='book'];saved=load(OUT/'perseus_structure.json');sections=[]
 for b in books:
  for c in b.childNodes:
   if c.nodeType==c.ELEMENT_NODE and c.localName=='div':sections.append(dict(book=b.getAttribute('n'),chapter=c.getAttribute('n')))
 assert [b.getAttribute('n') for b in books]==saved['books'] and len(books)==37 and sections==saved['sections'] and len(sections)==1116 and sections[:2]==saved['chosen']
 from collections import Counter
 tags=Counter(e.localName for e in body.getElementsByTagName('*'));tags['body']+=1;assert dict(tags)==saved['tags'];dom.unlink()
 for row in load(OUT/'readiness.json')['candidates']:assert row['extraction_ready']==all(v=='pass' for v in row['gates'].values())
 assert load(OUT/'public_exposure.json')['main_holdout_used']==False
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_readiness_structure','-v'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8');(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0,tests.stderr
 dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hash_checks=len(prior),http_attempts=len(m['attempts']),downloaded_body_bytes=m['body_bytes'],git_blobs_verified=blobs,gcs_md5_verified=1,tests=8,latin_books=37,latin_chapters=1116,english_headings=452,arabic_paragraph_markers=5922,hebrew_paragraphs=44,limitations=['Documentary language/rights/editorial judgments not independently certified.','Readiness does not certify token budgets, linguistic purity, textual accuracy or historical glyph fidelity.','Arabic named hierarchy absent from pinned conversion; remains unknown.']))
 print(load(OUT/'validation.json'),flush=True)
if __name__=='__main__':main()
