from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('reports/LR105_NEW_ANNOTATION_SOURCE_READINESS_REPORT.md');text=p.read_text(encoding='utf8');paragraph=text.split('## Source-derived finding')[1].split('This paragraph')[0].strip();assert len(paragraph.split())==83
q=Path('results/LR105/wordcount_erratum.json');assert not q.exists();dump(q,dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,original_report_preserved_sha256=sha(p),original_unverified_count_withdrawn=94,corrected_whitespace_count_including_markdown_citation_label=83,under_source_word_budget=200,erratum_sha256=sha('reports/LR105_WORD_COUNT_ERRATUM.md'),checker_sha256=sha(__file__),no_source_or_readiness_conclusion_changed=True))
