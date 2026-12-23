"""Independent literal eighteen-group prefix/teacher/route/lineage audit."""
from pathlib import Path
import sys,gzip,json,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for p in ['data/metadata/E610_preregistration.json','data/metadata/E610_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E610_EIGHTEEN_GROUP_PACKAGING');out=Path('results/E610/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
def equations(qs):return {(tuple(word),raw) for word,raw in qs}
cases=read('results/E601/v1/cases.jsonl.gz');identity={c['model_id']:c for c in cases if c['kind'] in ['NATIVE_BASE','KNOWN_BLIND_BASE']};old={m['model_id']:m['spec'] for m in load('results/E605/v1/models.json')};new=load(out/'models.json');ledger=load(out/'model_augmentation_ledger.json');lex=load('results/E590/v1/lexica.json');alph=load('results/E590/v1/alphabets.json');selected=load('results/E609/v1/selection.json')['selected_words'];routes={(r['source'],r['word']):r for r in load('results/E609/v1/source_option_routes.json')};teachers={t['model_id']:t for t in load('results/E601/v1/control_truth_AUDIT_ONLY.json')};truth=[];expected_queries={};models={};native=0;known=0
for m,l in zip(new,ledger):
    mid=m['original_model_id'];c=identity[mid];i=c['identity'];s=m['spec'];prior=old[mid];assert m['model_id']==mid+'_18' and m['model_id']==l['model_id'] and l['original_model_id']==mid and m['model_id'] not in models;models[m['model_id']]=s
    for field in ['plaintext_words','unit_inventory','atom_alphabet','max_codeword_length']:assert s[field]==prior[field]
    assert len(s['observed_option_groups'])==18 and s['observed_option_groups'][:12]==prior['observed_option_groups'];groups=[]
    if mid not in teachers:
        native+=1;direction=c['source_cell']['source_cell']['direction'];groups=[[raw] for raw in i['observed_occurrences']]
        for word in selected:
            row=routes[i['source'],word];assert row['result']['paths_complete'] and row['result']['code_sequences'];options=[]
            for path in row['result']['code_sequences']:
                ordered=path if direction=='FORWARD' else list(reversed(path));assert direction in ['FORWARD','REVERSED_UNITS'];options.append(''.join(alph[i['source']]['label_to_atom'][unit] for unit in ordered))
            groups.append(options)
    else:
        known+=1;t=teachers[mid];key=dict(t['actual_key']);symbols=lex[i['view']]['unit_symbols'];indices={ch:u for u,ch in enumerate(symbols)};assert set(key)==set(s['unit_inventory']) and len(set(key.values()))==len(key) and all(1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for v in key.values());unused=[]
        for word in sorted(lex[i['view']]['words']):
            encoded=''.join(key[indices[ch]] for ch in word)
            if word not in t['words'] and len(encoded)<=128:unused.append(word)
        extras=unused[:6];words=t['words']+extras;raws=t['true_raws']+[''.join(key[indices[ch]] for ch in word) for word in extras];groups=list(prior['observed_option_groups'])
        for raw in raws[12:]:groups.append([raw,next(a for a in alph[i['source']]['atom_alphabet'] if a!=raw[0])+raw[1:]])
        qs=[[[indices[ch] for ch in word],raw] for word,raw in zip(words,raws)];expected_queries[mid]=qs;truth.append(dict(model_id=mid+'_18',original_model_id=mid,actual_key=t['actual_key'],words=words,true_raws=raws,groups=groups,queries=qs,source_teacher='E601'));assert len(words)==len(set(words))==18
        for word,raw in qs:assert ''.join(key[u] for u in word)==raw
        encoded_dictionary={''.join(key[u] for u in word) for word in s['plaintext_words']};assert all(set(g)&encoded_dictionary for g in groups)
    assert groups==s['observed_option_groups'];observed={ch for g in groups for raw in g for ch in raw};fresh=len(set(s['atom_alphabet'])-observed);assert l==dict(model_id=mid+'_18',original_model_id=mid,kind='KNOWN' if mid in teachers else 'NATIVE',identity=i,source_cell=c['source_cell'],old_group_count=12,new_group_count=18,first_twelve_groups_identical=True,all_source_option_routes_complete=True,original_domain=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1)),observed_atoms=len(observed),original_fresh_atoms=fresh,formal_UD_fresh_scope_supported=fresh>=len(s['unit_inventory']),unsupported_scope_is_not_negative=True)
assert len(new)==len(models)==len(ledger)==272 and native==256 and known==16 and truth==load(out/'control_truth_AUDIT_ONLY.json');oldqs=read('results/E605/v1/questions.jsonl.gz');newqs=read(out/'questions.jsonl.gz');refs=0
for index,(prior,q) in enumerate(zip(oldqs,newqs)):
    supplied=any(r['kind']=='KNOWN_SUPPLIED_WORDS' for r in prior['origin_refs']);expected=expected_queries[prior['model_id']] if supplied else prior['positive_queries'];assert q==dict(question_id='V'+str(index).zfill(4),model_id=prior['model_id']+'_18',original_model_id=prior['model_id'],origin_E605_question_id=prior['question_id'],positive_queries=expected,origin_refs=prior['origin_refs'],origin_refs_are_lineage_not_identical_predicate=True,known_supplied_equations_extended=supplied);assert equations(prior['positive_queries'])<=equations(q['positive_queries']);refs+=len(q['origin_refs']);s=models[q['model_id']]
    for word,raw in q['positive_queries']:assert list(word) in s['plaintext_words'] and raw in {r for g in s['observed_option_groups'] for r in g}
assert len(oldqs)==len(newqs)==512 and refs==538 and 'Ran 14 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert time.monotonic()-start<=300;dump(out/'independent_eighteen_group_casepack_audit.json',dict(status='pass_independent_eighteen_group_prefix_query_route_teacher_audit',P1=True,P2=True,P3=True,P4=True,P5=True,models=272,questions=512,origin_refs=538,native_models=256,known_models=16,groups_per_model=18,all_twelve_group_prefixes_unchanged=True,all_old_equations_retained=True,all_native_source_routes_complete=True,all_known_teacher_keys_valid=True,no_production_adapter_selection_or_solver_import=True,no_native_solver_outputs_read=True,no_cipher_search=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_EIGHTEEN_INPUTS',models=272,questions=512,known_teacher_keys=16))
