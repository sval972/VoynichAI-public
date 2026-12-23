from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_156.json')['closed_scopes']==240
path='data/metadata/E941_proposed_namespace_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url='https://ieeexplore.ieee.org/',sha256=None,PDF_pages=[]),path)
hits=[]
for folder in ['reports','literature/notes']:
 for p in (R/folder).glob('*.md'):
  t=p.read_text('utf8').casefold()
  if any(x in t for x in ['ieeexplore.ieee.org','h-dibco2016','h-dibco 2016','handwritten document image binarization contest']):hits.append(p.relative_to(R).as_posix())
meta=[]
for p in (R/'data/metadata').glob('*.json'):
 if p.name.startswith('OP006_'):continue
 # Metadata only; do not inspect native text or any source-body artifacts.
 if p.stat().st_size>2*1024*1024:continue
 t=p.read_text('utf8').casefold()
 if any(x in t for x in ['ieeexplore.ieee.org','icfhr2016 handwritten document image binarization contest']):meta.append(p.relative_to(R).as_posix())
write('data/metadata/E941_search_preparation.json',dict(utc=now(),registered=False,executed=False,exact_call=dict(search_query=[dict(q='"Icfhr2016 handwritten document image binarization contest"')],response_length='short'),reason='E938 exposed literal citation hint, E939 and E940 left original title/DOI unassessed; query complete citation-derived phrase across web, unchanged IEEE locator grammar',history_path=path,history_SHA256=sha(path),history_status=h['status'],manual_report_candidates=hits,manual_metadata_candidates=meta,history_document_candidates=[x['path']for x in h['document_hits']],known_closed_document_IDs=['8270154'],E938_unread1570tail_CLOSED=True,E939_Crossref_E940_DBLP_and_E937_HTML_no_retry=True,index_miss_not_firstuse_pristine_or_independence=True,no_network=True))
print('E941 prospective history only. Reports:',hits,'Metadata candidate count:',len(meta))
