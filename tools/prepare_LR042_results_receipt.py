from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/LR042_scope_registration.json');verify_bindings(reg['bindings']);pages=load('results/LR030/text_pages.json');selected=[p for p in pages if p['pdf_page'] in reg['pages']];assert [p['pdf_page'] for p in selected]==reg['pages']
R=Path('results/LR042');assert not R.exists();R.mkdir(parents=True)
report=Path('reports/LR042_STATISTICAL_UNIT_RESULTS_COMPLETION_REPORT.md');text=report.read_text(encoding='utf8');summary=text.split('## Source-derived summary\n\n')[1].split('\n\nPrimary source:')[0];words=len(summary.split());assert words<=reg['new_source_summary_cap'] and words+reg['old_source_summary_words']<=reg['total_source_summary_cap']
import hashlib
dump(R/'review.json',dict(completed_utc=datetime.now(timezone.utc).isoformat(),source='arxiv2608.17096v1',source_pdf_sha256=sha('literature/raw/LR030/Rozanova_Temerev_arxiv2608_17096v1.pdf'),consulted_results_pages=[dict(pdf_page=p['pdf_page'],text_sha256=hashlib.sha256(p['text'].encode('utf8')).hexdigest(),characters=len(p['text'])) for p in selected],sections='3.1–3.6',source_summary=summary,new_summary_words=words,old_summary_words=reg['old_source_summary_words'],combined_summary_words=words+reg['old_source_summary_words'],quotation_words=0,predictions=dict(D1='PASS',D2='NOT_ESTABLISHED',D3='NOT_READY'),figures_unrendered=True,no_empirical_replication=True))
dump(R/'documentary_exposure_review.json',dict(existing_unlocated_examples_and_pooled_statistics_documentary_only=True,new_native_features=False,protected_folios_not_opened=True,new_queries=0,new_downloads=0,new_views=0,old_exposure_records_and_failures_preserved=True))
p=Path('data/metadata/LR042_retention_registration.json');assert not p.exists();fs=['data/metadata/LR042_scope_registration.json',report.as_posix(),'results/LR042/review.json','results/LR042/documentary_exposure_review.json','tools/prepare_LR042_results_receipt.py','tools/verify_and_seal_LR042_results.py'];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in fs},audit_scope='Existing exact source bytes/consultation/summary/exposure retention, not scientific replication'));print(dict(summary_words=words,combined_words=words+reg['old_source_summary_words']))
