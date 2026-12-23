from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
needle='"Voynich" "segmentation"';documents={};matches=[]
for folder in ['experiments','reports']:
 for p in (R/folder).glob('*.md'):
  if 'E1043'in p.name:continue
  text=p.read_text(encoding='utf8');relative=p.relative_to(R).as_posix();documents[relative]=sha(relative)
  if needle in text:matches.append(relative)
write('data/metadata/E1043_bounded_exact_query_review.json',dict(utc=now(),literal=needle,folders=['experiments/*.md','reports/*.md'],new_E1043_documents_excluded=True,document_count=len(documents),bindings=documents,matching_paths=matches,exact_literal_scan_completed_after_initial_registration_before_implementation=True,clarification='Initial prior-scope note referred to the selected completed protocol review, not an exhaustive exact-literal search. This new scan is bounded to authored Markdown, never a first-use or source-independence certificate.',raw_notes_sources_tails_not_scanned=True))
print('E1043 bounded authored exact-query scan:',len(documents),'documents,',len(matches),'matching paths; no first-use claim.')
