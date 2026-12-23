from pathlib import Path
import sys,json,itertools,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E588_preregistration.json','data/metadata/E588_input_freeze.json','data/metadata/E588_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E588_PARTIAL_SUPPORT_MATRIX');out=Path('results/E588/v1');originals=load('results/E570/v1/matrix_inputs.json');original_demo=load('results/E583/v1/demo_model.json');old_queries=[json.loads(line) for line in Path('results/E583/v1/queries.jsonl').read_text(encoding='utf8').splitlines()];queries=[json.loads(line) for line in (out/'queries.jsonl').read_text(encoding='utf8').splitlines()];model_rows=load(out/'models.json');models={r['model_name']:r for r in model_rows};rename={'0':'\ue000','1':'\ue001'};old_status={}
for path in load('results/E583/v1/summary.json')['decision_batches']:
    for row in load(path):old_status[row['query_id']]=row['result']['status']
def render(raw):return ''.join(rename[c] for c in raw)
assert len(queries)==91146 and len(models)==4610 and len(old_queries)==44805
for row in model_rows:
    spec=row['spec'];identity=row['original_model'];original=original_demo if identity=='DEMO' else originals[identity];assert spec['plaintext_words']==original['plaintext_words'] and spec['unit_inventory']==[0,1,2] and spec['max_codeword_length']==2
    if row['variant']=='PUA':assert spec['atom_alphabet']==['\ue000','\ue001'] and spec['observed_occurrences']==[render(s) for s in original['observed_occurrences']]
    else:assert spec['observed_occurrences']==original['observed_occurrences'] and spec['atom_alphabet']==(['0','1','2'] if row['variant']=='EXTRA_ATOM' else ['0','1'])
for i,q in enumerate(queries):
    assert q['query_id']==i and q['model_name'] in models
    if i<89610:
        variant='BINARY' if i<44805 else 'PUA';old=old_queries[i%44805];assert q['variant']==variant and q['model_name']==variant+'_'+str(old['model']) and q['original_query_id']==old['query_id'] and q['kind']==old['kind'] and q['indices']==old['indices'];constraints=old['constraints'] if variant=='BINARY' else [[w,render(raw)] for w,raw in old['constraints']];assert q['constraints']==constraints
    else:assert q==dict(query_id=i,variant='EXTRA_ATOM',model_name='EXTRA_ATOM_'+str(i-89610),original_query_id=None,kind='BASE',constraints=[],indices=None)
compilations={json.loads(line)['model_name']:json.loads(line) for line in (out/'compilations.jsonl').read_text(encoding='utf8').splitlines()};full={}
for variant,alphabet in [('BINARY',['0','1']),('PUA',['\ue000','\ue001']),('EXTRA_ATOM',['0','1','2'])]:
    values=[''.join(v) for size in [1,2] for v in itertools.product(alphabet,repeat=size)];full[variant]=[dict(zip([0,1,2],v)) for v in itertools.permutations(values,3)]
