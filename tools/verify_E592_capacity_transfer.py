from pathlib import Path
import sys,json,itertools,math,collections,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E592_preregistration.json','data/metadata/E592_input_freeze.json','data/metadata/E592_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E592_POSITIVE_CAPACITY_TRANSFER');out=Path('results/E592/v1');models=load(out/'models.json');by_name={m['model_name']:m for m in models};old_models={m['model_name']:m for m in load('results/E588/v1/models.json') if m['variant']=='BINARY'};rename={'0':'\ue100','1':'\ue101'};old_queries=[json.loads(line) for line in Path('results/E588/v1/queries.jsonl').read_text(encoding='utf8').splitlines() if json.loads(line)['variant']=='BINARY'];queries=load(out/'queries.json');assert len(queries)==44805 and len(models)==1537;original={}
for path in load('results/E588/v1/summary.json')['decision_batches']:
    for row in load(path):
        if row['query_id']<44805:original[row['query_id']]=row
def rendered(raw):return ''.join(rename[c] for c in raw)
def expected_reduction(spec):
    size=len(spec['unit_inventory']);length=spec['max_codeword_length'];D=sum(len(spec['atom_alphabet'])**i for i in range(1,length+1));observed=set(''.join(spec['observed_occurrences']));subset=[c for c in spec['atom_alphabet'] if c in observed];remaining=[c for c in spec['atom_alphabet'] if c not in observed]
    while not subset or sum(len(subset)**i for i in range(1,length+1))<size:subset.append(remaining.pop(0))
    auxiliary=dict(spec,atom_alphabet=subset);return D,sum(len(subset)**i for i in range(1,length+1)),auxiliary
for m in models:
    assert m['source']==old_models[m['model_name']]['spec'];source=m['source'];target=dict(source,atom_alphabet=['\ue100','\ue101','\ue102'],observed_occurrences=[rendered(s) for s in source['observed_occurrences']]);assert m['target']==target;D,d,aux=expected_reduction(target);assert (D,d)==(12,6) and m['reduction']['auxiliary_model']==aux and m['reduction']['original_domain']==D and m['reduction']['auxiliary_domain']==d
for q,old in zip(queries,old_queries):assert q==dict(query_id=old['query_id'],source_model=old['model_name'],kind=old['kind'],source_constraints=old['constraints'],target_constraints=[[w,rendered(raw)] for w,raw in old['constraints']],source_original_query_id=old['original_query_id'])
alphabet=['\ue100','\ue101','\ue102'];values=[''.join(v) for n in [1,2] for v in itertools.product(alphabet,repeat=n)];keys=[dict(zip([0,1,2],v)) for v in itertools.permutations(values,3)];assert len(keys)==1320;counts=collections.Counter();indices=[];positive=0;current=None;fitting_base=[];words=[];summary=load(out/'summary.json')
for path in summary['transfer_batches']:
    for r in load(path):
        i=r['query_id'];indices.append(i);q=queries[i];m=by_name[q['source_model']];target=m['target'];assert r['model_name']==q['source_model'] and not r['target_solver_run'] and r['status']==original[i]['result']['status'];counts[r['status']]+=1
        if current!=r['model_name']:
            current=r['model_name'];words=sorted(set(map(tuple,target['plaintext_words'])));raws=sorted(set(target['observed_occurrences']));fitting_base=[k for k in keys if all(raw in {''.join(k[u] for u in word) for word in words} for raw in raws)]
        fitting=[k for k in fitting_base if all(''.join(k[u] for u in word)==raw for word,raw in q['target_constraints'])];assert r['status']==('POSSIBLE' if fitting else 'IMPOSSIBLE')
        if r['status']=='POSSIBLE':
            positive+=1;w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set([0,1,2]);assert all(v in values for v in key.values());completions=[k for k in keys if all(k[u]==v for u,v in key.items())];assert completions and all(k in fitting for k in completions);assert len(completions)==w['full_completion_count']==math.perm(12-len(key),3-len(key));assert w['source_completion_count']==original[i]['result']['witness']['full_completion_count']==math.perm(6-len(key),3-len(key));assert w['transported_queries']==q['target_constraints'];assert w['unassigned_units']==[u for u in [0,1,2] if u not in key];certain=[[j for j,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in raws];assert all(certain) and certain==w['certain_lexical_witness_indices'];assert w['not_full_key_count_isomorphism'] and w['no_translation_claim']
        else:assert r['witness'] is None and not fitting
    print(dict(audited=len(indices),counts=dict(counts)),flush=True)
assert indices==list(range(summary['processed'])) and dict(counts)==summary['counts'];plans=load(out/'native_auxiliary_plan.json');old_native=load('results/E590/v1/models.json');lexica=load('results/E590/v1/lexica.json');alphabets=load('results/E590/v1/alphabets.json');groups=collections.defaultdict(list)
for plan,m in zip(plans,old_native):
    assert plan['model_id']==m['model_id'] and plan['population']==m['population'];identity=m['identity'];lex=lexica[identity['view']];spec=dict(plaintext_words=lex['plaintext_words'],observed_occurrences=identity['observed_occurrences'],unit_inventory=lex['unit_inventory'],atom_alphabet=alphabets[identity['source']]['atom_alphabet'],max_codeword_length=identity['max_codeword_length']);D,d,aux=expected_reduction(spec);assert plan['source_spec_sha256']==hashlib.sha256(json.dumps(spec,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest();assert plan['original_domain']==D and plan['auxiliary_domain']==d and D>=d>=len(spec['unit_inventory']) and d<=4096 and plan['auxiliary_alphabet']==aux['atom_alphabet'];assert plan['removed_atoms']==[c for c in spec['atom_alphabet'] if c not in aux['atom_alphabet']];labels={};rawpattern=[]
    for raw in spec['observed_occurrences']:
        row=[]
        for c in raw:
            if c not in labels:labels[c]=len(labels)
            row.append(labels[c])
        rawpattern.append(row)
    payload=dict(plaintext_words=spec['plaintext_words'],unit_inventory=spec['unit_inventory'],max_codeword_length=spec['max_codeword_length'],raw_pattern=rawpattern,both_original_and_auxiliary_capacity_must_be_sufficient=True);signature=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert signature==plan['canonical_signature'] and labels==plan['observed_atom_ids'];groups[signature].append(m['model_id'])
classes=load(out/'native_equivalence_classes.json');assert dict(groups)==classes['classes'] and len(plans)==len(old_native)==528;assert 'Ran 22 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');complete=len(indices)==44805
if complete:assert counts['POSSIBLE']==6489 and counts['IMPOSSIBLE']==38316
dump(out/'independent_target_capacity_audit.json',dict(status='pass_full_target_rule_and_auxiliary_capacity_audit',P1=True,P2=True,P3=True,P4=True,processed=len(indices),registered=44805,all_questions_complete=complete,counts=dict(counts),positive_full_target_completions_checked=positive,target_full_rules=1320,native_models_packaged=528,native_equivalence_classes=len(groups),largest_auxiliary_domain=max(p['auxiliary_domain'] for p in plans),no_reduction_or_transport_helper_import=True,no_new_native_inference=True,no_translation_claim=True));print(dict(status='AUDITED',questions=len(indices),native_classes=len(groups)))
