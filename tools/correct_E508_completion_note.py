from pathlib import Path
from datetime import datetime,timezone
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit,INDICES
assert load('results/E508/v1/independent_paper_audit.json')['local_links']==1004
paths=[];changed=[]
for name in INDICES:
 p=Path(name);text=p.read_text(encoding='utf8')
 if '30displays/1006local links' not in text:continue
 dest=Path('logs/project_state_archives')/(p.stem+'_pre_E508_note_correction.md');assert not dest.exists();shutil.copyfile(p,dest);paths.append(dest.as_posix());p.write_text(text.replace('30displays/1006local links','30displays/1004local links'),encoding='utf8');paths.append(name);changed.append(name)
assert len(changed)==4
report=Path('reports/E508_COMPLETION_NOTE_CORRECTION.md');report.write_text('''# E508 — Completion-index note correction

The completed paper audit checks1004local links. The manuscript/report/audit output already used this correct value; the later completion note appended to live research indexes mistakenly said1006. That note is now corrected to1004, with exact pre-correction index snapshots retained. Original seal/script/manifests and frozen manuscript/claim/figure/audit outputs unchanged. No scientific conclusion, claim definition or source result changes.

## Plain-language explanation

**Question.** Was the paper's link-check count recorded consistently?

**Approach.** We compared the summary note with the saved audit.

**Findings.** The note overstated the count by two; the actual audit and report were correct. The note is corrected and its original version preserved.

**Limitations.** This is bookkeeping, not a new result or external review.

**Next step.** Continue research using the audited paper and its unchanged evidence.
''',encoding='utf8');paths.append(report.as_posix())
receipt=Path('logs/E508_completion_note_correction.json');dump(receipt,dict(utc=datetime.now(timezone.utc).isoformat(),original_note_count=1006,audited_correct_count=1004,changed_live_indices=changed,archived_original_indices={s:sha(s) for s in paths if 'project_state_archives' in s},scientific_outputs_unchanged=True));paths+=['tools/correct_E508_completion_note.py',receipt.as_posix()]
registration_commit('E508_NOTE_CORRECTION_V1',paths,'Correct completion-index link count to the unchanged audited 1004, preserving original notes')
