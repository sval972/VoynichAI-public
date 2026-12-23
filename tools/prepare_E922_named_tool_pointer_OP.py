from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_137.json')['closed_scopes']==221
a=read('results/E921/v1/independent_audit.json');assert a['P1']=='NO_QUALIFYING_SELECTED_GT_DEFINITION_IN_WINDOW'and a['prediction_pass']is False and a['secondary_TRAIN_prediction_pass']is False
url='https://vc.ee.duth.gr/dibco2019/';raw='data/raw/annotation_metadata/E921/entity.bin';fingerprint=sha(raw)
assert fingerprint=='8d32767573de30faf3c7b6a036592204f0628498e1618b8ac9d81b5849ce5399'
history='data/metadata/E922_source_metadata_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=fingerprint,PDF_pages=[]),history)
witnesses={}
for role in ['producer','reference']:
 path='results/E921/v1/extraction/'+role+'.json';r=read(path);assert r['role']==role and r['status']=='HTML_METADATA'and r['source_SHA256']==fingerprint and r['entity_bytes']==17201
 witnesses[role]=dict(path=path,bytes=(R/path).stat().st_size,SHA256=sha(path))
hits=[]
for base in ['reports','literature/notes']:
 for path in(R/base).glob('*.md'):
  text=path.read_text(encoding='utf8')
  if url in text or fingerprint in text:hits.append(path.relative_to(R).as_posix())
write('data/metadata/E922_named_tool_pointer_preparation.json',dict(utc=now(),registered=False,executed=False,source_URL=url,raw_source_SHA256=fingerprint,
 source_final_SHA256=sha('results/E921/v1/independent_audit.json'),source_seal_SHA256=sha('results/E921/report_artifact_manifest.json'),source_metadata_witnesses=witnesses,
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_source_candidates=hits,
 unreviewed_other_candidate_reports_require_read_before_registration=[p for p in hits if p not in ['reports/E920_BINARIZATION_LOCATOR_REPORT.md','reports/E921_LABEL_MEANING_ROLE_REPORT.md']],
 reviewed_priors='E921negativeGT/TRAINdefinition despite availableHTML,23staticanchorsWHOLELISTomitted; E920first2019selected/remainder8294closed, not newindependentdocuments.',
 proposed_exact_named_label='DIBCO 2011 Dataset and Evaluation Tool',
 proposed_question='Is the first specifically named evaluation-tool resource in the already read text represented by a complete unambiguous eligible static literal in separate retained metadata ledgers?',
 no_target_href_selection_HTML_reparse_request_resource_download_pixel_native_or_model=True,
 old_E921_both_false_and_unknown_semantics_roles_not_repaired=True,old_same_HTML_ledgers_not_independent_documents=True,
 history_misses_not_firstuse_pristine_or_independence=True))
print('E922localnamedtool-pointer preparation/sourcehistory only; no omittedhref selected or source reparsed/requested.')
