from pathlib import Path
import sys,hashlib,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
reg=load('data/metadata/LR042_scope_registration.json');ret=load('data/metadata/LR042_retention_registration.json');verify_bindings(reg['bindings']);verify_bindings(ret['bindings']);r=load('results/LR042/review.json');pages=load('results/LR030/text_pages.json');selected=[p for p in pages if p['pdf_page'] in reg['pages']]
assert r['consulted_results_pages']==[dict(pdf_page=p['pdf_page'],text_sha256=hashlib.sha256(p['text'].encode('utf8')).hexdigest(),characters=len(p['text'])) for p in selected] and [p['pdf_page'] for p in selected]==reg['pages']
assert r['source_pdf_sha256']==sha('literature/raw/LR030/Rozanova_Temerev_arxiv2608_17096v1.pdf');assert r['new_summary_words']==len(r['source_summary'].split())<=reg['new_source_summary_cap'] and r['combined_summary_words']==r['new_summary_words']+r['old_summary_words']<=180 and r['quotation_words']==0
report='reports/LR042_STATISTICAL_UNIT_RESULTS_COMPLETION_REPORT.md';text=Path(report).read_text(encoding='utf8');assert text.split('## Source-derived summary\n\n')[1].split('\n\nPrimary source:')[0]==r['source_summary'];assert all('**'+k+'.**' in text for k in ('Question','Approach','Findings','Limitations','Next step'))
links=re.findall(r'\]\(([^)]+)\)',text);local=[p for p in links if not p.startswith('https://')]
for p in local:assert (Path(report).parent/p).resolve().is_file()
assert r['predictions']==dict(D1='PASS',D2='NOT_ESTABLISHED',D3='NOT_READY') and r['figures_unrendered'] and r['no_empirical_replication'];e=load('results/LR042/documentary_exposure_review.json');assert e['new_views']==e['new_downloads']==e['new_queries']==0 and not e['new_native_features']
dump(Path('results/LR042/retention_validation.json'),dict(status='pass',six_existing_results_pages_retained=True,combined_source_summary_words=r['combined_summary_words'],local_links=len(local),old_versions_preserved=True,not_independent_scientific_validation=True))
bindings=dict(reg['bindings']);bindings.update(ret['bindings']);bindings['data/metadata/LR042_retention_registration.json']=sha('data/metadata/LR042_retention_registration.json')
note='LR042 remaining statistical-unit results text:D1PASS,D2NOT_ESTABLISHED,D3NOT_READY. PDF9–14/sections3.1–3.6 consulted from preservedv1; no physical letter/key/reading adopted. Annotation recovery differs from boundary truth; plots/pipeline unverified, prior version/input limits remain. Zero requests/views/native features; source summary budget/retention checked. Continue registered E387 controls, not replication or decipherment.'
print(dict(status='sealed',paths=seal('LR042',report,note,['literature/notes/LR042_statistical_unit_results_completion_scope.md'],'Bounded existing results-text documentary completion with explicit physical-unit and replication limits',bindings)))
