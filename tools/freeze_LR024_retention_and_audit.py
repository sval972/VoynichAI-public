from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha,load
from tools.research_checkpoint_helpers import registration_commit
meta=Path('data/metadata/LR024_retention_manifest.json');assert not meta.exists()
reg=load('data/metadata/LR024_scope_registration.json');assert sha(reg['scope'])==reg['sha256']
raw=sorted(Path('literature/raw/LR024').glob('*.json'));assert len(raw)==4
requests=[dict(artifact=raw[0].as_posix(),type='search',queries=2,retrievals=0),dict(artifact=raw[1].as_posix(),type='open',queries=0,retrievals=3),dict(artifact=raw[2].as_posix(),type='open',queries=0,retrievals=3),dict(artifact=raw[3].as_posix(),type='search',queries=2,retrievals=0)]
report='reports/LR024_FINITE_STATE_EVIDENCE_METHODS_REVIEW.md';index='literature/notes/LR024_finite_state_evidence_index.md'
paths=[p.as_posix() for p in raw]+[report,index,'tools/verify_LR024_retention.py','tools/freeze_LR024_retention_and_audit.py']
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf-8'))
dump(meta,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),requests=requests,search_queries=4,retrievals=6,budget_closed=True,scope_registration_sha256=sha('data/metadata/LR024_scope_registration.json'),hashes={p:sha(p) for p in paths},derived_prose_word_upper_bounds={'OpenFst_quick_tour':180,'Mohri_Pereira_Riley_paper_plus_metadata':180,'Mohri_distance_page':100},quoted_words=0,no_corpus_solver_or_native_reading=True,read_limits=dict(OpenFst_quick_tour='returned text through weight section',paper='search-returned composition excerpt plus metadata; full PDF and figures unverified',distance='search-returned author description; linked papers unread'),access_failure='separate OpenFst shortest-path open returned Internal Error'))
registration_commit('LR024_retention',paths+[meta.as_posix()],'Freeze finite-state methods reading, access limits and retention audit')
print(dict(status='retention and audit frozen'))