summary=load(out/'summary.json');counts=collections.Counter();variant_counts=collections.defaultdict(collections.Counter);indices=[];positive=0;current=None;fitting_base=[];binary_answers={};label_agreements=0;extra_agreements=0;old_base={q['model']:old_status[q['query_id']] for q in old_queries if q['kind']=='BASE'}
for path in summary['decision_batches']:
    for row in load(path):
        index=row['query_id'];indices.append(index);q=queries[index];assert row['model_name']==q['model_name'];record=models[q['model_name']];spec=record['spec'];variant=q['variant'];words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));r=row['result'];counts[r['status']]+=1;variant_counts[variant][r['status']]+=1;compiled=compilations[q['model_name']];c=compiled['compilation'];assert r['compilation']==c
        if current!=q['model_name']:
            current=q['model_name'];fitting_base=[k for k in full[variant] if all(raw in {''.join(k[u] for u in word) for word in words} for raw in raws)];pool=sorted({raw[start:start+size] for raw in raws for start in range(len(raw)) for size in range(1,min(2,len(raw)-start)+1)},key=lambda s:(len(s),s));domain=6 if variant!='EXTRA_ATOM' else 12;assert c['true_domain_size']==domain
            if c['status']=='COMPLETE':assert c['representation']=='PRIVATE_UNASSIGNED_PARTIAL_EXISTENCE'
            if c['status']=='COMPLETE' and not c['cardinality_impossible']:
                assert compiled['literal_pool']==pool and c['effective_domain_size']==len(pool)+3 and c['bit_width']==max(1,(c['effective_domain_size']-1).bit_length()) and compiled['base_smt2'] is not None
        fitting=[k for k in fitting_base if all(''.join(k[u] for u in word)==raw for word,raw in q['constraints'])];expected='POSSIBLE' if fitting else 'IMPOSSIBLE'
        if q['original_query_id'] is not None:assert old_status[q['original_query_id']]==expected
        else:assert old_base[record['original_model']]==expected;extra_agreements+=int(r['status']==expected)
        if r['status']=='UNKNOWN_CENSORED':
            assert r['witness'] is None and r['reason_unknown']
            if c['status']!='COMPLETE':assert r['native_status']=='NOT_RUN_COMPILATION_CENSORED'
            else:assert r['native_status']=='unknown'
        else:
            assert c['status']=='COMPLETE' and r['status']==expected
            if r['status']=='POSSIBLE':
                positive+=1;w=r['witness'];key=dict(w['bindings']);active={u for word in words for u in word};assert set(key)<=active and len(key)==len(w['bindings']) and len(set(key.values()))==len(key) and all(value in compiled['literal_pool'] for value in key.values());extensions=[k for k in full[variant] if all(k[u]==v for u,v in key.items())];assert extensions and all(k in fitting for k in extensions);assert w['full_completion_count']==len(extensions)==math.perm(domain-len(key),3-len(key));assert w['unassigned_units']==[u for u in [0,1,2] if u not in key] and w['anonymous_active_units_omitted']==sorted(active-set(key));certain=[[i for i,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in raws];assert all(certain) and certain==w['certain_lexical_witness_indices'] and r['native_status']=='sat'
            else:
                assert r['witness'] is None
                if c['cardinality_impossible']:assert r['native_status']=='NOT_RUN_FINITE_CERTIFICATE' and r['negative_certificate']=='MORE_RAW_TYPES_THAN_WORD_TYPES'
                else:assert r['native_status']=='unsat' and r['negative_certificate']=='PARTIAL_SUPPORT_BV_UNSAT'
        if variant=='BINARY':binary_answers[q['original_query_id']]=r['status']
        elif variant=='PUA':
            old=binary_answers.get(q['original_query_id'])
            if old in ['POSSIBLE','IMPOSSIBLE'] and r['status'] in ['POSSIBLE','IMPOSSIBLE']:assert old==r['status'];label_agreements+=1
assert indices==list(range(summary['queries'])) and all(counts[k]==summary['counts'][k] for k in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED']);assert 'Ran 33 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');all_complete=len(indices)==91146 and counts['UNKNOWN_CENSORED']==0
if all_complete:assert counts['POSSIBLE']==14046 and counts['IMPOSSIBLE']==77100 and label_agreements==44805 and extra_agreements==1536
dump(out/'independent_partial_support_audit.json',dict(status='audited_partial_support_quotient',P1=True,P2=True,P3=True,P4=True,P5=True,queries_processed=len(indices),queries_registered=91146,counts=dict(counts),variant_counts={k:dict(v) for k,v in variant_counts.items()},all_decisions_complete=all_complete,positive_full_completion_certificates=positive,completed_bijective_label_agreements=label_agreements,completed_extra_atom_base_agreements=extra_agreements,full_key_oracle_sizes=dict(BINARY=120,PUA=120,EXTRA_ATOM=1320),no_solver_compiler_lazy_family_import=True,no_native_claim=True));print(load(out/'independent_partial_support_audit.json'))
