"""Independent literal inputs, graph languages, keys and paired-status audit.

No graph/compiler/solver/custom-search/transport/packing imports.
"""
from pathlib import Path
import sys,gzip,json,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for p in ['data/metadata/E605_preregistration.json','data/metadata/E605_input_freeze.json','data/metadata/E605_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E605_ORIGINAL_ALPHABET_NATIVE_DECISIONS');out=Path('results/E605/v1')
def read(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
def qs(values):return tuple(sorted({(tuple(w),raw) for w,raw in values}))
source={};expected={};prior={}
for eid in ['E601','E602']:
    rows=read('results/'+eid+'/v1/cases.jsonl.gz')
    for c in rows:
        ref=(eid,c['target_id']);source[ref]=c;expected[ref]=(c['model_id'],qs(c['positive_queries']))
    for r in read('results/'+eid+'/v1/all_target_projections_AUDIT_DERIVED.jsonl.gz'):prior[eid,r['target_id']]=r['status'] if eid=='E601' else r['fresh_status']
assert len(source)==538 and set(prior)==set(source)
saved_prior={(r['experiment'],r['target_id']):r['status'] for r in load(out/'prior_answers_AUDIT_ONLY.json')};assert saved_prior==prior
models={m['model_id']:m['spec'] for m in load(out/'models.json')};questions=read(out/'questions.jsonl.gz');by_id={};actual={};question_predicates=set();first={}
for n,q in enumerate(questions):
    assert q['question_id']=='Q'+str(n).zfill(4);mid=q['model_id'];s=models[mid];predicate=(mid,qs(q['positive_queries']));assert predicate not in question_predicates;question_predicates.add(predicate);by_id[q['question_id']]=q
    if mid not in first:first[mid]=q['question_id'];assert not q['positive_queries']
    for ref in q['origin_refs']:
        key=(ref['experiment'],ref['target_id']);c=source[key];assert key not in actual;actual[key]=predicate;assert s==c['original_spec'] and ref['kind']==c['kind'] and ref['proposal_id']==c.get('proposal_id');assert c['source_routes_complete']
assert actual==expected and len(questions)==512 and len(models)==len(first)==272
lex=load('results/E590/v1/lexica.json');graphs=load(out/'dictionary_graphs.json');assert set(graphs)==set(lex);graph_counts={}
for view,graph in graphs.items():
    assert graph['status']=='COMPLETE';nodes=graph['nodes'];languages={};signatures=set()
    for sid,node in enumerate(nodes):
        assert node['state_id']==sid;edges=node['edges'];assert edges==sorted(edges) and len({u for u,c in edges})==len(edges);sig=(node['terminal'],tuple(map(tuple,edges)));assert sig not in signatures;signatures.add(sig);words={()} if node['terminal'] else set()
        for u,child in edges:assert 0<=child<sid;words.update((u,)+suffix for suffix in languages[child])
        lengths=[len(w) for w in words];assert node['min_remaining_units']==(min(lengths) if lengths else None) and node['max_remaining_units']==(max(lengths) if lengths else None);languages[sid]=words
    assert languages[graph['root']]==set(map(tuple,lex[view]['plaintext_words']));reachable=set();todo=[graph['root']]
    while todo:
        sid=todo.pop()
        if sid in reachable:continue
        reachable.add(sid);todo.extend(child for u,child in nodes[sid]['edges'])
    assert reachable==set(range(len(nodes)));graph_counts[view]=dict(words=len(languages[graph['root']]),states=len(nodes),trie_nodes=graph['trie_nodes'])
def domain(s):return sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
for row in load(out/'compilations.json'):
    s=models[row['model_id']];raws={raw for g in s['observed_option_groups'] for raw in g};pool=sorted({raw[i:i+n] for raw in raws for i in range(len(raw)) for n in range(1,min(s['max_codeword_length'],len(raw)-i)+1)},key=lambda v:(len(v),v));assert row['literal_pool']==pool and row['compilation']['true_domain_size']==domain(s)
def literal(w,s,queries):
    key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(s['unit_inventory']);assert all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items());words=sorted(set(map(tuple,s['plaintext_words'])));groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in s['observed_option_groups']];enc={}
    for i,word in enumerate(words):
        if set(word)<=set(key):enc.setdefault(''.join(key[u] for u in word),[]).append(i)
    certain=[[[j,i] for j,raw in enumerate(g) for i in enc.get(raw,[])] for g in groups];assert all(certain) and certain==w['certain_option_lexical_witness_indices'];assert w['unassigned_units']==[u for u in s['unit_inventory'] if u not in key] and w['full_completion_count']==math.perm(domain(s)-len(key),len(s['unit_inventory'])-len(key))>0;needed=set()
    for group in certain:
        for option,word_index in group:needed.update(words[word_index])
    for word,raw in queries:assert tuple(word) in words and set(word)<=set(key) and ''.join(key[u] for u in word)==raw;needed.update(word)
    assert set(key)==needed and w['incidental_model_bindings_removed'] and w['private_sentinels_are_not_literal_codewords']
