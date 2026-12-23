from pathlib import Path
import sys,time,collections,hashlib,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read,certificate
from tools.E658_independent_word_reading import independent_candidate,verify_witness
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','output_freeze']:verify_bindings(load('data/metadata/E658_'+n+'.json')['bindings'])
check_guard('E658_SAVED_PARTIAL_INVERSE_PREDICTIONS')
p=load('data/metadata/E658_preregistration.json');out=Path('results/E658/v1/READINGS');summary=load(out/'summary.json');assert summary['status']=='COMPLETE' and summary['queries']==67
lex=load('results/E590/v1/lexica.json');truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')}
old={read(x)[0]['query_id']:read(x)[0] for x in load('results/E652/v1/TRACES/summary.json')['query_paths']};classes={read(x)[0]['query_id']:read(x)[0]['classification'] for x in load('results/E654/v1/TRACES/summary.json')['query_paths']}
seen=set();allcounts=collections.Counter();oraclecounts=collections.Counter();words=0;checks=0;witnesses=0;p3cases=[];start=time.monotonic()
for path,qs in zip(summary['query_paths'],summary['query_summaries'],strict=True):
    c,=read(path);qid=c['query_id'];assert qid not in seen;seen.add(qid);prior=old[qid];cid=prior['case_id'];t=truth[cid];s=models[cid];l=lex[t['view']];partial=prior['original_partial_first_key'];key=dict(partial);theta=dict(t['actual_key']);vocab=s['plaintext_words']
    assert c['original_partial_key']==partial and c['original_partial_certificate']==certificate(key,s) and c['entire_candidate_dictionary_types']==len(vocab) and c['each_candidate_has_own_extension'] and c['no_claim_all_fitted_keys_exhausted']
    assert c['case_id']==cid and c['arm_id']==prior['arm_id'] and c['view']==t['view'] and c['style']==t['style'] and c['k']==t['k'] and c['original_classification']==classes[qid]
    fit=set(t['original_word_strings']);indices=[i for i,w in enumerate(l['words']) if w not in fit]
    selected=sorted(indices,key=lambda i:(hashlib.sha256(p['selection_prefix'].encode()+l['words'][i].encode()).digest(),l['words'][i]))[:32]
    assert c['selected_word_ids']==selected and [d['target_word_id'] for d in c['readings']]==selected
    knownindex=collections.defaultdict(list);thetaindex=collections.defaultdict(list);unknown=[]
    for i,w in enumerate(vocab):
        thetaindex[''.join(theta[u] for u in w)].append(i)
        if all(u in key for u in w):knownindex[''.join(key[u] for u in w)].append(i)
        else:unknown.append((i,w))
    cached={};counts=collections.Counter();visiblechanges=0
    for r in c['readings']:
        wi=r['target_word_id'];raw=''.join(theta[u] for u in vocab[wi]);assert r['target_word']==l['words'][wi] and r['target_word'] not in fit and r['raw']==raw and r['status']=='COMPLETE' and r['censored_candidates']==[]
        if raw not in cached:
            ids=list(knownindex.get(raw,[]))
            for i,w in unknown:
                if independent_candidate(w,raw,s['unit_inventory'],s['atom_alphabet'],partial):ids.append(i)
                checks+=1
            cached[raw]=sorted(ids)
        ids=cached[raw];assert r['complete_candidate_ids']==r['positive_candidate_ids']==ids
        assert [x['word_id'] for x in r['candidates']]==ids
        for x in r['candidates']:
            verify_witness(vocab[x['word_id']],raw,s['unit_inventory'],s['atom_alphabet'],partial,x['result']);witnesses+=1
        vis=knownindex.get(raw,[]);oracle=thetaindex[raw]
        assert r['visible_only_ids']==vis and r['teacher_full_ids']==oracle and set(vis)<=set(ids) and wi in oracle and r['truth_in_complete_candidates']==(wi in ids)
        if t['style']=='PREFIX_MARKER_UD':assert oracle==[wi]
        expected='NO_CANDIDATE' if not ids else ('UNIQUE_CORRECT' if wi in ids else 'UNIQUE_WRONG') if len(ids)==1 else 'AMBIGUOUS_INCLUDES_TRUTH' if wi in ids else 'AMBIGUOUS_EXCLUDES_TRUTH'
        assert r['classification']==expected;counts[expected]+=1;allcounts[expected]+=1;oraclecounts[len(oracle)]+=1;words+=1
        if len(vis)==1 and set(vis)!=set(ids):visiblechanges+=1;p3cases.append(dict(query_id=qid,target_word_id=wi,visible_only_ids=vis,complete_candidate_ids=ids))
    assert qs['query_id']==qid and qs['classification_counts']==dict(counts) and qs['words']==len(c['readings']) and qs['visible_unique_changes']==visiblechanges and qs['path']==path
    if time.monotonic()-start>p['phase_seconds']:raise TimeoutError('Independent audit phase cap; no completion claim')
assert seen==set(old) and words==2144==summary['word_questions']
dump(out/'independent_reading_audit.json',dict(status='pass_all_new_word_readings_complete_in_saved_cylinders',all_complete=True,queries=67,word_questions=words,classification_counts=dict(allcounts),teacher_full_candidate_count_histogram=dict(oraclecounts),independent_unbound_candidate_checks=checks,positive_extension_witnesses_verified=witnesses,P1='PASS',P2='PASS',P3_visible_unique_changes='PASS' if p3cases else 'FAIL',P3_cases=p3cases,no_producer_import=True,seconds=time.monotonic()-start,not_joint_readings_or_all_fitted_keys=True))
print(dict(queries=67,words=words,counts=dict(allcounts),visible_unique_changes=len(p3cases),seconds=time.monotonic()-start))

