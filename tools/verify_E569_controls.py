from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E569_product_automaton_oracle import decide
for path in ['data/metadata/E569_preregistration.json','data/metadata/E569_solver_input_freeze.json','data/metadata/E569_output_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E569_SOURCE_FREE_INVERSE_CODEWORD_CONTROLS');p=load('data/metadata/E569_preregistration.json');out=Path('results/E569/v1');summary=load(out/'summary.json');criterion=load(out/'criterion_summary.json');assert criterion['status']=='COMPLETE' and criterion['P2'];masks=[];UD=0;nonUD=0;witnesses=0;closures=0;max_states=0;max_witness=0
for path in criterion['batches']:
    for row in load(path):
        mask=row['mask'];masks.append(mask);words=[w for i,w in enumerate(p['binary_codeword_universe']) if mask>>i&1];assert words==row['codewords'];oracle=decide(words,256);assert oracle==row['product_automaton'];a=row['remainder'];assert a['status']=='COMPLETE' and a['uniquely_decodable']==oracle['uniquely_decodable'] and row['complete_agreement'];max_states=max(max_states,oracle['states']);assert oracle['states']<=98
        if a['uniquely_decodable']:
            UD+=1;reach=set(a['reachable_remainders']);initial={b[len(a):] for a in words for b in words if a!=b and b.startswith(a)};assert initial<=reach and not(reach&set(words)) and '' not in reach
            for residual in reach:
                for code in words:
                    if residual.startswith(code):assert residual[len(code):] in reach
                    if code.startswith(residual):assert code[len(residual):] in reach
            closures+=1
        else:
            nonUD+=1;c=oracle['collision'];assert c['text'] and c['left_codewords']!=c['right_codewords'] and ''.join(c['left_codewords'])==''.join(c['right_codewords'])==c['text'] and all(v in words for path in [c['left_codewords'],c['right_codewords']] for v in path);witnesses+=1;max_witness=max(max_witness,len(c['text']))
assert masks==p['masks'] and len(masks)==16383 and [UD,nonUD,max_states,max_witness]==[criterion['uniquely_decodable'],criterion['nonuniquely_decodable'],criterion['max_product_states'],criterion['max_collision_witness_length']]
values=[''.join(v) for n in [1,2] for v in itertools.product('01',repeat=n)];logical_sets={};key_checks=0;parse_checks=0;observations=[];P5=True
for entry in load(out/'input_catalog.json'):
    inp=load(entry['solver_input']);truth=load(entry['generator_truth']);result=load(out/'inverse_controls'/(inp['identity']+'.json'));assert inp['closed_plain_wordtypes'] and inp['no_actual_key_or_aligned_source_in_solver'];queries=inp['plain_queries'];target=set(inp['observed_raw_wordtypes']);units=sorted({u for row in queries for u in row});assert len(units)==3 and set(''.join(target))=={'0','1'};expected=set()
    for assigned in itertools.permutations(values,3):
        key=dict(zip(units,assigned));image={''.join(key[u] for u in row) for row in queries}
        if image==target:expected.add(tuple(sorted(key.items())))
    inference=result['inference'];actual={tuple(map(tuple,k)) for k in inference['exact_wordtype_image_keys']};assert inference['status']=='COMPLETE' and actual==expected and tuple(map(tuple,truth['actual_key'])) in actual;key_checks+=len(actual);unit_names={v:k for k,v in truth['unit_ids'].items()};logical={tuple(sorted((unit_names[u],value) for u,value in key)) for key in actual};logical_sets.setdefault(truth['case'],[]).append(logical);assert [''.join(truth['actual_codebook'][c] for c in word) for word in truth['plain_words']]==truth['raw_occurrences'];assert sorted(set(truth['raw_occurrences']))==inp['observed_raw_wordtypes'];actual_profile=None
    for profile in result['key_profiles']:
        key=dict(profile['key']);assert tuple(sorted(key.items())) in expected;decision=decide(list(key.values()),256);assert profile['global_decodability']['status']=='COMPLETE' and profile['global_decodability']['uniquely_decodable']==decision['uniquely_decodable']
        for row in profile['readings']:
            raw=row['raw_word'];oracle=set()
            for n in range(1,len(raw)+1):
                for seq in itertools.product(units,repeat=n):
                    if ''.join(key[u] for u in seq)==raw:oracle.add(seq)
            assert row['all_codeword_parses']['status']=='COMPLETE' and set(map(tuple,row['all_codeword_parses']['parses']))==oracle;allowed={seq for seq in oracle if seq in set(map(tuple,queries))};assert set(map(tuple,row['parses_in_closed_plain_wordtypes']))==allowed;parse_checks+=1
        if profile['key']==truth['actual_key']:actual_profile=profile
    assert actual_profile is not None
    old=result['old_nonempty_decoder_true_crib_result'];certificate=[i for i,(raw,plain) in enumerate(zip(truth['raw_occurrences'],truth['plain_words'])) if len(raw)>len(plain)];assert certificate==result['old_model_minimum_length_contradiction_positions'] and certificate and old['status']=='COMPLETE' and old['solutions']==[]
    if truth['case']=='AMBIGUOUS':
        reading=[r for r in actual_profile['readings'] if r['raw_word']=='01'];assert len(reading)==1;paths=set(map(tuple,reading[0]['parses_in_closed_plain_wordtypes']));assert (truth['unit_ids']['b'],) in paths and (truth['unit_ids']['a'],truth['unit_ids']['c']) in paths and not actual_profile['global_decodability']['uniquely_decodable']
    else:assert actual_profile['global_decodability']['uniquely_decodable'] and all(r['all_codeword_parses']['unique_parse'] for r in actual_profile['readings'])
    observations.append(dict(identity=inp['identity'],complete_keys=len(actual),actual_key_included=True,actual_codebook_uniquely_decodable=actual_profile['global_decodability']['uniquely_decodable'],old_true_crib_complete_zero=True))
assert all(len(sets)==2 and sets[0]==sets[1] for sets in logical_sets.values()) and summary['P3_pending_independent_oracle'] and summary['P4'];assert 'Ran 37 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_codeword_and_inverse_audit.json',dict(status='pass_complete_sourcefree_codeword_qualification',codebooks=16383,UD=UD,nonUD=nonUD,nonunique_concatenation_witnesses=witnesses,unique_remainder_closure_certificates=closures,max_product_states=max_states,max_collision_witness_length=max_witness,inverse_presentations=observations,complete_key_set_checks=key_checks,word_parse_set_checks=parse_checks,independent_bruteforce_code_keys_and_source_unit_sequences=True,shared_independent_product_oracle_replay_disclosed=True,no_production_remainder_forward_adapter_or_parse_import=True,P5=True,no_native_or_natural_corpus_values=True));print(dict(status='pass',codebooks=16383,UD=UD,nonUD=nonUD,key_sets=key_checks,word_parse_sets=parse_checks))
