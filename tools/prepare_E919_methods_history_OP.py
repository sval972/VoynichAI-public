from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_134.json')['closed_scopes']==218
a=read('results/E914/v1/independent_audit.json')
url=a['projection']['unique_candidate_URLs'][1]
assert url=='https://diuf.unifr.ch/main/hisdoc/sites/diuf.unifr.ch.main.hisdoc/files/uploads/hisdoc2.0-publications/2016-icfhr-divahisdb.pdf'
history='data/metadata/E919_methods_PDF_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[1,2,3,4]),history)
hits=[]
for base in ['reports','literature/notes','experiments']:
 for p in (R/base).glob('*.md'):
  text=p.read_text(encoding='utf8')
  if url in text or '2016-icfhr-divahisdb'in text.casefold():hits.append(p.relative_to(R).as_posix())
write('data/metadata/E919_methods_history_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,known_SHA256=None,proposed_physical_PDF_pages=[1,2,3,4],
 exact_literal_source='results/E914/v1/independent_audit.json',source_final_SHA256=sha('results/E914/v1/independent_audit.json'),
 original_pointer_disposition='UNSELECTED in E914; search excerpt already documentary-exposed, not new acquisition or pristine evidence',
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_exact_URL_or_filename_document_candidates=hits,
 proposal='Distinct primary annotation-methods question for the originally unselected literal, not E917competition-record bibliography or repaired source attempt; identity/version unknown until actually read.',
 no_request_parse_page_or_pixel_view=True,bounded_lookup_misses_not_firstuse_or_independence=True))
print('E919 literal URL/pages1-4 history prepared only; no PDF request or reading.')
