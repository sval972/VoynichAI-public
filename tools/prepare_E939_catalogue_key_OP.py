from pathlib import Path
import sys,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_154.json')['closed_scopes']==238
h=read('data/metadata/E938_observed_citation_hint.json');literal=h['literal'];assert literal=='Icfhr2016 hand-\nwritten document image binarization contest (h-dibco 2016)'and h['original_study_title_DOI_identity_NOT_VERIFIED']
key=literal.replace('hand-\nwritten','handwritten');assert '\n'not in key
URL='https://api.crossref.org/works?'+urllib.parse.urlencode([('query.title',key),('rows','1')]);history='data/metadata/E939_literal_catalogue_history.json';result=drive('data/metadata/OP006_source_history_index.json',dict(url=URL,sha256=None,PDF_pages=[]),history)
hits=[]
for folder in ['reports','literature/notes']:
 for p in(R/folder).glob('*.md'):
  text=p.read_text('utf8')
  if URL in text or 'api.crossref.org'in text or key.casefold()in text.casefold():hits.append(p.relative_to(R).as_posix())
reviewed=['reports/E928_ORIGINAL_TITLE_DOI_METADATA_REPORT.md','reports/E929_ORIGINAL_RECORD_UNAVAILABLE_REPORT.md','reports/E937_DISTINCT_2016_METADATA_UNAVAILABLE_REPORT.md','reports/E938_2016_RELATED_LOCATOR_NEGATIVE_REPORT.md']
write('data/metadata/E939_catalogue_key_preparation.json',dict(utc=now(),registered=False,executed=False,URL=URL,query_title_key=key,raw_observed_citation_literal=literal,exact_search_key_transformation='Replace ONLY hand-hyphen-LF-written with handwritten; preservecase/othercharacters; rawcitation unchanged',source_hint='data/metadata/E938_observed_citation_hint.json',source_hint_SHA256=sha('data/metadata/E938_observed_citation_hint.json'),source_window_SHA256=h['window_SHA256'],history_path=history,history_SHA256=sha(history),history_status=result['status'],manual_candidates=hits,reviewed_reports={p:sha(p)for p in reviewed},unreviewed_candidates=sorted(set(hits+[x['path']for x in result['document_hits']])-set(reviewed)),no_original_title_DOI_identity_date_or_independence_assumed=True,E938_originalFalse_and1570tail_CLOSED=True,E937_exactHTMLroute_and_old2010_2011_2019_scopes_not_repaired=True,no_IEEE8270154_or_citing_AAMpaper_body_recovery=True,catalogue_only_not_GT_or_paper_or_dataset_admission=True,no_source_or_native_body_request=True,index_miss_not_firstuse_pristine_or_independence=True))
print('E939 exactcatalogue-key/history prepared only; citation literal preserved, no request.')
