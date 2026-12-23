from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
D=Path('literature/raw/LR025');out=Path('data/metadata/LR025_retention_manifest.json');assert not out.exists()
reg=load('data/metadata/LR025_scope_registration.json');retry=load('data/metadata/LR025_retry_registration.json')
assert sha(reg['scope'])==reg['sha256']
for p,h in retry['hashes'].items():assert sha(p)==h
pages={5:'edition title;1940;unpaginated',100:'French entry22;printed14;body versus editorial commentary',306:'Latin index;printed220;entry numbers distinct from pages',408:'edited Arabic;printed7;locator only;no additional claim',409:'edited Arabic;printed6;entry22;not original manuscript',410:'edited Arabic;printed5;locator only;no additional claim',411:'edited Arabic;printed4;locator only;no additional claim',412:'edited Arabic introduction;printed3;locator only;no additional claim'}
assert len(list((D/'page_previews').glob('*.png')))==len(pages)==8
consultation=D/'consultation_map.json';assert not consultation.exists()
dump(consultation,dict(consulted_utc=datetime.now(timezone.utc).isoformat(),source_sha256=sha(D/'b31362679_1940_edition.pdf'),pages=[dict(pdf_page=p,path=(D/f'page_previews/page_{p:03d}.png').as_posix(),sha256=sha(D/f'page_previews/page_{p:03d}.png'),visually_consulted=True,role=role) for p,role in pages.items()],original_manuscript_not_consulted=True,transliteration_and_taxon_not_a_native_mapping=True))
report='reports/LR025_HISTORICAL_JUNIPER_ENTRY_REPORT.md'
paths=[p.as_posix() for p in D.rglob('*') if p.is_file()]+[report,'tools/verify_LR025_retention.py','tools/freeze_LR025_retention_and_audit.py']
for p in paths:
 if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf-8'))
requests=[dict(artifact=(D/name).as_posix(),queries=q,retrievals=r) for name,q,r in [('01_search_return.json',2,0),('02_open_return.json',0,2),('03_search_return.json',2,0),('04_open_return.json',0,1),('05_archive_click_return.json',0,1),('06_archive_metadata_return.json',0,1),('07_archive_metadata_request.json',0,1),('08_archive_metadata_request.json',0,1)]]
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},scope_registration_sha256=sha('data/metadata/LR025_scope_registration.json'),retry_registration_sha256=sha('data/metadata/LR025_retry_registration.json'),requests=requests,search_queries=4,retrieval_attempts=7,download_count=1,visual_pages=8,budget_closed=True,derived_prose_word_upper_bound=180,quoted_words_upper_bound=20,word_limits_manual_not_semantic_automation=True,original_manuscript_unread=True,no_native_model_or_sound_adoption=True))
registration_commit('LR025_retention',paths+[out.as_posix()],'Freeze historical juniper entry reading, complete source retention and audit')
print(dict(status='retention and audit frozen',pages=8))
