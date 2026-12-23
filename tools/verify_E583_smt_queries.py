from pathlib import Path
import sys,itertools,json,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E583_preregistration.json','data/metadata/E583_input_freeze.json','data/metadata/E583_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E583_INDEPENDENT_SMT_FINITE_MATRIX');out=Path('results/E583/v1');specs=load('results/E570/v1/matrix_inputs.json');queries=[json.loads(line) for line in (out/'queries.jsonl').read_text(encoding='utf8').splitlines()];assert len(queries)==44805;expected_queries=[];prior=[]
for path in load('results/E580/v1/summary.json')['case_batches']:
    for row in load(path):
        i=row['case_id'];spec=specs[i];words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));expected_queries.append((i,'BASE',[],None));prior.append(row['base_feasibility']['status'])
        for r in row['marginals']:expected_queries.append((i,'MARGINAL',[[list(words[r['word_index']]),raws[r['raw_type_index']]]],[r['raw_type_index'],r['word_index']]));prior.append(r['result']['status'])
        for r in row['joint_vectors']:expected_queries.append((i,'JOINT',[[list(words[wi]),raw] for wi,raw in zip(r['word_indices'],spec['observed_occurrences'])],r['word_indices']));prior.append(r['result']['status'])
demo=load('results/E580/v1/fixed_demonstrations.json')
for row in demo['queries']:expected_queries.append(('DEMO','DEMO',row['queries'],None));prior.append(row['result']['status'])
for index,(q,expected) in enumerate(zip(queries,expected_queries)):assert q['query_id']==index and (q['model'],q['kind'],q['constraints'],q['indices'])==expected
full=[dict(zip([0,1,2],v)) for v in itertools.permutations(['0','1','00','01','10','11'],3)];base_keys={};summary=load(out/'summary.json');counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);indices=[];witnesses=0;native_checks=0
def get_spec(model):return load(out/'demo_model.json') if model=='DEMO' else specs[model]
for path in summary['decision_batches']:
    for row in load(path):
        index=row['query_id'];indices.append(index);q=queries[index];assert row['model']==q['model'];spec=get_spec(q['model']);words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));r=row['result'];counts[r['status']]+=1
        if q['model'] not in base_keys:base_keys[q['model']]=[k for k in full if all(raw in {''.join(k[u] for u in w) for w in words} for raw in raws)]
        fitting=[k for k in base_keys[q['model']] if all(''.join(k[u] for u in w)==raw for w,raw in q['constraints'])];expected='POSSIBLE' if fitting else 'IMPOSSIBLE';assert prior[index]==expected
        if r['status']=='UNKNOWN_CENSORED':assert r['native_status']=='unknown' and r['reason_unknown'] and r['witness'] is None
        else:
            native_checks+=1;assert r['status']==expected
            if r['status']=='POSSIBLE':
                witnesses+=1;w=r['witness'];key=dict(w['bindings']);active={u for word in words for u in word};assert set(key)==active and len(key)==len(w['bindings']) and len(set(key.values()))==len(key);extensions=[k for k in full if all(k[u]==v for u,v in key.items())];assert extensions and all(k in fitting for k in extensions);assert len(extensions)==w['full_completion_count']==math.perm(6-len(key),3-len(key));assert w['unassigned_units']==[u for u in [0,1,2] if u not in key];certain=[[i for i,word in enumerate(words) if ''.join(key[u] for u in word)==raw] for raw in raws];assert certain==w['certain_lexical_witness_indices'] and all(certain);assert r['native_status']=='sat'
            else:assert r['native_status']=='unsat' and r['negative_certificate']=='SMT_UNSAT_FINITE_MODEL' and r['witness'] is None
        assert r['timeout_ms']==500 and r['resource_limit']==1000000
assert indices==list(range(summary['queries'])) and counts==summary['counts'];assert 'Ran 16 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');models={queries[i]['model'] for i in indices};assert len(models)==summary['base_models_exported'] and all((out/'base_smt2'/('model_'+str(model)+'.smt2')).is_file() for model in models)
dump(out/'independent_smt_audit.json',dict(status='audited_independent_finite_string_model',P1=True,P2=True,P3=True,P4=True,queries_processed=len(indices),queries_registered=44805,completed_native_decisions=native_checks,counts=counts,all_registered_processed=len(indices)==44805,all_decisions_complete=len(indices)==44805 and counts['UNKNOWN_CENSORED']==0,positive_full_completion_certificates=witnesses,original_query_order_and_equations_checked=True,no_z3_lazy_family_or_equation_import=True,no_native_corpus_claim=True));print(load(out/'independent_smt_audit.json'))
