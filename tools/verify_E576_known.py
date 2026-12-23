from pathlib import Path
import sys,itertools,unicodedata,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E576_independent_word_relations import infer_relations,word_relation
from src.statistics.finite_cylinder_cover import compare_unions,cylinder_covered
from src.statistics.codeword_decodability import remainder_decision
from src.statistics.lexical_unit_automorphisms import automorphisms
for p in ['data/metadata/E576_preregistration.json','data/metadata/E576_input_freeze.json','data/metadata/E576_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E576_HIDDEN_BOUNDARY_KNOWN_TRAIN_PILOT');p=load('data/metadata/E576_preregistration.json');out=Path('results/E576/v1');inputs=load(out/'solver_inputs.json');truth=load(out/'audit_truth.json');selection=load(out/'selection.json');source=load('results/E498/v1/case_0.json')['input']['actual_plaintext'];assert len(source)==718 and selection['unicode_version']==unicodedata.unidata_version
# Reconstruct BASE_MARK directly, without importing the input builder/unitizer.
def group(word):
    result=[]
    for c in word:
        if unicodedata.category(c).startswith('M') and result and not unicodedata.category(result[-1][0]).startswith('M'):result[-1]+=c
        else:result.append(c)
    return result
eligible=[];seen=set()
for i,w in enumerate(source):
    units=group(w)
    if w not in seen and len(units)==2 and all(unicodedata.category(u[0]).startswith('L') for u in units):seen.add(w);eligible.append(dict(source_occurrence_index=i,literal_word=w,units=units))
chosen=[eligible[0]]
while len(chosen)<4:
    current={u for row in chosen for u in row['units']}
    candidate=next((row for row in eligible if row not in chosen and set(row['units'])&current),None)
    assert candidate is not None
    chosen.append(candidate)
assert chosen==selection['selection'];labels=sorted({u for row in chosen for u in row['units']});assert labels==selection['unit_labels'];encoded=[[labels.index(u) for u in row['units']] for row in chosen];assert encoded==selection['unit_words']
audits=[];families={};values={};oracle_sets={};query_total=0
def compatible(a,b):
    k=dict(a)
    if any(u in k and k[u]!=v for u,v in b):return None
    k.update(b)
    return tuple(sorted(k.items())) if len(set(k.values()))==len(k) else None
def possible(cover,constraints,length):
    states={tuple(map(tuple,f)) for f in cover};attempts=0
    for word,raw in constraints:
        rows=word_relation(word,raw,length);new=set()
        for a in states:
            for b in rows:
                attempts+=1
                if attempts>1000000:return None
                merged=compatible(a,b)
                if merged is not None:new.add(merged)
        states=new
        if not states:return False
    return bool(states)
