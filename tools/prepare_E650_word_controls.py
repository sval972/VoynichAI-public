from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code','qualification_output','preparation_code']:verify_bindings(load('data/metadata/E650_'+n+('_freeze' if n!='preregistration' else '')+'.json')['bindings'])
check_guard('E650_INDEPENDENT_FILTER_QUALIFICATION_AUDIT')
models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')}
out=Path('results/E650/v1/INPUT');out.mkdir(exist_ok=False);(out/'cases').mkdir();truthout=Path('results/E650/v1/TRUTH_ONLY');truthout.mkdir(exist_ok=False)
def shape(w):
    seen={};return tuple(seen.setdefault(u,len(seen)) for u in w)
paths=[];allarms=[];roles=[];start=time.monotonic()
for source in load('results/E644/v1/BLIND/summary.json')['case_paths']:
    if time.monotonic()-start>=1200:break
    c,=read(source);cid=c['case_id'];spec=models[cid];t=truth[cid];comp=c['compilation'];assert comp['status']=='COMPLETE' and all(g['status']=='COMPLETE' for g in comp['tables'])
    words=spec['plaintext_words'];index={tuple(w):i for i,w in enumerate(words)};assert len(index)==len(words)
    wanted=[index[tuple(w)] for w in t['intended_words'][:4]]
    arms=[dict(arm_id='A0',anchors=[]),dict(arm_id='A1',anchors=[[0,wanted[0]]]),dict(arm_id='A2',anchors=[[i,wanted[i]] for i in range(2)]),dict(arm_id='A3',anchors=[[i,wanted[i]] for i in range(4)])]
    incorrect=next((i for i,w in enumerate(words) if i!=wanted[0] and shape(w)==shape(words[wanted[0]])),None);selection='SAME_REPETITION_PATTERN'
    if incorrect is None:incorrect=next((i for i,w in enumerate(words) if i!=wanted[0] and len(w)==len(words[wanted[0]])),None);selection='SAME_UNIT_LENGTH_FALLBACK'
    if incorrect is None:selection='NOT_READY_NO_MATCHED_DISTINCT_WORD'
    else:arms.append(dict(arm_id='A4',anchors=[[0,incorrect]]))
    tables=[dict(status='COMPLETE',rows=[dict(bindings=r['bindings'],supports=r['supports']) for r in g['rows']]) for g in comp['tables']]
    path=out/'cases'/(cid+'.jsonl.gz');savegz(path,[dict(case_id=cid,spec=spec,tables=tables)]);paths.append(path.as_posix());allarms.append(dict(case_id=cid,arms=arms));roles.append(dict(case_id=cid,true_prefix_word_indices=wanted,incorrect_word_index=incorrect,incorrect_selection=selection))
    print(dict(case_id=cid,arms=len(arms),prepared=len(paths)),flush=True)
    assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<1073741824
savegz(out/'arms_without_answers.jsonl.gz',allarms);dump(truthout/'arm_construction.json',roles)
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==32 else 'CENSORED',cases=len(paths),queries=sum(len(a['arms']) for a in allarms),case_paths=paths,worker_schema=['case_id','spec','tables'],no_teacher_key_lengths_true_raws_or_previous_answers=True,seconds=time.monotonic()-start))
