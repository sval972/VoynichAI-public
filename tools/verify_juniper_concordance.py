from pathlib import Path
from datetime import datetime,timezone
import sys
from pypdf import PdfReader
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=Path('results/E121/v1');reg=load('data/metadata/E121_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
e=load(OUT/'extraction.json');assert reg['frozen_utc']<e['created_utc'];assert sha('tools/extract_juniper_concordance.py')==e['extractor_sha256'];assert sha(e['source'])==e['source_sha256'];pdf=PdfReader(e['source']);assert len(pdf.pages)==e['page_count']==174;assert [r['pdf_page_number'] for r in e['pages']]==reg['pages'];review=load(OUT/'visual_review.json')['pages'];assert len(review)==12
for row,v in zip(e['pages'],review):
 assert sha(row['path'])==row['sha256']==v['sha256'];assert v['whole_page_reviewed'] and v['pdf_page']==row['pdf_page_number'] and v['printed_page']==row['pdf_page_number']-1;images=list(pdf.pages[row['pdf_page_index']].images);assert len(images)==1;saved=Image.open(row['path']);assert saved.tobytes()==images[0].image.tobytes() and saved.mode==images[0].image.mode
for c in load(OUT/'crops.json'):
 assert sha(c['source'])==c['source_sha256'] and sha(c['path'])==c['sha256'];original=Image.open(c['source']).crop(c['box']);saved=Image.open(c['path']);assert saved.tobytes()==original.tobytes() and saved.mode==original.mode
rows=load(OUT/'concordance.json');assert len(rows)==7 and rows[0]['reading']=='عرعر' and rows[3]['confidence'].startswith('tentative') and rows[3]['status'].startswith('apparent')
for r in rows:
 if 'crop_path' in r:assert sha(r['crop_path'])==r['crop_sha256']
d=load(OUT/'decision.json');assert d['prediction_pass'] and not any(d[k] for k in ['Greek_name_identified','edition_date_resolved','medieval_manuscript_spelling_certified','modern_species_certified','Voynich_anchor_accepted','main_holdout_used','reserved_Arabic_book_used']);prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixed_pages=12,source_page_pixel_replays=12,crop_pixel_replays=2,documentary_claims=7,prior_unique_hash_checks=len(prior),verification_scope='Exact extraction, crop/anchor identity and recorded visual judgments; not independent philological/taxonomic truth certification.',main_holdout_used=False,reserved_Arabic_book_used=False));print(load(OUT/'validation.json'))
