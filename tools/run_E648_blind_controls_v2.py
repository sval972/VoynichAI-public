from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.proof_guided_length_search_v2 import search_length_profiles
for n in ['preregistration','code_freeze','input_freeze','control_method_v2_freeze','budget_v2_freeze']:verify_bindings(load('data/metadata/E648_'+n+'.json')['bindings'])
check_guard('E648_INDEPENDENT_CONTROL_INPUT_AUDIT');p=load('data/metadata/E648_preregistration.json');assert load('results/E648/v1/INPUT/independent_input_audit.json')['all_complete'];out=Path('results/E648/v1/CONTROLS_V2');out.mkdir(exist_ok=False);(out/'cases').mkdir();start=time.monotonic();paths=[];counts=collections.Counter();halt=None
pack=read('results/E648/v1/INPUT/models_and_complete_factors_without_answers.jsonl.gz')
for c in pack:
    if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
    s=c['spec'];r=search_length_profiles(s['unit_inventory'],s['atom_alphabet'],c['groups'],max_codeword_length=s['max_codeword_length'],max_profiles=p['max_profiles'],max_seconds=min(p['case_seconds'],p['phase_seconds']-(time.monotonic()-start)));path=out/'cases'/(c['case_id']+'.jsonl.gz');savegz(path,[dict(case_id=c['case_id'],result=r,no_teacher_key_lengths_or_word_seed=True)]);paths.append(path.as_posix());counts[r['status']]+=1;dump(out/'progress.json',dict(processed=len(paths),counts=dict(counts),seconds=time.monotonic()-start));print(dict(case_id=c['case_id'],status=r['status'],attempts=len(r['attempts']),cubes=len(r['verified_cubes']),unknown_profiles=len(r['unknown_profiles']),seconds=r['seconds']),flush=True)
    if r['status']=='IMPOSSIBLE':halt='FALSE_KNOWN_POSITIVE_NEGATIVE';break
    if sum(q.stat().st_size for q in out.rglob('*') if q.is_file())>p['max_artifact_bytes']:halt='ARTIFACT_SIZE_CAP';break
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==32 and not halt else 'CENSORED',processed=len(paths),counts=dict(counts),case_paths=paths,not_run=[c['case_id'] for c in pack[len(paths):]],halt=halt,seconds=time.monotonic()-start))
