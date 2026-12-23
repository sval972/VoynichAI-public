from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.character_swap_control import plan
p=load('data/metadata/E524_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E524/v1');o.mkdir(parents=True,exist_ok=False)
q=subprocess.run([sys.executable,'-m','unittest','tests.test_character_swap_control','tests.test_segment_character_prior'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 16 tests' in q.stderr
segments=[dict(segment_index=r['segment_index'],group_id=r['source_segment']['group_id'],text=r['scoring_text'],original_source_segment=r['source_segment']) for r in load('results/E520/v1/external_scoring_segments.json')];dump(o/'preserved_segment_inputs.json',segments);folds=plan(segments,p['pair_limit'],p['min_training_count']);assert len(folds)==6;dump(o/'frozen_fold_candidate_plan.json',folds)
target=Path('data/metadata/E524_plan_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_any_model_fit_or_score=True,bindings={s.as_posix():sha(s) for s in o.iterdir() if s.is_file()}));print(dict(folds=6,selected_pairs=sum(len(f['selected_pairs']) for f in folds),eligible_pairs=sum(len(f['eligible_pairs']) for f in folds)),flush=True)
