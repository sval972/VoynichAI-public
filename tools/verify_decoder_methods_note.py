"""E080 evidence-selector, document, PDF and source-provenance audit."""
import sys,re,unicodedata,statistics
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E080/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E080_preregistration.json');export=load(out/'export.json');assert reg['frozen_utc']<export['created_utc'] and not export['new_corpus_computation'];assert export['exporter_sha256']==sha('tools/export_decoder_methods_note.py')
for p,h in {**reg['input_hashes'],**export['hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h,p
ev=load(out/'numeric_evidence.json');assert len(ev)==export['numeric_selectors']==147;assert len({r['id'] for r in ev})==len(ev)
for e in ev:
 assert sha(e['path'])==e['source_sha256'];val=load(e['path'])
 for k in e['selector']:val=val[k]
 assert val==e['value']
fd=load(out/'figure_data.json')
for r in fd['context']:
 q=[x for x in load('results/E079/v1/summary.json') if x['view']==r['view'] and x['arm']=='primary'];base=next(x for x in q if x['repetition']==0)
 for k in ['unigram_correct','bigram_correct','gains','regressions','net_gain']:assert r[k]==base[k]
 assert r['references']==[next(x['net_gain'] for x in q if x['repetition']==j) for j in range(1,10)]
for r in fd['uncertainty']:
 for policy in ['primary','singleton']:
  q=next(x for x in load('results/E077/v1/summary.json') if x['view']==r['view'] and x['arm']=='U' and x['stage']=='evaluation' and x['policy']==policy)
  for k in ['correct','emitted','wrong']:assert r[policy+'_'+k]==q[k]
for ext in ['png','svg']:assert sha(f'papers/decoder_controls/v0.1/figures/key_recovery.{ext}')==sha(f'results/E076/v1/control_recovery_comparison.{ext}')
s=(ROOT/'papers/decoder_controls/v0.1/manuscript.md').read_text(encoding='utf-8');tables=load(out/'tables.json');assert len(tables)==5
for table in tables.values():assert table in s
assert '## Plain-language explanation' in s and 'Not submitted, peer reviewed or published' in s and 'not a reproduction' in s
b=load(out/'pdf_build.json');assert sha(b['markdown'])==b['markdown_sha256'] and sha(b['pdf'])==b['pdf_sha256'] and sha('tools/build_decoder_methods_pdf.py')==b['builder_sha256'];reader=PdfReader(ROOT/b['pdf']);assert len(reader.pages)==b['pages']==7
texts=[]
for page in reader.pages:
 t=page.extract_text() or '';t=re.sub(r'^VoynichAI - internal research draft v0\.1 - not peer reviewed\s+\d+\s*','',t);texts.append(t)
clean=re.sub(r'\s+','',unicodedata.normalize('NFKC',''.join(texts)));checks=0
for line in s.splitlines():
 if not line.strip() or line.startswith('![') or re.fullmatch(r'[|: \-]+',line):continue
 plain=line.lstrip('# ').replace('`','').replace('|',' ');assert re.sub(r'\s+','',unicodedata.normalize('NFKC',plain)) in clean,line;checks+=1
qa=load(out/'visual_qa.json');assert qa['status']=='pass' and qa['pdf_sha256']==sha(b['pdf']) and len(qa['pages'])==7
for page in qa['pages']:assert sha(page['path'])==page['sha256']
manifest=load('data/metadata/E080_source_manifest.json');assert len(manifest['attempts'])==4 and manifest['search_queries']<=8 and manifest['reviewed_primary_papers']<=6 and manifest['downloaded_bytes']<=20_000_000
for r in manifest['attempts']:assert r['status']==200 and sha(r['path'])==r['sha256'] and (ROOT/r['path']).stat().st_size==r['bytes']
for r in load('data/metadata/E080_source_derivatives.json'):assert sha(r['source'])==r['sha256'] and sha(r['derivative'])==r['derivative_sha256'] and len(load(r['derivative']))==r['pages']
anchors=0
for c in load(out/'documentary_claims.json'):
 assert sha(c['derivative'])==c['derivative_sha256'];pp=load(c['derivative']);text=' '.join(pp[i-1]['text'] for i in c['pages']);normalized=re.sub(r'\s+',' ',re.sub(r'(\w)-\s+(\w)',r'\1\2',unicodedata.normalize('NFKC',text))).lower()
 for anchor in c['anchors']:assert anchor.lower() in normalized;anchors+=1
assert not load('data/metadata/E080_public_exposure.json')['main_holdout_computational_use']
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_decoder_methods_note.py'),prior_unique_hash_checks=len(prior),numeric_selectors=len(ev),tables=len(tables),manuscript_pdf_text_checks=checks,pdf_pages=7,source_papers=5,documentary_anchors=anchors,new_corpus_computation=False,visual_qa='pass'));print(load(out/'validation.json'))

