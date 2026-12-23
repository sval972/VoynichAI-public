from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/LR004_consultation_scope_v1.json');assert not p.exists()
dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),general_version='0907.1558v3',general_text_pages_read=list(range(1,20)),general_render_pages_visually_checked=[4,6,7,9,11,13,19],general_published_bytes_acquired=False,general_published_equivalence_verified=False,voynich_2013_scope='abstract only; cached full HTML not consulted beyond extraction of abstract and bibliographic metadata',voynich_fulltext_native_tables_figures_read=False,new_native_corpus_content_parsed=False,review_claims_are_attributed_not_accepted=True,method_novelty_claim=False,closed_corpus_files_opened=False,review= 'reports/LR004_WORD_DISTRIBUTION_REVIEW.md',review_sha256=sha('reports/LR004_WORD_DISTRIBUTION_REVIEW.md'),search_scope_note='Prior turn searched distribution title/primary publisher/arxiv leads. Irrelevant biology DOI result was discarded; no claims depend on it. No exhaustive literature coverage asserted.'))
