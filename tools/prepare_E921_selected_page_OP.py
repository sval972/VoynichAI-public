from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_136.json')['closed_scopes']==220
a=read('results/E920/v1/independent_audit.json');assert a['P1']=='CANDIDATE_LITERAL_URL_ONLY'and a['prediction_pass']is True
url=a['projection']['selected_URL'];assert url=='https://vc.ee.duth.gr/dibco2019/'
history='data/metadata/E921_selected_page_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for p in(R/base).glob('*.md'):
  text=p.read_text(encoding='utf8')
  if url in text or 'vc.ee.duth.gr/dibco2019'in text.casefold():hits.append(p.relative_to(R).as_posix())
write('data/metadata/E921_selected_page_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,source_final='results/E920/v1/independent_audit.json',
 source_final_SHA256=sha('results/E920/v1/independent_audit.json'),source_seal_SHA256=sha('results/E920/report_artifact_manifest.json'),
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_exact_URL_or_path_candidates=hits,
 unreviewed_other_candidate_reports_require_read_before_registration=[p for p in hits if p!='reports/E920_BINARIZATION_LOCATOR_REPORT.md'],
 completed_source_review='E920pointer-only selection; first2019mixedprinted-handwritten/testing-release description, not ink GT or TRAINrole proof; same search source not independentpagebytes.',
 proposed_question='Does exactselectedpage explicitly define annotation abstraction and TRAIN/testing roles, or merely describe binarization/output and resource names?',
 source_window_exposure=dict(scalars=8000,unread_remainder_scalars=8294,remainder_closed=True),
 no_old_result_repaired_or_unselected2016_2018_substitution=True,no_page_GET_parser_asset_native_or_model=True,
 history_misses_not_firstuse_pristine_or_independence=True))
print('E921exactselectedpage history/preparation only; no new source request or reading.')