summary=load(out/'summary.json');assert not summary['halt'];counts=collections.Counter();outcomes={};paired_negative=0;completed_comparisons=0;new_answers=collections.Counter();checks={};kind_counts={};projections=[]
for index,path in enumerate(summary['decision_paths']):
    row=load(path);q=questions[index];r=row['result'];status=r['status'];mid=q['model_id'];s=models[mid];assert row['question_id']==q['question_id'] and row['model_id']==mid and row['original_alphabet_direct_check'] and row['prior_answers_and_teacher_keys_not_parsed'];checks[mid]=checks.get(mid,0)+1;assert r['solver_check_index']==checks[mid] and r['timeout_ms']==2000 and r['resource_limit']==5000000 and r['compilation']['true_domain_size']==domain(s);counts[status]+=1;outcomes[q['question_id']]=status;old={prior[(ref['experiment'],ref['target_id'])] for ref in q['origin_refs']};completed=old&{'POSSIBLE','IMPOSSIBLE'};assert len(completed)<=1
    if status=='POSSIBLE':literal(r['witness'],s,q['positive_queries']);assert r['reason_unknown'] is None
    elif status=='IMPOSSIBLE':assert r['witness'] is None and r['reason_unknown'] is None and r['negative_certificate'];assert not any(ref['kind'] in ['KNOWN_SUPPLIED_WORDS','KNOWN_BLIND_BASE'] for ref in q['origin_refs'])
    else:assert status=='UNKNOWN_CENSORED' and r['witness'] is None and r['reason_unknown']
    if status in ['POSSIBLE','IMPOSSIBLE']:
        if completed:assert completed=={status};completed_comparisons+=1
        else:new_answers[status]+=1
        if status=='IMPOSSIBLE' and 'IMPOSSIBLE' in old:paired_negative+=1
    for ref in q['origin_refs']:
        oldstatus=prior[ref['experiment'],ref['target_id']];kind_counts.setdefault(ref['experiment']+':'+ref['kind'],collections.Counter())[status]+=1;projections.append(dict(**ref,question_id=q['question_id'],model_id=mid,fresh_status=status,prior_status=oldstatus,paired_negative_with_previous_custom=status==oldstatus=='IMPOSSIBLE',best_known_status=status if status in ['POSSIBLE','IMPOSSIBLE'] else oldstatus if oldstatus in ['POSSIBLE','IMPOSSIBLE'] else status))
assert len(outcomes)==summary['processed'] and dict(counts)==summary['counts'];notrun=[q for q in questions if q['question_id'] not in outcomes];assert notrun==questions[len(outcomes):]
for q in notrun:
    for ref in q['origin_refs']:projections.append(dict(**ref,question_id=q['question_id'],model_id=q['model_id'],fresh_status='NOT_RUN_E605',prior_status=prior[ref['experiment'],ref['target_id']],best_known_status=prior[ref['experiment'],ref['target_id']]))
assert len(projections)==538;profiles=[]
for proposal in load('results/E602/v1/proposals.json'):
    rows=[r for r in projections if r['experiment']=='E602' and r['proposal_id']==proposal['proposal_id']];assert len(rows)==32;fresh=collections.Counter(r['fresh_status'] for r in rows);best=collections.Counter(r['best_known_status'] for r in rows);profiles.append(dict(proposal_id=proposal['proposal_id'],view=proposal['identity']['view'],fresh_counts=dict(fresh),best_counts=dict(best),paired_negative_cases=sum(r.get('paired_negative_with_previous_custom',False) for r in rows),conclusion='POSSIBLE_SOMEWHERE' if best['POSSIBLE'] else 'EXCLUDED_ALL_SUPPLIED_CASES' if best['IMPOSSIBLE']==32 else 'UNRESOLVED',no_language_score=True))
savegz(out/'origin_projections_AUDIT_DERIVED.jsonl.gz',projections);dump(out/'proposal_profiles_AUDIT_DERIVED.json',profiles);runtime=load(out/'runtime_provenance.json');assert runtime['version']=='5.1.0' and runtime['function_pointer_OS_module_resolution'] and runtime['all_installed_files_freshly_verified'] and runtime['native_path'].startswith('environments/E582_z3_5_1_0/site-packages/') and sha(runtime['native_path'])==runtime['native_sha256'];assert 'Ran 19 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
dump(out/'independent_native_dictionary_audit.json',dict(status='pass_original_native_input_graph_literal_and_paired_audit',P1=True,P2=True,P3=True,P4=True,P5=True,questions=len(outcomes),registered=512,origin_refs=538,counts=dict(counts),not_run=len(notrun),completed_prior_question_comparisons=completed_comparisons,paired_native_negative_questions=paired_negative,new_answers_to_previously_unanswered_questions=dict(new_answers),origin_counts_by_kind={k:dict(v) for k,v in kind_counts.items()},dictionary_graph_counts=graph_counts,all_questions_processed=len(outcomes)==512,no_solver_compiler_search_transport_or_packing_import=True,independent_formulation_shared_Z3_core_and_positive_support_theory=True,no_language_or_translation_claim=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',questions=len(outcomes),counts=dict(counts),paired_negative=paired_negative,new_answers=dict(new_answers),profiles=profiles))
