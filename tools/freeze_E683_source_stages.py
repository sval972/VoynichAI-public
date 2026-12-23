from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E683_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='source_code':
    paths=['tools/build_E683_source_job.py','tools/evaluate_E683_source_job.py','tools/compare_E683_reader_baseline.py','tools/freeze_E683_source_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
    cfg=load('data/metadata/E683_preregistration.json');manifest=load(cfg['relation_manifest']);verify_bindings(manifest['bindings']);from src.corpus.supplied_reader_job import validate_job;validate_job(cfg,manifest,load(manifest['payload']))
elif stage=='source_output':
    verify_bindings(load('data/metadata/E683_source_code_freeze.json')['bindings']);check_guard('E683_CONDITIONAL_SOURCE_ONLY_JOB');paths=[p.as_posix() for p in Path('results/E683/v1/SOURCE').iterdir() if p.is_file()];assert load('results/E683/v1/SOURCE/summary.json')['status']=='COMPLETE'
elif stage=='evaluation_output':
    verify_bindings(load('data/metadata/E683_source_output_freeze.json')['bindings']);check_guard('E683_CONDITIONAL_FROZEN_TARGET_JOB');paths=[p.as_posix() for p in Path('results/E683/v1/EVALUATION').iterdir() if p.is_file()]
elif stage=='baseline_output':
    verify_bindings(load('data/metadata/E683_evaluation_output_freeze.json')['bindings']);check_guard('E683_CONDITIONAL_BASELINE_COMPARISON');paths=[p.as_posix() for p in Path('results/E683/v1/BASELINE').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E683_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},explicit_conditional_role=True,source_before_target_evaluation=True))
