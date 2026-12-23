from pathlib import Path
from hashlib import sha256
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
cfg=load('data/metadata/LR089_preregistration.json');verify_bindings(cfg['bindings'])
p=Path('literature/raw/LR089/01_primary_provenance_pages.json');b=p.read_bytes();v=json.loads(b);assert [r['ref_id'] for r in v['args']['open']]==cfg['urls'] and len(v['args']['open'])==3 and 'search_query' not in v['args']
s=v['result'];assert isinstance(s,str)
for text in ['Project Director: Mark Schiefsky','Executive Editor: Ioanna Papadopoulou','Chief Scientific Editor: Alain Touwaide','Web Content Curator: Emanuela Appetiti','first-hand scholarly examination','numbers are sequential from 1 to n','Anonymous texts without a title','About PhytEikon']:assert text in s,text
assert s.count('Redirected to URL:')==3 and 'Internal Error' not in s
out=Path('results/LR089/v1');out.mkdir(parents=True,exist_ok=False)
dump(out/'provenance_decision.json',dict(project_staff_named=True,general_firsthand_metadata_claim=True,index_specific_signed_transcription='UNKNOWN_IN_REVIEWED_PAGES',independent_caption_double_read='UNKNOWN_IN_REVIEWED_PAGES',measured_caption_error_rate='UNKNOWN_IN_REVIEWED_PAGES',immutable_index_edition='UNKNOWN_IN_REVIEWED_PAGES',explicit_index_reuse_grant='UNKNOWN_IN_REVIEWED_PAGES',digital_assistant_not_assumed_author=True,editorial_titles_not_assumed_literal_captions=True,sequence_not_assumed_folio=True,selected_caption_pixel_truth=False,existing_conflicts_preserved=True,methodology_essay_unread=True,known_priming_preserved=True))
dump(Path('results/LR089/retention_validation.json'),dict(all_complete=True,tool_record=p.as_posix(),sha256=sha256(b).hexdigest(),bytes=len(b),page_opens=3,redirects=3,searches=0,images=0,all_urls_source_linked=True,budget_closed=True,original_http_body_claimed=False))
paths=[p.as_posix()]
print(seal('LR089','reports/LR089_SCHOLARLY_PROVENANCE_REPORT.md','LR089threeprimaryprojectdocumentationpages retained:scholarlyteam/firsthandmetadata described; titles/foliation editoriallayers explicit. Item-specificcaptionaccuracy/version/rights UNKNOWNinreviewedscope; no images/nativeuse, budgetclosed.',paths,'Documented project-level scholarly provenance with explicit item-level uncertainty, no independently verified caption',cfg['bindings']))
