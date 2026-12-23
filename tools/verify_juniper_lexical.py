from pathlib import Path
from datetime import datetime,timezone
import sys,re,json,unicodedata,html,hashlib
from pypdf import PdfReader
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=Path('results/E120/v1');reg=load('data/metadata/E120_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
ops=load(OUT/'operations.json');assert len(ops['queries'])==8 and ops['web_opens']==sum(len(x['items']) for x in ops['web_open_attempts'])==10;assert ops['conservative_page_budget_used']==ops['web_opens']+len(ops['local_scan_pages_inspected'])==12;assert ops['local_scan_downloads']==1 and ops['scan_bytes']<83886080;sources=load(OUT/'sources.json');assert len(sources)==6
for r in load(OUT/'downloads.json'):
 if r['outcome']=='saved':assert sha(r['target'])==r['sha256'] and Path(r['target']).stat().st_size==r['bytes']
for s in sources:
 if 'local' in s:assert sha(s['local'])==s['sha256']
anchors=load(OUT/'anchors.json');assert len(anchors)==5
for a in anchors:assert sha(a['stored'])==a['stored_sha256']
web={r['key']:r['result'] for r in load(OUT/'web_records.json')};assert anchors[0]['literal'] in web['E120_open3'];assert 'عرعر: ديسقوريدوس' in web['E120_open3'];assert '1248' in web['E120_open1'];assert 'failed' in web['E120_open1'].lower()
s=Path('data/raw/E120_sources/hebrew_verse.html').read_text(encoding='utf-8');offset=s.index('props:')+len('props:');p,end=json.JSONDecoder().raw_decode(s[offset:].lstrip());t=p['initialPanels'][0]['text'];target=t['he'][5];a=anchors[1];assert a['literal'] in target;assert ''.join(c for c in a['literal'] if not unicodedata.combining(c))==a['consonants']=='כערער' and a['consonants'][1:]==a['core']=='ערער';assert 'tamarisk' in t['text'][5] and 'uncertain' in t['text'][5];assert 'destitute' in html.unescape(Path('data/raw/E120_sources/bdb_6199.html').read_text(encoding='utf-8'))
scan=load(OUT/'scan_extraction.json');assert sha(scan['source'])==scan['source_sha256'];pdf=PdfReader(scan['source']);assert len(pdf.pages)==scan['page_count']==174
for r in scan['pages']:
 assert sha(r['path'])==r['sha256'];image=list(pdf.pages[r['pdf_page_index']].images);assert len(image)==1 and list(image[0].image.size)==r['dimensions']
 from PIL import Image
 saved=Image.open(r['path']);assert saved.mode==image[0].image.mode and saved.tobytes()==image[0].image.tobytes()
decision=load(OUT/'decision.json');assert not any(decision[k] for k in ['main_holdout_used','reserved_Arabic_book_used','botanical_identification','phonetic_mapping']);assert reg['frozen_utc']<min(r['retrieved_utc'] for r in load(OUT/'downloads.json'));prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),sources=6,anchors=5,queries=8,conservative_page_budget_used=12,download_bytes=9560895,source_pages_pixel_replayed=2,prior_unique_hash_checks=len(prior),main_holdout_used=False,reserved_Arabic_book_used=False));print(load(OUT/'validation.json'))
