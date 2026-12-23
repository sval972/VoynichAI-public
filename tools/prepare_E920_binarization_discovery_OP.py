from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_135.json')['closed_scopes']==219
url='https://vc.ee.duth.gr/';history='data/metadata/E920_proposed_binarization_root_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for path in(R/base).glob('*.md'):
  text=path.read_text(encoding='utf8').casefold()
  if 'vc.ee.duth.gr'in text or 'dibco'in text:hits.append(path.relative_to(R).as_posix())
basis=['reports/E398_INSTITUTIONAL_MINIM_ILLUSTRATION_REPORT.md','reports/E400_CATMUS_BYTES_FOOTER_REPORT.md',
 'reports/E401_CATMUS_METADATA_ROLES_REPORT.md','reports/E912_JOINING_UNCERTAINTY_REPORT.md','reports/E919_ANNOTATION_METHODS_UNAVAILABLE_REPORT.md']
write('data/metadata/E920_binarization_discovery_preparation.json',dict(utc=now(),registered=False,executed=False,
 proposed_root=url,proposed_root_status='PROPOSED_UNVERIFIED_INSTITUTIONAL_NAMESPACE_NOT_AUTHENTICATED_PROVIDER',
 proposed_tool_args=dict(search_query=[dict(q='site:vc.ee.duth.gr DIBCO ground truth training handwritten',domains=['vc.ee.duth.gr'])],response_length='short'),
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_domain_or_DIBCO_report_candidates=hits,
 read_before_registration=hits,basis_report_hashes={p:sha(p)for p in basis},
 reason='Known retained teaching illustration has overlay/priming and no layer truth; CATMuS selected schema is image/text metadata, not established ink labels; E919methods attempt unavailable. Seek a distinct proposed binarization-control methods lead, not a paper copy or closed-route rescue.',
 no_claim_of_DIBCO_source_identity_annotation_meaning_period_or_access=True,no_search_request_page_dataset_label_pixel_or_model=True,
 miss_not_firstuse_pristine_independence=True))
print('E920 proposed distinct binarization-methods discovery history/draft basis only; no query or source access.')