for row in load(out/'summary.json')['rows']:
    i=row['case_id'];spec=inputs[i];t=truth[i];unit_ids=spec['unit_inventory'];length=spec['max_codeword_length'];domain=[''.join(v) for n in range(1,length+1) for v in itertools.product('01',repeat=n)];values[i]=domain;actual=dict(t['actual_key']);assert t['actual_key']==load('results/E574/v1/audit_truth.json')[i]['actual_key'];assert list(actual)==unit_ids and len(set(actual.values()))==len(actual);assert all(v in domain for v in actual.values());assert spec['plaintext_words']==encoded[:(3 if spec['arm']=='THREE_WORD_LEXICON' else 4)];raws=sorted({''.join(actual[u] for u in w) for w in encoded[:3]});assert spec['observed_occurrences']==raws+raws[:1]
    codecheck=remainder_decision(t['codewords']);assert codecheck['status']=='COMPLETE' and codecheck['uniquely_decodable']==(spec['encoder']=='UNIQUE_SUFFIX')
    f=load(out/('case_'+str(i)+'_families.json'));cover=[r['bindings'] for r in f['families']];families[i]=cover;oracle=infer_relations(spec['plaintext_words'],spec['observed_occurrences'],unit_ids,['0','1'],length,**p['oracle_bounds']);dump(out/('case_'+str(i)+'_independent_relations.json'),oracle);assert oracle['status']=='COMPLETE';oracle_sets[i]=oracle['families'];comparison=compare_unions(cover,oracle['families'],unit_ids,domain);dump(out/('case_'+str(i)+'_coverage_comparison.json'),comparison)
    if f['status']=='COMPLETE':assert comparison['status']=='EQUAL' and any(all(actual[u]==v for u,v in family) for family in cover)
    else:
        for family in cover:assert cylinder_covered(family,oracle['families'],unit_ids,domain)['status']=='COVERED'
    for family in f['families']:
        key=dict(family['bindings']);assert family['full_injective_completion_count']==math.perm(len(domain)-len(key),len(unit_ids)-len(key));assert all(any(set(w)<=set(key) and ''.join(key[u] for u in w)==raw for w in spec['plaintext_words']) for raw in raws)
    readings=load(out/('case_'+str(i)+'_readings.json'));words=f['plaintext_wordtypes'];rawtypes=f['observed_wordtypes'];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0)
    requests=[(r['result'],[(words[r['word_index']],rawtypes[r['raw_type_index']])]) for r in readings['marginals']]+[(r['result'],[(words[wi],raw) for wi,raw in zip(r['word_indices'],spec['observed_occurrences'])]) for r in readings['joint_vectors']]
    assert [(r['raw_type_index'],r['word_index']) for r in readings['marginals']]==list(itertools.product(range(len(rawtypes)),range(len(words))))
    assert [tuple(r['word_indices']) for r in readings['joint_vectors']]==list(itertools.product(range(len(words)),repeat=len(spec['observed_occurrences'])))
    for result,constraints in requests:
        query_total+=1;counts[result['status']]+=1;expected=possible(oracle['families'],constraints,length)
        if f['status']=='COMPLETE':assert expected is not None and result['status']==('POSSIBLE' if expected else 'IMPOSSIBLE')
        elif result['status']=='IMPOSSIBLE':raise AssertionError('Incomplete cover gave a negative')
        if result['status']=='POSSIBLE':
            witness=result['witness'];key=dict(witness['bindings']);assert set(key)<=set(unit_ids) and len(set(key.values()))==len(key) and all(v in domain for v in key.values());assert all(''.join(key[u] for u in word)==raw for word,raw in constraints);assert all(key[u]==v for u,v in cover[witness['family_index']]);assert witness['full_completion_count']==math.perm(len(domain)-len(key),len(unit_ids)-len(key));assert expected is True
    assert counts==row['query_status_counts'];actual_profile=[[j for j,w in enumerate(words) if ''.join(actual[u] for u in w)==raw] for raw in rawtypes]
    audits.append(dict(case_id=i,family_status=f['status'],coverage_status=comparison['status'],actual_generator_in_retained_cover=any(all(actual[u]==v for u,v in family) for family in cover),oracle_families=len(oracle['families']),actual_key_lexical_domain_sizes=list(map(len,actual_profile)),actual_key_reading_vector_count=math.prod(len(actual_profile[rawtypes.index(raw)]) for raw in spec['observed_occurrences']),codeword_decision=codecheck,query_counts=counts))
for audited in audits:
    spec=inputs[audited['case_id']];auto=automorphisms(spec['plaintext_words'],spec['unit_inventory']);assert auto['status']=='COMPLETE'
    words=list(map(tuple,spec['plaintext_words']));actions=set()
    for permutation in auto['automorphisms']:
        perm=dict(permutation);actions.add(tuple(words.index(tuple(perm[u] for u in w)) for w in words))
    active={u for w in words for u in w};unused=8-len(active);assert len(auto['automorphisms'])==len(actions)*math.factorial(unused)
    audited.update(automorphism_count=len(auto['automorphisms']),distinct_lexical_actions=len(actions),unused_slots=unused,unused_slot_permutation_factor=math.factorial(unused))
assert selection['synthetic_unused_slots']==list(range(len(labels),8))
growth=[]
for base,expanded in [(0,1),(2,3)]:
    checks=[cylinder_covered(f,oracle_sets[expanded],inputs[base]['unit_inventory'],values[base]) for f in oracle_sets[base]];assert all(r['status']=='COVERED' for r in checks);growth.append(dict(base=base,expanded=expanded,status='INCLUDED',checks=checks))
dump(out/'independent_known_audit.json',dict(status='pass_known_train_hidden_boundary_pilot',P1=True,P2=all(r['family_status']!='COMPLETE' or r['actual_generator_in_retained_cover'] for r in audits),P3=all(r['coverage_status']=='EQUAL' for r in audits),P4=True,P5=True,selection_reconstructed_independently=True,known_source_units_supplied=True,rows=audits,growth=growth,queries_checked=query_total,no_native_or_semantic_claim=True));print(load(out/'independent_known_audit.json'))
