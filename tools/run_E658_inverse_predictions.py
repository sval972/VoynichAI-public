from pathlib import Path
import sys,time,collections,hashlib,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read,certificate
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.fixed_partial_word_reading import candidate_reading
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E658_'+n+'.json')['bindings'])
check_guard('E658_INDEPENDENT_INVERSE_READING_QUALIFICATION_AUDIT');assert load('results/E658/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
p=load('data/metadata/E658_preregistration.json');out=Path('results/E658/v1/READINGS');out.mkdir(exist_ok=False);(out/'queries').mkdir()
lex=load('results/E590/v1/lexica.json');truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')}
classes={read(x)[0]['query_id']:read(x)[0]['classification'] for x in load('results/E654/v1/TRACES/summary.json')['query_paths']}
paths=[];qs=[];start=time.monotonic()
for source in load('results/E652/v1/TRACES/summary.json')['query_paths']:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    old,=read(source);cid=old['case_id'];qid=old['query_id'];t=truth[cid];s=models[cid];l=lex[t['view']];partial=old['original_partial_first_key'];key=dict(partial);teacher=dict(t['actual_key'])
    cert=certificate(key,s);D=len(s['atom_alphabet'])+len(s['atom_alphabet'])**2;assert D>=len(s['unit_inventory']) and s['max_codeword_length']==2 and l['plaintext_words']==s['plaintext_words']
    assert all(len(w)<=128 for w in s['plaintext_words'])
    fitting=set(t['original_word_strings']);available=[i for i,w in enumerate(l['words']) if w not in fitting]
    selected=sorted(available,key=lambda i:(hashlib.sha256(p['selection_prefix'].encode('utf8')+l['words'][i].encode('utf8')).digest(),l['words'][i]))[:p['words_per_query']]
    visiblemap=collections.defaultdict(list);teacherindex=collections.defaultdict(list);unknown=[]
    for wi,w in enumerate(s['plaintext_words']):
        teacherindex[''.join(teacher[u] for u in w)].append(wi)
        if set(w)<=set(key):visiblemap[''.join(key[u] for u in w)].append(wi)
        else:unknown.append((wi,w))
    rows=[];cache={};counts=collections.Counter();p3=0;candidatechecks=0
    for wi in selected:
        word=s['plaintext_words'][wi];raw=''.join(teacher[u] for u in word)
        if raw not in cache:
            candidates=[dict(word_id=i,result=dict(status='COMPLETE_POSSIBLE',bindings=partial,nodes=0,full_completion_count=cert['full_completion_count'],reason='ALREADY_ASSIGNED_DIRECT')) for i in visiblemap.get(raw,[])]
            censored=[]
            for i,w in unknown:
                lo=sum(len(key[u]) if u in key else 1 for u in w);hi=sum(len(key[u]) if u in key else 2 for u in w)
                if not lo<=len(raw)<=hi:continue
                r=candidate_reading(w,raw,s['unit_inventory'],s['atom_alphabet'],partial,max_nodes=p['max_nodes_per_candidate']);candidatechecks+=1
                if r['status']=='COMPLETE_POSSIBLE':candidates.append(dict(word_id=i,result=r))
                elif r['status']=='CENSORED':censored.append(dict(word_id=i,result=r))
            candidates.sort(key=lambda r:r['word_id']);cache[raw]=(candidates,censored)
        candidates,censored=cache[raw];ids=[c['word_id'] for c in candidates];vis=visiblemap.get(raw,[]);oracle=teacherindex[raw]
        assert set(vis)<=set(ids) and wi in oracle
        classification='UNFINISHED' if censored else 'NO_CANDIDATE' if not ids else ('UNIQUE_CORRECT' if wi in ids else 'UNIQUE_WRONG') if len(ids)==1 else 'AMBIGUOUS_INCLUDES_TRUTH' if wi in ids else 'AMBIGUOUS_EXCLUDES_TRUTH'
        if t['style']=='PREFIX_MARKER_UD':assert oracle==[wi]
        counts[classification]+=1;p3+=len(vis)==1 and set(vis)!=set(ids)
        rows.append(dict(target_word_id=wi,target_word=l['words'][wi],raw=raw,status='CENSORED' if censored else 'COMPLETE',classification=classification,candidates=candidates,censored_candidates=censored,complete_candidate_ids=ids if not censored else None,positive_candidate_ids=ids,visible_only_ids=vis,teacher_full_ids=oracle,truth_in_complete_candidates=wi in ids if not censored else None))
    target=out/'queries'/(qid+'.jsonl.gz');savegz(target,[dict(query_id=qid,case_id=cid,arm_id=old['arm_id'],view=t['view'],style=t['style'],k=t['k'],original_classification=classes[qid],original_partial_key=partial,original_partial_certificate=cert,selected_word_ids=selected,readings=rows,entire_candidate_dictionary_types=len(s['plaintext_words']),each_candidate_has_own_extension=True,no_claim_all_fitted_keys_exhausted=True)])
    paths.append(target.as_posix());qs.append(dict(query_id=qid,case_id=cid,arm_id=old['arm_id'],view=t['view'],style=t['style'],k=t['k'],original_classification=classes[qid],words=len(rows),classification_counts=dict(counts),visible_unique_changes=p3,recursive_candidate_checks=candidatechecks,path=target.as_posix()))
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE' if len(paths)==67 and not any(c['classification_counts'].get('UNFINISHED') for c in qs) else 'CENSORED',queries=len(paths),planned_queries=67,word_questions=sum(c['words'] for c in qs),query_paths=paths,query_summaries=qs,seconds=time.monotonic()-start,no_native_or_key_repair=True))
print(dict(queries=len(paths),word_questions=sum(c['words'] for c in qs),seconds=time.monotonic()-start))

