"""Fixed generic solver; teacher-free worker receives only deliberate word hints."""
from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.word_identity_filter import restrict_word_identities
from src.statistics.finite_support_table_refutation_decision import decide_tables
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','input_freeze','input_audit_freeze']:verify_bindings(load('data/metadata/E650_'+n+'.json')['bindings'])
check_guard('E650_INDEPENDENT_WORD_CONTROL_INPUT_AUDIT');p=load('data/metadata/E650_preregistration.json');assert load('results/E650/v1/INPUT_AUDIT/independent_input_audit.json')['all_complete']
base=Path('results/E650/v1');out=base/'CONTROLS';out.mkdir(exist_ok=False);(out/'queries').mkdir();arms={c['case_id']:c['arms'] for c in read(base/'INPUT/arms_without_answers.jsonl.gz')};paths=[];counts={};start=time.monotonic();halt=None;planned=[(c['case_id'],a['arm_id']) for c in read(base/'INPUT/arms_without_answers.jsonl.gz') for a in c['arms']];seen=[]
for path in load(base/'INPUT/summary.json')['case_paths']:
    if halt or time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
    c,=read(path);cid=c['case_id'];spec=c['spec'];assert set(c)=={'case_id','spec','tables'}
    for arm in arms[cid]:
        if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
        query_start=time.monotonic();restricted=restrict_word_identities(c['tables'],arm['anchors'],len(spec['plaintext_words']))
        filter_seconds=time.monotonic()-query_start
        r=decide_tables(spec['unit_inventory'],spec['atom_alphabet'],restricted['groups'],max_codeword_length=spec['max_codeword_length'],max_seconds=p['search_seconds'],max_nodes=p['max_nodes'],max_states=p['max_states'])
        aid=arm['arm_id'];target=out/'queries'/(cid+'_'+aid+'.jsonl.gz');savegz(target,[dict(case_id=cid,arm_id=aid,anchors=arm['anchors'],result=r,retained_row_counts=list(map(len,restricted['groups'])),filter_seconds=filter_seconds,seconds=time.monotonic()-query_start,no_teacher_key_lengths_or_raw_choice=True)]);paths.append(target.as_posix());seen.append((cid,aid));counts.setdefault(aid,collections.Counter())[r['status']]+=1
        if aid!='A4' and r['status']=='IMPOSSIBLE':halt='FALSE_KNOWN_TRUE_ARM_NEGATIVE'
        if sum(q.stat().st_size for q in out.rglob('*') if q.is_file())>p['max_artifact_bytes']:halt=halt or 'ARTIFACT_CAP'
        dump(out/'progress.json',dict(queries=len(paths),planned=len(planned),counts=counts,halt=halt,seconds=time.monotonic()-start));print(dict(case_id=cid,arm_id=aid,status=r['status'],nodes=r['nodes'],seconds=r['seconds']),flush=True)
        if halt:break
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(seen)==len(planned) and not halt else 'CENSORED',processed=len(seen),planned=len(planned),query_paths=paths,counts=counts,not_run=[list(q) for q in planned if q not in seen],halt=halt,seconds=time.monotonic()-start));assert halt!='FALSE_KNOWN_TRUE_ARM_NEGATIVE'
