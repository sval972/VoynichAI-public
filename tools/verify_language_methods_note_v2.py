"""E062 source-selector, manuscript/PDF text, and visual-QA provenance audit."""
import sys,re,hashlib
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
reg=load('data/metadata/E062_preregistration.json');prior=prior_checks();assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
export=load('results/E062/v1/export.json');assert export['created_utc']>reg['frozen_utc'] and export['exporter_sha256']==sha('tools/export_language_methods_note.py') and not export['new_corpus_computation']
evidence=load('results/E062/v1/numeric_evidence.json');assert len(evidence)==65
for e in evidence:
 assert sha(e['path'])==e['source_sha256'];value=load(e['path'])
 for k in e['selector']:value=value[k]
 assert e['value']==value
for p,h in export['hashes'].items():assert sha(p)==h
edition=load('results/E062/v1/edition_v02.json');assert not edition['scientific_changes'] and edition['refiner_sha256']==sha('tools/refine_language_note_v02.py')
for p,h in edition['hashes'].items():assert sha(p)==h
old=(ROOT/'papers/language_fingerprints/v0.1/manuscript.md').read_text(encoding='utf-8');new=(ROOT/'papers/language_fingerprints/v0.2/manuscript.md').read_text(encoding='utf-8');assert sha('papers/language_fingerprints/v0.1/manuscript.md')==edition['original_manuscript_sha256'] and sha('papers/language_fingerprints/v0.2/manuscript.md')==edition['refined_manuscript_sha256']
assert re.findall(r'\d+(?:\.\d+)?',old.replace('v0.1','VERSION'))==re.findall(r'\d+(?:\.\d+)?',new.replace('v0.2','VERSION'))
tables=load('results/E062/v1/tables.json');expected_rows=[]
for r in tables['sorting']:
 source=load('results/E050/v1/results.json')['configurations'][r['witness']+'|'+r['view']]
 for k in ['tokens','lower_bound','upper_bound','lower_fraction','upper_fraction']:assert r[k]==source[k]
 expected_rows.append('|'+r['witness']+' '+('EVA' if r['view']=='EVA_CODEPOINT' else 'STA')+'|'+str(r['tokens'])+'|'+str(r['lower_bound'])+' to '+str(r['upper_bound'])+'|'+f"{100*r['lower_fraction']:.2f} to {100*r['upper_fraction']:.2f}%"+'|')
for r in tables['metrics']:
 source=load('results/E061/v1/results.json')
 for method in ['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY']:assert r[method]==source['configurations'][r['batch']+'|'+r['panel']+'|'+method]['evaluation_summary']['unique_correct']
 assert r['agreement']==next(x['same_unique'] for x in source['pattern_length_agreement'] if x['batch']==r['batch'] and x['panel']==r['panel'] and x['role']=='evaluation');expected_rows.append('|'+r['batch']+' '+r['panel']+'|'+'|'.join(str(r[k]) for k in ['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY','agreement'])+'|')
for r in tables['proxy']:
 t=r['target'];expected_rows.append('|'+r['family']+'|'+str(r['correct'])+'|'+str(r['zero_error'])+'|'+(str(t['accepted_wrong'])+' / '+str(t['absent_false_accepts']) if t else 'Unreachable')+'|')
for line in expected_rows:assert line in old and line in new
assert '## Plain-language explanation' in new and 'not submitted, peer reviewed or published' in new and 'not the original' in new
text_checks=0
for version,meta in [('v0.1','pdf_build.json'),('v0.2','pdf_build_v02.json')]:
 b=load('results/E062/v1/'+meta);assert sha(b['markdown'])==b['markdown_sha256'] and sha(b['pdf'])==b['pdf_sha256'];reader=PdfReader(ROOT/b['pdf']);assert len(reader.pages)==b['pages']==6;combined=''.join(p.extract_text() or '' for p in reader.pages);clean=re.sub(r'\s+','',combined)
 for line in (ROOT/b['markdown']).read_text(encoding='utf-8').splitlines():
  if not line.strip() or line.startswith(('![','<!--')) or re.fullmatch(r'[|: \-]+',line):continue
  plain=line.lstrip('# ').replace('`','');plain=plain.replace('|',' ') if line.startswith('|') else plain;assert re.sub(r'\s+','',plain) in clean,(version,line);text_checks+=1
 qa=load('results/E062/v1/visual_qa.json')
assert qa['status']=='pass' and qa['pdf_sha256']==sha('output/pdf/voynich_language_fingerprints_v0_2.pdf') and len(qa['pages'])==6
for page in qa['pages']:assert sha(page['path'])==page['sha256']
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),numeric_selectors=65,table_rows=len(expected_rows),manuscript_pdf_text_checks=text_checks,final_pdf_pages=6,editions_preserved=2,verifier_sha256=sha('tools/verify_language_methods_note_v2.py'),new_corpus_computation=False,visual_qa_status='pass');dump(ROOT/'results/E062/v1/validation.json',v);print(v)
