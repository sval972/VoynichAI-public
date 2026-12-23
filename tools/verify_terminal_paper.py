"""E048 document consistency checks; no new corpus computation."""
import sys,re,math
from pathlib import Path
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
from pypdf import PdfReader
from PIL import Image
prior=prior_checks();reg=load('data/metadata/E048_preregistration.json')
for name,key in [('protocol','sha256'),('selector_plan','selector_plan_sha256'),('prior_seal','prior_seal_sha256')]:assert sha(reg[name])==reg[key]
plan=load(reg['selector_plan']);ev=load('results/E048/v1/numeric_evidence.json');assert len(ev)==len(plan['selectors'])==212
assert len({r['id'] for r in ev})==212
for s,e in zip(plan['selectors'],ev):
 assert all(e[k]==v for k,v in s.items());assert sha(s['path'])==plan['source_hashes'][s['path']]==e['source_sha256'];v=load(s['path'])
 for key in s['selector']:v=v[key]
 assert v==e['value']
by={e['id']:e['value'] for e in ev}
ledger=load('results/E048/v1/claim_ledger.json')
for r in ledger:
 assert r['limit'] and r['evidence_ids'] and all(i in by for i in r['evidence_ids'])
anchors=load('results/E048/v1/documentary_anchors.json')
for r in anchors:
 assert sha(r['path'])==r['sha256'];txt=(ROOT/r['path']).read_text(encoding='utf-8-sig')
 for term,offset in r['anchors'].items():assert offset>=0 and txt.find(term)==offset
plot=load('results/E048/v1/figure_data.json');man=ROOT/'papers/terminal_mechanisms/v0.1/manuscript.md';md=man.read_text(encoding='utf-8');rows=0
for i,r in enumerate(plot['generator']):
 for k in ['variant','seed','words','m_words']:assert r[k]==by[f'generator_{i}_{k}']
 assert r['rate']==float(Fraction(r['m_words'],r['words']))
 line=f"| {r['variant']} | {r['seed']} | {r['m_words']:,} / {r['words']:,} | {100*r['rate']:.3f}% |";assert line in md;rows+=1
for r in plot['native']:
 v=by[f"control_{r['source']}_mean_folio_bpc"];assert r['gain_bpc']==v['Q']-v[r['model']]
for r in plot['reversal']:
 v=by[f"control_{r['source']}_{r['aggregation']}"];assert r['gain_bpc']==v['RM_LINE']-v['M_LINE']
for model in by['control_ZL_mean_folio_bpc']:
 line=f"| {model} | {by['control_ZL_mean_folio_bpc'][model]:.6f} | {by['control_IT_mean_folio_bpc'][model]:.6f} |";assert line in md;rows+=1
for source in ['ZL','IT']:
 values=[by[f'density_{source}_ALL_EVA_{k}'] for k in ['loci','tokens','characters','folio_count']];assert '| '+source+' | '+' | '.join(f'{x:,}' for x in values)+' |' in md;rows+=1
criteria=[('E046 r/m LINE over GLOBAL','RM_GLOBAL','RM_LINE','Pass'),('E046 l/m LINE over GLOBAL','LM_GLOBAL','LM_LINE','Pass'),('E046 iin/m LINE over GLOBAL','IIN_M_GLOBAL','IIN_M_LINE','Pass'),('E047 unpaired LINE over GLOBAL','M_GLOBAL','M_LINE','Fail'),('E047 r/m LINE over unpaired LINE','M_LINE','RM_LINE','Fail')]
for label,a,b,decision in criteria:
 counts=[sum(v[a]>v[b] for v in by[f'control_{s}_fold_mean_folio_bpc'].values()) for s in ['ZL','IT']]
 means=[by[f'control_{s}_mean_folio_bpc'][a]>by[f'control_{s}_mean_folio_bpc'][b] for s in ['ZL','IT']]
 assert ('Pass' if min(counts)>=4 and all(means) else 'Fail')==decision
 assert f'| {label} | {counts[0]}/5 | {counts[1]}/5 | {decision} |' in md;rows+=1
export=load('results/E048/v1/export.json');assert export['created_utc']>reg['frozen_utc']
for path,h in export['hashes'].items():assert sha(path)==h
for fig in export['figures']:
 for path in fig['files']:
  if path.endswith('.png'):
   im=Image.open(ROOT/path);assert min(im.size)>500 and min(im.convert('L').getextrema())<100
for link in re.findall(r'!\[[^]]*\]\(([^)]+)\)',md):assert (man.parent/link).is_file()
build=load('results/E048/v1/pdf_build.json')
assert sha(build['pdf'])==build['pdf_sha256'] and sha(build['markdown'])==build['markdown_sha256'] and sha('tools/build_terminal_paper_pdf_v3.py')==build['builder_sha256']
pdf=PdfReader(ROOT/build['pdf']);assert len(pdf.pages)==9;content=' '.join(' '.join(line for line in p.extract_text().splitlines() if not line.startswith('VoynichAI - internal research draft') and not line.isdigit()) for p in pdf.pages);flat=' '.join(content.split())
# Check every nonimage/table-separator manuscript line survives PDF extraction.
line_checks=0
for line in md.splitlines():
 if not line.strip() or line.startswith('![') or re.fullmatch(r'[|:\s-]+',line):continue
 clean=line.lstrip('# ').replace('`','')
 if line.startswith('|'):
  for cell in line.strip('|').split('|'):assert ' '.join(cell.split()) in flat,(line,cell)
 else:assert ' '.join(clean.split()) in flat,line
 line_checks+=1
assert len(re.findall(r'^\[[1-8]\] ',md,re.M))==8
qa=load('results/E048/v1/visual_qa.json');assert qa['pdf_sha256']==build['pdf_sha256'] and qa['pages_inspected']==list(range(1,10)) and qa['status']=='pass'
assert '## Plain-language explanation' in md
out=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),selectors=212,claim_ledger_entries=len(ledger),documentary_anchor_entries=len(anchors),table_rows=rows,pdf_pages=9,pdf_text_lines_checked=line_checks,figures=3,verifier_sha256=sha('tools/verify_terminal_paper.py'),scope='Document consistency and rendering; no new scientific experiment or peer review')
dump(ROOT/'results/E048/v1/validation.json',out);print(out)
