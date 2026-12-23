from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
reg=load('data/metadata/LR046_scope_registration.json');verify_bindings(reg['bindings'])
report='reports/LR046_OPEN_MEDIEVAL_BENCHMARK_READINESS_REPORT.md';t=Path(report).read_text(encoding='utf8')
assert all('**'+k+'.**' in t for k in ['Question','Approach','Findings','Limitations','Next step'])
names=['Dataset card','Repository and training-list','Dataset provenance page','General-principles']
summaries={k:t.split('**'+k+' summary.** ')[1].split('\n\n')[0] for k in names};assert all(len(v.split())<=reg['source_summary_cap_words'] for v in summaries.values())
raw=['literature/raw/LR046_web_call'+str(i)+'.json' for i in range(1,4)];assert all(Path(p).is_file() for p in raw)
Path('results/LR046').mkdir(parents=True,exist_ok=True)
dump(Path('results/LR046/review.json'),dict(completed_utc=datetime.now(timezone.utc).isoformat(),source_summaries=summaries,summary_words={k:len(v.split()) for k,v in summaries.items()},quote_words=0,raw_bindings={p:sha(p) for p in raw},budget_actual=dict(queries=1,opens=5,finds=0,ordinary_requests=0,downloads=0,views=0),predictions=dict(D1='DOCUMENTED',D2='PARTIAL_DOCUMENTARY',D3='READY_AS_STATED',D4='NOT_ESTABLISHED'),ready_only_for_separately_frozen_acquisition_probe=True,incidental_teaching_transcription_exposure=True,no_dataset_or_native_feature_processing=True,all_budgets_closed=True))
dump(Path('results/LR046/retention_validation.json'),dict(status='pass',all_primary_returns_and_links_preserved=True,no_binary_or_example_image_acquisition=True,incidental_documentary_exposure_not_pristine=True,protected_labels_closed=True))
bindings=dict(reg['bindings']);bindings['data/metadata/LR046_scope_registration.json']=sha('data/metadata/LR046_scope_registration.json')
note='LR046 open medieval benchmark: CATMuS primary card, provenance, conventions and first training-file route documented. D1 DOCUMENTED, D2 PARTIAL_DOCUMENTARY, D3 READY_AS_STATED for acquisition probe, D4 NOT_ESTABLISHED. One query/five opens; no binary, labels or image views. Graphemic labels simplify form variation; incidental teaching text exposure preserved. Next frozen bounded acquisition and metadata-only partition setup.'
print(dict(status='sealed',summary_words={k:len(v.split()) for k,v in summaries.items()},paths=seal('LR046',report,note,raw+['literature/notes/LR046_open_medieval_benchmark_scope.md'],'Primary open medieval benchmark readiness without dataset acquisition or native feature design',bindings)))
