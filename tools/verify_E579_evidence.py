from pathlib import Path
import sys,itertools,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E574_independent_word_relations import infer_relations,word_relation
from src.statistics.finite_cylinder_cover import compare_unions,cylinder_covered
for p in ['data/metadata/E579_preregistration.json','data/metadata/E579_input_freeze.json','data/metadata/E579_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E579_CONNECTED_EVIDENCE_LADDER');p=load('data/metadata/E579_preregistration.json');out=Path('results/E579/v1');inputs=load(out/'solver_inputs.json');truth=load(out/'audit_truth.json');original_words=load('results/E578/v1/selection.json')['unit_words'];values=[''.join(v) for n in range(1,8) for v in itertools.product('01',repeat=n)];summary=load(out/'summary.json');assert len(summary['rows'])==6;audits=[];query_count=0
def possible(cover,constraints):
    states={tuple(map(tuple,f)) for f in cover};attempts=0
    for word,raw in constraints:
        rows=word_relation(word,raw,7);new=set()
        for a in states:
            for b in rows:
                attempts+=1
                if attempts>1000000:return None
                k=dict(a)
                if any(u in k and k[u]!=v for u,v in b):continue
                k.update(b)
                if len(set(k.values()))==len(k):new.add(tuple(sorted(k.items())))
        states=new
        if not states:return False
    return bool(states)
for spec in inputs:
    i=spec['case_id'];f=load(out/('case_'+str(i)+'_families.json'));cover=[r['bindings'] for r in f['families']];actual=dict(truth[i]['actual_key']);old_id=1 if spec['encoder']=='UNIQUE_SUFFIX' else 3;assert actual==dict(load('results/E578/v1/audit_truth.json')[old_id]['actual_key']);generated=[''.join(actual[u] for u in w) for w in original_words];assert len(set(generated))==4 and generated==truth[i]['generated_images'];lexicon=original_words[1:] if spec['arm']=='REMOVE_FIRST_TRUE_WORD' else original_words;assert lexicon==spec['plaintext_words'];raws=sorted(set(generated+(['0'] if spec['arm']=='ADD_ONE_ATOM_WORD' else [])));assert spec['observed_occurrences']==raws+raws[:1]
    if spec['arm']=='REMOVE_FIRST_TRUE_WORD':assert len(raws)>len(set(map(tuple,lexicon)));certificate='DISTINCT_RAW_TYPES_EXCEED_LEXICAL_TYPES'
    elif spec['arm']=='ADD_ONE_ATOM_WORD':assert min(map(len,lexicon))>=2 and '0' in raws;certificate='ONE_ATOM_SHORTER_THAN_ALL_NONEMPTY_ENCODINGS'
    else:certificate=None
    oracle=infer_relations(lexicon,spec['observed_occurrences'],list(range(8)),['0','1'],7,**p['oracle_bounds']);dump(out/('case_'+str(i)+'_independent_relations.json'),oracle);assert oracle['status']=='COMPLETE';comparison=compare_unions(cover,oracle['families'],list(range(8)),values);dump(out/('case_'+str(i)+'_coverage.json'),comparison)
    if f['status']=='COMPLETE':assert comparison['status']=='EQUAL'
    for family in f['families']:
        key=dict(family['bindings']);assert cylinder_covered(family['bindings'],oracle['families'],list(range(8)),values)['status']=='COVERED';assert family['full_injective_completion_count']==math.perm(254-len(key),8-len(key))
    actual_in=any(all(actual[u]==v for u,v in family) for family in cover)
    if spec['arm']=='FOUR_OBSERVED' and f['status']=='COMPLETE':assert actual_in
    if certificate is not None:assert not oracle['families'] and f['status']=='COMPLETE' and not cover
    readings=load(out/('case_'+str(i)+'_readings.json'));words=f['plaintext_wordtypes'];types=f['observed_wordtypes'];requests=[(r['result'],[(words[r['word_index']],types[r['raw_type_index']])]) for r in readings['marginals']]+[(r['result'],[(words[wi],raw) for wi,raw in zip(r['word_indices'],spec['observed_occurrences'])]) for r in readings['joint_vectors']]
    assert [(r['raw_type_index'],r['word_index']) for r in readings['marginals']]==list(itertools.product(range(len(types)),range(len(words))));assert [tuple(r['word_indices']) for r in readings['joint_vectors']]==list(itertools.product(range(len(words)),repeat=len(spec['observed_occurrences'])))
    inclusion=[]
    if spec['arm']=='FOUR_OBSERVED':
        old_spec=load('results/E578/v1/solver_inputs.json')[old_id];old_cover=[r['bindings'] for r in load('results/E578/v1/case_'+str(old_id)+'_families.json')['families']];inclusion=[cylinder_covered(family,old_cover,list(range(8)),values) for family in oracle['families']];assert all(r['status']=='COVERED' for r in inclusion);old_reads=load('results/E578/v1/case_'+str(old_id)+'_readings.json');old_marg={(r['raw_type_index'],r['word_index']):r['result']['status'] for r in old_reads['marginals']};old_types=sorted(set(old_spec['observed_occurrences']))
        for r in readings['marginals']:
            raw=types[r['raw_type_index']]
            if raw in old_types and r['result']['status']=='POSSIBLE':assert old_marg[(old_types.index(raw),r['word_index'])]=='POSSIBLE'
        assert [r['word_indices'] for r in readings['old_sequence_rechecks']]==[r['word_indices'] for r in old_reads['joint_vectors']]
        for r,old in zip(readings['old_sequence_rechecks'],old_reads['joint_vectors']):
            assert r['old_status']==old['result']['status'];assert r['result']['status']!='POSSIBLE' or r['old_status']=='POSSIBLE';requests.append((r['result'],[(words[wi],raw) for wi,raw in zip(r['word_indices'],old_spec['observed_occurrences'])]))
    for result,constraints in requests:
        query_count+=1;expected=possible(oracle['families'],constraints)
        if f['status']=='COMPLETE':assert expected is not None and result['status']==('POSSIBLE' if expected else 'IMPOSSIBLE')
        if result['status']=='POSSIBLE':
            w=result['witness'];key=dict(w['bindings']);assert set(key)<=set(range(8)) and len(set(key.values()))==len(key) and all(v in values for v in key.values());assert all(key[u]==v for u,v in cover[w['family_index']]);assert all(''.join(key[u] for u in word)==raw for word,raw in constraints);assert w['full_completion_count']==math.perm(254-len(key),8-len(key));assert expected is True
    fully_bound=all(len(family)==8 for family in cover);audits.append(dict(case_id=i,status=f['status'],families=len(cover),oracle_families=len(oracle['families']),coverage=comparison['status'],actual_generator_retained=actual_in,negative_certificate=certificate,all_families_full_keys=fully_bound,exact_full_key_count=len(cover) if fully_bound and f['status']=='COMPLETE' else None,possible_messages=sum(r['result']['status']=='POSSIBLE' for r in readings['joint_vectors']),possible_old_messages=sum(r['result']['status']=='POSSIBLE' for r in readings['old_sequence_rechecks']),inclusion_checks=inclusion))
assert 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_evidence_audit.json',dict(status='pass_fixed_dictionary_evidence_ladder',P1=True,P2=True,P3=all(r['coverage']=='EQUAL' for r in audits),P4=True,P5=True,P6=True,rows=audits,queries_checked=query_count,no_native_claim=True));print(dict(status='PASS',queries_checked=query_count,rows=[{k:v for k,v in r.items() if k!='inclusion_checks'} for r in audits]))
