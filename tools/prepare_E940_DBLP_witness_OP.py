from pathlib import Path
import sys,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_155.json')['closed_scopes']==239
p=read('data/metadata/E939_catalogue_key_preparation.json');target=p['query_title_key'];suffix=' (h-dibco 2016)';assert target.endswith(suffix);query=target[:-len(suffix)]
URL='https://dblp.org/search/publ/api?'+urllib.parse.urlencode([('q',query),('h','1'),('format','json')]);history='data/metadata/E940_literal_DBLP_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=URL,sha256=None,PDF_pages=[]),history)
hits=[]
for folder in ['reports','literature/notes']:
 for path in(R/folder).glob('*.md'):
  text=path.read_text('utf8').casefold()
  if 'dblp.org'in text or 'dblp.uni-trier.de'in text:hits.append(path.relative_to(R).as_posix())
reviewed=['reports/E938_2016_RELATED_LOCATOR_NEGATIVE_REPORT.md','reports/E939_CATALOGUE_KEY_UNAVAILABLE_REPORT.md','reports/E937_DISTINCT_2016_METADATA_UNAVAILABLE_REPORT.md','reports/E917_PUBLISHER_RECORD_PARTIAL_REPORT.md']
write('data/metadata/E940_DBLP_witness_preparation.json',dict(utc=now(),registered=False,executed=False,URL=URL,query_key=query,target_key_literal=target,source_citation='data/metadata/E938_observed_citation_hint.json',source_citation_SHA256=sha('data/metadata/E938_observed_citation_hint.json'),query_transformation='NewDBLPkeyuses alreadydocumented joined-hyphen searchkey PREFIXonly, omits terminal parenthetical resourcekey; rawcitation unchanged',source_namespace_and_endpoint_proposed_unverified_until_new_request=True,execution_context_plan='First actual request must launch require_escalated approvednetwork context; owned qualification remains networkfree; no defaultcontext fallback or oldroute replay',history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_DBLP_candidates=hits,reviewed_reports={path:sha(path)for path in reviewed},unreviewed_candidates=sorted(set(hits+[x['path']for x in h['document_hits']])-set(reviewed)),new_catalogue_witness_not_Crossref_replacement_or_source_copy=True,shared_bibliographic_origins_UNKNOWN=True,E939_originalNone_and_raw_header_worker_absences_preserved=True,E939_empty_metadata_directory_preserved=True,known_closed_IEEE_IDs=['8270154'],no_paper_GT_dataset_provider_holdout_or_native_admission=True,index_miss_not_firstuse_pristine_or_independence=True,no_network_or_source_body_request_yet=True))
print('E940 distinctDBLPwitness/history/context plan prepared only; no source call or oldroute retry.')
