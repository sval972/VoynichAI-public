from pathlib import Path
from datetime import datetime,timezone
import sys,json,re,hashlib,unicodedata,subprocess
sys.path.insert(0,str(Path.cwd()))
from pypdf import PdfReader
import pdfplumber
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/LR009/v1');m=load('data/metadata/LR009_HTTP_manifest_v2.json');rec=m['responses'][0];raw=Path(rec['path']);assert raw.read_bytes().startswith(b'%PDF-') and raw.stat().st_size==2563905 and hashlib.md5(raw.read_bytes()).hexdigest()=='562fecb3b3bd80ee9e3f307d05383f06' and sha(raw)==rec['sha256'];pages=load('data/processed/LR009_naibbe_methods/supplement_pages.json');assert len(pages)==48 and all(z['pdf_page']==i+1 and z['role']=='DOCUMENTARY_PUBLIC_DISCOVERY' for i,z in enumerate(pages));reader=PdfReader(raw);assert len(reader.pages)==48
for i,p in enumerate(reader.pages):assert p.extract_text()==pages[i]['text']
with pdfplumber.open(raw) as p:
 assert len(p.pages)==48;independent=[dict(pdf_page=i+1,text=z.extract_text() or '',role='DOCUMENTARY_PUBLIC_DISCOVERY') for i,z in enumerate(p.pages)]
dump(O/'independent_pdfplumber_pages.json',independent)
anchors=[(2,'S1.2.'),(5,'does not purport to be a decryption'),(13,'S1 Table 2.'),(15,'decryption ambiguity'),(15,'reserved for a unigram D'),(19,'null'),(24,'S2.4.'),(25,'context clues'),(25,'polyphonic'),(34,'exploratory tests'),(34,'GRG nonlinear optimization'),(35,'Fit the option ratios'),(35,'Fit the letter frequencies'),(36,'Latin'),(36,'German'),(37,'directly led to the development'),(40,'Portuguese'),(41,'Late medieval Italian'),(42,'German'),(44,'mean square fluctuation')]
def compact(t):return ''.join(unicodedata.normalize('NFKC',t).split()).casefold()
rows=[]
for page,a in anchors:
 assert compact(a) in compact(pages[page-1]['text']) and compact(a) in compact(independent[page-1]['text']),(page,a);rows.append(dict(pdf_page=page,anchor=a,verified_in_both_extractions=True))
dump(O/'method_anchors.json',rows);render=load('data/processed/LR009_naibbe_methods/render_manifest.json');assert len(render['rendered'])==9
for z in render['rendered']:assert sha(z['path'])==z['sha256'] and z['returncode']==0
for tag in ('LR009_original_methods_v1','LR009_supplement_header_repair_v2','LR009_method_page_render_v1'):
 g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
old=load('data/metadata/LR009_HTTP_manifest.json');assert [z['status'] for z in old['responses']]==[406,403]
for z in old['responses']:assert sha(z['path'])==z['sha256']
ex=load('data/metadata/LR009_documentary_exposure.json');ex.update(human_text_read_pages=48,visually_inspected_pages=[5,13,15,24,25,35,37,40,44],additional_documentary_folio_mentions=['folios83and84_without_side','f103r-through-f116r_section_range'],known_Latin_Voynichesque_example='Pliny_Natural_History_book16_first34words_S2Figure2',examples_no_fresh_confirmation_or_feature_design=True);dump(Path('data/metadata/LR009_documentary_exposure_v2.json'),ex);prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),supplement_bytecount_MD5_SHA256_verified=True,documentary_text_pages=48,second_PDF_library_pages=48,method_anchors_verified=20,relevant_visual_pages_inspected=9,formula_text_extraction_uncertainty_retained=True,original406_and_main403_failures_preserved=True,main_PDF_unavailable=True,workbook_not_acquired=True,no_closed_file_or_new_native_statistic=True,prior_unique_hash_checks=len(prior)));print(dict(status='pass',pages=48,anchors=20,main_PDF=False))
