from pathlib import Path
import sys,itertools,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E570_preregistration.json','data/metadata/E570_solver_input_freeze.json','data/metadata/E570_output_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E570_UNUSED_WORD_INVERSE_MATRIX');p=load('data/metadata/E570_preregistration.json');out=Path('results/E570/v1');summary=load(out/'summary.json');inputs=load(out/'matrix_inputs.json');assert len(inputs)==1536 and summary['status']=='COMPLETE';values=['0','1','00','01','10','11'];assignments=[dict(zip([0,1,2],v)) for v in itertools.permutations(values,3)];assert len(assignments)==120
def oracle(words,occurrences):
    vocabulary=sorted(set(map(tuple,words)));rawtypes=sorted(set(occurrences));result={}
    for key in assignments:
        images=[''.join(key[u] for u in word) for word in vocabulary];domains=[[i for i,value in enumerate(images) if value==raw] for raw in rawtypes]
        if not all(domains):continue
        sizes=[len(domains[rawtypes.index(raw)]) for raw in occurrences];result[tuple(sorted(key.items()))]=dict(domains=domains,sizes=sizes,count=math.prod(sizes))
    return vocabulary,rawtypes,result
def validate_result(spec,result):
    words,rawtypes,expected=oracle(spec['plaintext_words'],spec['observed_occurrences']);keys=[tuple(map(tuple,k)) for k in result['keys']];assert result['status']=='COMPLETE' and len(keys)==len(set(keys)) and set(keys)==set(expected);assert result['plaintext_wordtypes']==list(map(list,words)) and result['observed_wordtypes']==rawtypes and result['observed_occurrences']==spec['observed_occurrences'] and result['occurrence_to_wordtype']==[rawtypes.index(w) for w in spec['observed_occurrences']];assert result['model_unique_key']==(len(keys)==1)
    for key,profile in zip(keys,result['key_profiles']):
        oracle_profile=expected[key];assert profile['domain_plain_word_indices']==oracle_profile['domains'] and profile['occurrence_domain_sizes']==oracle_profile['sizes'] and profile['conditional_occurrence_reading_vectors']==oracle_profile['count']
    assert len(result['key_profiles'])==len(keys);return set(keys)
sets={};case_ids=[];profile_count=0;zero=unique=multiple=0
for path in summary['case_batches']:
    for row in load(path):
        spec=inputs[row['case_id']];assert spec['case_id']==row['case_id'] and spec['mask']==row['mask'] and spec['template']==row['template'];case_ids.append(row['case_id']);actual=validate_result(spec,row['result']);sets[(row['mask'],row['template'])]=actual;profile_count+=len(actual);zero+=int(len(actual)==0);unique+=int(len(actual)==1);multiple+=int(len(actual)>1);assert row['result']['nodes']<=157
assert case_ids==list(range(1536)) and [zero,unique,multiple]==[summary['complete_zero'],summary['complete_unique'],summary['complete_multiple']];edges=load(out/'dictionary_cover_edges.json');expected_edges=[(m,b,t) for m in range(256) for b in range(8) if not(m>>b&1) for t in range(6)];assert [(e['mask'],e['added_bit'],e['template']) for e in edges]==expected_edges and len(edges)==6144
for e in edges:
    a=sets[(e['mask'],e['template'])];b=sets[(e['mask']|(1<<e['added_bit']),e['template'])];assert a<=b and e['inclusion'] and [len(a),len(b)]==[e['old_count'],e['new_count']]
demo=load(out/'dictionary_growth_counterexample.json');base_spec=dict(plaintext_words=demo['base_dictionary'],observed_occurrences=demo['observed_occurrences']);expanded_spec=dict(plaintext_words=demo['expanded_dictionary'],observed_occurrences=demo['observed_occurrences']);a=validate_result(base_spec,demo['unused_model_base']);b=validate_result(expanded_spec,demo['unused_model_expanded']);actual=tuple(map(tuple,demo['actual_constructed_key']));assert a==b and actual in a;assert demo['closed_base']['status']=='COMPLETE' and demo['actual_constructed_key'] in demo['closed_base']['exact_wordtype_image_keys'];assert demo['closed_expanded']['status']=='COMPLETE' and demo['closed_expanded']['exact_wordtype_image_keys']==[];assert len(demo['expanded_dictionary'][-1])>max(map(len,demo['observed_occurrences']));profile=demo['actual_expanded_profile'];assert profile['occurrence_domain_sizes']==[1,2,1,2] and profile['conditional_occurrence_reading_vectors']==4;assert 'Ran 27 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
dump(out/'independent_unused_word_audit.json',dict(status='pass_complete_finite_unused_word_inverse_model',P1=True,P2=True,P3=True,P4=True,P5=True,cases=1536,key_profiles_checked=profile_count,dictionary_addition_edges=6144,complete_zero=zero,complete_unique=unique,complete_multiple=multiple,demo_old_closed_expansion_zero_new_keysets_unchanged=True,actual_ambiguous_occurrence_vectors=4,independent_full_permutation_key_and_literal_image_oracle=True,no_production_DFS_or_partial_predicate_import=True,source_free_only=True,no_native_inventory_language_or_semantic_claim=True));print(dict(status='pass',cases=1536,key_profiles=profile_count,edges=6144,demo_open_keys=len(a)))
