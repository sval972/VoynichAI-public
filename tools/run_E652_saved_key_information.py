from pathlib import Path
import sys,time,collections,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.fixed_key_word_readings import fixed_key_readings
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','trace_code_freeze']:verify_bindings(load('data/metadata/E652_'+n+'.json')['bindings'])
check_guard('E652_INDEPENDENT_READER_QUALIFICATION_AUDIT');p=load('data/metadata/E652_preregistration.json');out=Path('results/E652/v1/TRACES');out.mkdir(exist_ok=False);(out/'queries').mkdir()
models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={c['case_id']:c for c in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};arms={c['case_id']:{a['arm_id']:a['anchors'] for a in c['arms']} for c in read('results/E650/v1/INPUT/arms_without_answers.jsonl.gz')};old=load('results/E650/v1/CONTROLS/audited_answers.json');paths=[];counts=collections.Counter();dual_counts=collections.Counter();duals={};ambiguity_counts=collections.Counter();start=time.monotonic();N=0
for path in load('results/E650/v1/CONTROLS/summary.json')['query_paths']:
    qid=Path(path).name.split('.')[0]
    if old[qid]['status']!='POSSIBLE':continue
    if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
    c,=read(path);cid=c['case_id'];aid=c['arm_id'];assert aid!='A4';spec=models[cid];t=truth[cid];units=spec['unit_inventory'];partial=dict(c['result']['witness']['bindings']);first=dict(partial);free=[a for a in spec['atom_alphabet'] if a not in set(first.values())];missing=[u for u in units if u not in first];assert len(free)>=len(missing);first.update(zip(missing,free));teacher=dict(t['actual_key']);observed=sorted({u for w in t['intended_words'] for u in w});different=[u for u in observed if first[u]!=teacher[u]]
    lookup={tuple(w):i for i,w in enumerate(spec['plaintext_words'])};assert len(lookup)==len(spec['plaintext_words']);allids=[[gi,lookup[tuple(w)]] for gi,w in enumerate(t['intended_words'])];onlytrue=dict(spec,observed_option_groups=[[raw] for raw in t['true_raws']]);firstrows=[[u,first[u]] for u in units];teacherrows=[[u,teacher[u]] for u in units];conditions=[]
    pair_id=hashlib.sha256(json.dumps(dict(case_id=cid,teacher=[[u,teacher[u]] for u in observed],first=[[u,first[u]] for u in observed]),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()
    for name,spec0,hints in [('EXISTING',spec,arms[cid][aid]),('ALL_WORD_IDENTITIES',spec,allids),('TRUE_RAWS_ONLY',onlytrue,arms[cid][aid]),('BOTH',onlytrue,allids)]:
        tr=fixed_key_readings(spec0,teacherrows,hints);fr=fixed_key_readings(spec0,firstrows,hints);assert tr['status']=='FIXED_KEY_COMPATIBLE'
        if name=='EXISTING':assert fr['status']=='FIXED_KEY_COMPATIBLE'
        two=bool(different) and fr['status']=='FIXED_KEY_COMPATIBLE';conditions.append(dict(condition=name,teacher=tr,first=fr,two_observed_keys_certified=two));counts[name+'|'+fr['status']]+=1
        if two:dual_counts[name]+=1;duals.setdefault(name,{})[pair_id]=cid
        if name=='EXISTING':
            for role,r in [('TEACHER',tr),('FIRST',fr)]:ambiguity_counts[role+'_queries_with_multiple_word_ids']+=any(n>1 for n in r['candidate_word_ids_by_group'])
    record=dict(query_id=qid,case_id=cid,arm_id=aid,view=t['view'],style=t['style'],k=t['k'],original_partial_first_key=c['result']['witness']['bindings'],full_first_key=firstrows,full_teacher_key=teacherrows,observed_units=observed,observed_different_units=different,already_assigned_different_units=[u for u in different if u in partial],padded_different_observed_units=[u for u in different if u not in partial],original_partial_teacher_equations=old[qid]['teacher_equations_reproduced'],extended_key_teacher_equations=sum(''.join(first[u] for u in w)==raw for w,raw in zip(t['intended_words'],t['true_raws'])),observed_pair_digest=pair_id,conditions=conditions,no_new_key_search=True,padding_not_recovered_letters=True)
    target=out/'queries'/(qid+'.jsonl.gz');savegz(target,[record]);paths.append(target.as_posix());N+=1;dump(out/'progress.json',dict(queries=N,counts=dict(counts),seconds=time.monotonic()-start));assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes']
summary=dict(status='COMPLETE_EXECUTION' if N==67 else 'CENSORED',queries=N,planned=67,query_paths=paths,first_key_condition_counts=dict(counts),two_observed_key_query_counts=dict(dual_counts),distinct_observed_pairs_by_condition={k:len(v) for k,v in duals.items()},distinct_control_ids_by_condition={k:sorted(set(v.values())) for k,v in duals.items()},existing_word_ambiguity_query_counts=dict(ambiguity_counts),seconds=time.monotonic()-start,no_new_search=True)
dump(out/'summary.json',summary);print({k:v for k,v in summary.items() if k!='query_paths'})
