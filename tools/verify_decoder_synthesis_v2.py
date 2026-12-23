"""Independently verify E096 selectors, tables, source anchors and final PDF."""
import sys,re,unicodedata,json
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E096/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E096_preregistration.json');export=load(out/'export.json')
assert reg['frozen_utc']<export['created_utc'] and export['new_corpus_computation'] is False
assert sha(reg['protocol'])==reg['sha256'];assert sha('tools/export_decoder_synthesis_v2.py')==export['exporter_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
items=load(out/'numeric_evidence.json');assert len({r['id'] for r in items})==len(items)==140
for r in items:
 assert sha(r['path'])==r['source_sha256'];v=load(r['path'])
 for k in r['selector']:v=v[k]
 assert v==r['value'],r['id']
tables=load(out/'tables.json');md=ROOT/'papers/decoder_controls/v0.2/manuscript.md';s=md.read_text();assert len(tables)==6
for table in tables.values():assert table in s
# Recompute every new table row directly from sealed source records, not the selector exporter.
def parsed(key):return [[v.strip() for v in ln.strip('|').split('|')] for ln in tables[key].splitlines()[2:]]
checks=0
for cells in parsed('domain'):
 lang,arm=cells[0].split();q=load(f'results/E089/v1/{lang}/summary.json') if arm=='BALANCED' else load('results/E088/v1/summary.json');old='NEW' if arm=='PREFIX' else arm;r=next(r for r in q if r['language']==lang and r['arm']==old and r['repetition']==0)
 assert cells[1:]==[str(r['n']),str(r['target_present']),'/'.join(str(r[k]) for k in ['bigram_correct','bigram_wrong','bigram_abstained']),str(r['net_gain'])];assert sum(r[k] for k in ['bigram_correct','bigram_wrong','bigram_abstained'])==r['n'];checks+=1
for cells in parsed('position'):
 lang,arm=cells[0].split();q=load(f'results/E090/v1/{lang}/summary.json');rows=[next(r for r in q if r['arm']==arm and r['position']==pos) for pos in ['PREFIX','MIDDLE','TAIL']]
 assert cells[1:]==[str(rows[0]['n'])]+[str(r['bigram_correct']) for r in rows];checks+=1
for cells in parsed('order'):
 lang,pos=cells[0].split();r=next(r for r in load('results/E093/v1/summary.json') if r['language']==lang and r['position']==pos);assert cells[1:]==[str(r[k]) for k in ['groups','unrestricted_beats_all','length_conditioned_beats_all']];checks+=1
for cells,ix in zip(parsed('final')[:2],[3,19]):
 r=load(f'results/E095/v1/configuration_{ix:02}.json');n=r['denominators']['tokens'];a=r['mechanisms']['MISSING_ALLOWED']['coordinate_maxima'];assert not r['mechanisms']['MISSING_ALLOWED']['joint_envelope_sets'];assert cells[1:]==[str(n),' / '.join(map(str,a)),format(100*a[1]/n,'.3f')+'%'];checks+=1
for cells,k in zip(parsed('final')[2:],['HE_BIBLE_FIT','HE_INTRODUCTION']):
 r=load('results/E095/v1/summary.json')['controls'][k];a=[v['count'] for v in r['ranked']];n=r['words'];assert cells[1:]==[str(n),' / '.join(map(str,a)),format(100*a[1]/n,'.3f')+'%'];checks+=1
for key in ['counterexample','uncertainty']:assert tables['legacy_'+key]==load('results/E080/v1/tables.json')[key]
q=load('results/E092/v1/abstention_summary.json');d=load(out/'derived.json')['abstention'];assert d=={k:sum(r['comparisons'].get(k,0) for r in q) for k in ['greater','lower','equal']}==dict(greater=301,lower=347,equal=0)
assert sha('papers/decoder_controls/v0.2/figures/position_recovery.png')==sha('results/E090/v1/position_recovery.png')
def norm(x):return re.sub(r'\s+','',unicodedata.normalize('NFKC',x))
b=load(out/'pdf_build.json');assert sha(b['markdown'])==b['markdown_sha256'] and sha(b['pdf'])==b['pdf_sha256'] and sha('tools/build_decoder_synthesis_pdf_v2.py')==b['builder_sha256'];reader=PdfReader(ROOT/b['pdf']);assert len(reader.pages)==b['pages']==8
texts=[re.sub(r'VoynichAI - internal research draft v0\.2 - not peer reviewed\s+\d+\s*','',p.extract_text() or '') for p in reader.pages]
clean=norm(''.join(texts));linechecks=0
for line in s.splitlines():
 if not line.strip() or line.startswith('![') or re.fullmatch(r'[|: \-]+',line):continue
 assert norm(line.lstrip('# ').replace('`','').replace('|',' ')) in clean,line;linechecks+=1
assert '## Plain-language explanation' in s and 'below the true key on both later passages' in s
qa=load(out/'visual_qa.json');assert qa['status']=='pass' and qa['pdf_sha256']==sha(b['pdf']) and len(qa['pages'])==8
for p in qa['pages']:assert sha(p['path'])==p['sha256']
manifest=load('data/metadata/E096_source_manifest.json');assert len(manifest['attempts'])<=12 and manifest['downloaded_bytes']<=20_000_000 and manifest['search_queries']<=8 and manifest['direct_web_opens']<=8 and manifest['new_primary_papers']<=4
for r in manifest['attempts']:assert r['status']==200 and r['is_pdf'] and sha(r['path'])==r['sha256'] and (ROOT/r['path']).stat().st_size==r['bytes']
for d in load('data/metadata/E096_source_derivatives.json'):assert sha(d['source'])==d['sha256'] and sha(d['derivative'])==d['derivative_sha256'] and len(load(d['derivative']))==d['pages']
anchors=0
for c in load(out/'documentary_claims.json'):
 assert sha(c['derivative'])==c['derivative_sha256'];pp=load(c['derivative']);text=norm(' '.join(pp[i-1]['text'] for i in c['pages'])).lower().replace('-','')
 for anchor in c['anchors']:assert norm(anchor).lower().replace('-','') in text,(c['id'],anchor);anchors+=1
revision=load(out/'editorial_revision.json')
for p,h in revision['originals'].items():assert sha(p)==h
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hash_checks=len(prior),numeric_selectors=len(items),new_table_rows_independently_checked=checks,tables=6,manuscript_pdf_text_checks=linechecks,pdf_pages=8,documentary_anchors=anchors,new_primary_papers=3,new_corpus_computation=False,visual_qa='pass')
dump(out/'validation.json',v);print(v)
