from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from src.corpus.supplied_reader_job import validate_job,evaluate_source_job
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','source_code_freeze','source_output_freeze']:verify_bindings(load('data/metadata/E683_'+n+'.json')['bindings'])
assert load('results/E683/v1/SOURCE/summary.json')['status']=='COMPLETE';cfg=load('data/metadata/E683_preregistration.json');manifest=load(cfg['relation_manifest']);verify_bindings(manifest['bindings']);validate_job(cfg,manifest,load('results/E683/v1/SOURCE/supplied_code_relation.json'));sources=read('results/E683/v1/SOURCE/all_body_line_lattices.jsonl.gz');targets=read('results/E675/v1/INPUT/all_body_pair_count_ledger.jsonl.gz');start=time.monotonic();job=evaluate_source_job(cfg,sources,targets,lambda:Path(cfg['stop_marker']).exists() or time.monotonic()-start>cfg['phase_seconds']);out=Path('results/E683/v1/EVALUATION');out.mkdir(exist_ok=False);savegz(out/'all_target_comparisons.jsonl.gz',job['rows']);dump(out/'summary.json',dict(**job['summary'],seconds=time.monotonic()-start,conditional_relation_manifest_sha256=sha(cfg['relation_manifest']),no_blind_discovery_or_native_claim=True));print(job['summary'])
