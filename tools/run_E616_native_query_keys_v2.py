from pathlib import Path
import sys,gzip,json,time,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.query_key_enumeration import enumerate_query_keys
from src.statistics.codeword_decodability import remainder_decision
for name in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E616_'+name+'.json')['bindings'])
check_guard('E616_NATIVE_QUERY_PREPARATION_V2');p=load('data/metadata/E616_preregistration.json');out=Path('results/E616/v1');(out/'decisions').mkdir(exist_ok=False);renderers=load(out/'renderers.json');start=time.monotonic();paths=[];counts=collections.Counter();key_counts=collections.Counter();cache={}
def diagnose(k):
    values=list(k.values());aliases={v:[u for u in k if k[u]==v] for v in set(values) if values.count(v)>1}
    if aliases:return dict(status='COMPLETE',uniquely_decodable=False,reason='LITERAL_RENDERED_ALIASES',aliases=aliases)
    if not values:return dict(status='COMPLETE',uniquely_decodable=True,empty_partial_key=True)
    sig=tuple(sorted(values))
    if sig not in cache:cache[sig]=remainder_decision(values)
    return cache[sig]
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        remaining=p['max_seconds']-(time.monotonic()-start)
        if remaining<=0 or Path(p['stop_marker']).exists():break
        c=json.loads(line);s=c['spec'];r=enumerate_query_keys(**s,max_nodes=p['max_nodes'],max_keys=p['max_keys'],max_seconds=min(p['question_seconds'],remaining));records=[];fresh=sorted(set(s['atom_alphabet'])-{a for w,raw in s['queries'] for a in raw});unused=r['unassigned_units'];R=renderers[c['source']]
        for index,bindings in enumerate(r['bindings']):
            key=dict(bindings);formal=diagnose(key);rendered={u:''.join(R[a] for a in (v[::-1] if c['direction']=='REVERSED_UNITS' else v)) for u,v in key.items()};visible=diagnose(rendered);extension=None
            if formal['uniquely_decodable'] is True and len(fresh)>=len(unused):
                full=dict(key);full.update(zip(unused,fresh));assert diagnose(full)['uniquely_decodable'] is True;extension=dict(one_full_formal_UD_key=[[u,full[u]] for u in sorted(full)],fresh_singleton_UD_completion_lower_bound=math.perm(len(fresh),len(unused)),not_all_formal_UD_completions=True)
            records.append(dict(key_index=index,bindings=bindings,formal_decision=formal,rendered_bindings=[[u,rendered[u]] for u in sorted(rendered)],rendered_decision=visible,formal_full_extension=extension));key_counts['partial_keys']+=1;key_counts['formal_UD_partial_keys']+=formal['uniquely_decodable'] is True;key_counts['rendered_UD_partial_keys']+=visible['uniquely_decodable'] is True
        formal_answer='POSSIBLE' if any(k['formal_full_extension'] for k in records) else 'IMPOSSIBLE' if r['enumeration_complete'] and all(k['formal_decision']['uniquely_decodable'] is False for k in records) else 'UNKNOWN_CENSORED';rendered_state='SOME_RENDERED_UD_QUERY_KEYS' if any(k['rendered_decision']['uniquely_decodable'] is True for k in records) else 'ALL_QUERY_KEYS_RENDERED_NONUD' if r['enumeration_complete'] and records and all(k['rendered_decision']['uniquely_decodable'] is False for k in records) else 'NO_ORDINARY_KEY' if r['enumeration_complete'] and not records else 'INCOMPLETE_READABILITY_OR_ENUMERATION';path=out/'decisions'/(c['question_id']+'.json');dump(path,dict(question_id=c['question_id'],model_id=c['model_id'],query_result=r,keys=records,formal_UD_answer=formal_answer,rendered_necessary_condition=rendered_state,rendered_partial_UD_not_full_completion_proof=True,no_dictionary_or_OR_group_constraints=True));paths.append(path.as_posix());counts[r['status']]+=1;dump(out/'progress.json',dict(processed=len(paths),registered=240,enumeration_counts=dict(counts),key_counts=dict(key_counts),seconds=time.monotonic()-start));print(dict(index=len(paths),question=c['question_id'],kind=c['kind'],keys=r['partial_keys'],formal=formal_answer,rendered=rendered_state),flush=True)
assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==240 else 'TIME_CENSORED',processed=len(paths),registered=240,enumeration_counts=dict(counts),key_counts=dict(key_counts),decision_paths=paths,seconds=time.monotonic()-start,no_old_family_negatives_overwritten=True))
