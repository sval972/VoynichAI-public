from pathlib import Path
from collections import Counter
import sys,unittest,random,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from src.statistics.joint_stream_key import infer_stream_keys
from tools.E692_exhaustive_stream_oracle import check_result
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E692_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_joint_stream_key.py');assert suite.countTestCases()>=32 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();cfg=load('data/metadata/E692_preregistration.json');out=Path('results/E692/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);rng=random.Random(692);actions=[dict(kind='LITERAL',text=s) for s in ['A','B','AB','BA']]+[dict(kind='NULL'),dict(kind='COPY')];lexicons=[[],['A'],['AB'],['AB','ABB'],['AB','BA'],['A','AA'],['AB','B','BA'],['ABA','BAB']];counts=Counter();full=decoded=completed=0;start=time.monotonic();stop=None
with gzip.GzipFile(filename=str(out/'all_questions.jsonl.gz'),mode='xb',mtime=0) as handle:
    for case in range(1024):
        if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
        if time.monotonic()-start>=cfg['phase_seconds']:stop='TIME_LIMIT';break
        alphabet=list('uvw'[:rng.randrange(1,4)]);units=alphabet+[rng.choice(alphabet) for _ in range(rng.randrange(7-len(alphabet)))];rng.shuffle(units);domains={u:[dict(actions[i]) for i in sorted(rng.sample(range(6),rng.randrange(1,7)))] for u in alphabet};words=list(rng.choice(lexicons));eligible=[c for c in 'AB' if rng.randrange(2)];gaps=[i for i in range(1,len(units)) if rng.randrange(2)];distinct=bool(rng.randrange(2));q=dict(case=case,units=units,domains=domains,words=words,eligible=eligible,gap_positions=gaps,literal_values_distinct=distinct)
        result=infer_stream_keys(units,domains,words,eligible,distinct,cfg['max_nodes_per_question'],gaps);assert result['status']=='COMPLETE';oracle=check_result(q,result);full+=oracle['full_assignments'];decoded+=oracle['distinct_decoded_strings_evaluated'];counts[result['key_status']]+=1
        alternative=list(range(1,len(units)));other=infer_stream_keys(units,domains,words,eligible,distinct,cfg['max_nodes_per_question'],alternative);altq=dict(q,gap_positions=alternative);check_result(altq,other);assert [(r['assignment_indices'],r['projected_text']) for r in result['compatible_keys']]==[(r['assignment_indices'],r['projected_text']) for r in other['compatible_keys']];record=dict(question=q,result=result,alternate_gap_positions=alternative,alternate_result=other,full_assignments=oracle['full_assignments'],distinct_decoded_strings_evaluated=oracle['distinct_decoded_strings_evaluated']);handle.write((json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n').encode());handle.flush();completed+=1
        if handle.tell()>cfg['max_artifact_bytes']:stop='ARTIFACT_LIMIT';break
        if completed%256==0:print(dict(completed=completed,full_assignments=full),flush=True)
dump(out/'summary.json',dict(status='COMPLETE' if not stop else 'CENSORED',stop_reason=stop,fixtures=suite.countTestCases(),base_questions=completed,alternate_gap_questions=completed,full_assignments=full,distinct_decoded_strings_evaluated=decoded,key_status_counts=dict(counts),seconds=time.monotonic()-start,no_native_or_historical_data=True));print(load(out/'summary.json'))
