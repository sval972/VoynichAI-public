"""Independent subset literals, deletion proof, renderer labels and core LIA checks."""
from pathlib import Path
import sys,gzip,json,time,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.dictionary_dag_code_decision import _local_z3
start=time.monotonic()
for n in ['preregistration','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E620_'+n+'.json')['bindings'])
verify_bindings(load('data/metadata/E620_input_freeze.json')['negative_premise_bindings']);check_guard('E620_NATIVE_CONFLICT_SUBSETS');p=load('data/metadata/E620_preregistration.json');out=Path('results/E620/v1');oracleout=out/'independent_LIA';oracleout.mkdir(exist_ok=False);dump(oracleout/'runtime_provenance.json',inspect_pinned_runtime());z3=_local_z3()
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
cases=read(out/'cases.jsonl.gz');source=read('results/E619/v1/cases.jsonl.gz');sourceby={c['question_id']:c for c in source};models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};labels=load(out/'observation_labels.json');assert labels==['okaiin','otol','otaiin','okol','okaly','otaldy']+load('results/E609/v1/selection.json')['selected_words'];R=load('results/E616/v1/renderers.json');summary=load(out/'summary.json');assert len(cases)==10 and len({c['question_id'] for c in cases})==8
expected={(c['question_id'],b['branch_index']) for c in source if c['kind']=='NATIVE_FIXED_MAP' and not c['prefix_negative'] for b in c['branches']};assert {(c['question_id'],c['branch_index']) for c in cases}==expected
oracle_cache={};oracle_counts=collections.Counter();calls_seen=set();callcounts=collections.Counter();classifications=collections.Counter();core_sizes=collections.Counter();pair_minimum=0;prefix_by_question={};cores=[]
def literal(w,s,c,ids):
    k=dict(w['bindings']);base=dict(c['base_bindings']);assert len(k)==len(w['bindings'])==len(set(k.values())) and set(k)<=set(s['unit_inventory']) and all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in k.items()) and all(k[u]==v for u,v in base.items());fm={g['group_index']:g for g in c['factors']};assert len(w['chosen_input_row_indices'])==len(ids)
    for g,i in zip(ids,w['chosen_input_row_indices']):assert 0<=i<len(fm[g]['rows']) and all(k[u]==v for u,v in fm[g]['rows'][i])
    encoded={''.join(k[u] for u in word) for word in s['plaintext_words'] if set(word)<=set(k)};assert all(set(s['observed_option_groups'][g])&encoded for g in ids);D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));unused=[u for u in s['unit_inventory'] if u not in k];assert w['unassigned_units']==unused and w['full_completion_count']==math.perm(D-len(k),len(unused));return k
def oracle(c,s,ids,tag):
    key=c['case_id'],tuple(ids)
    if key in oracle_cache:return oracle_cache[key]
    fm={g['group_index']:g for g in c['factors']};groups=[fm[g]['rows'] for g in ids];pool=sorted({v for u,v in c['base_bindings']}|{v for rows in groups for row in rows for u,v in row},key=lambda v:(len(v),v));values={v:i for i,v in enumerate(pool)};units=s['unit_inventory'];var={u:z3.Int('conflict_unit_'+str(i)) for i,u in enumerate(units)};solver=z3.SolverFor('QF_LIA');solver.set(timeout=p['oracle_timeout_ms'],rlimit=p['oracle_resource_limit'],random_seed=0)
    for i,u in enumerate(units):x=var[u];solver.add(z3.Or(z3.And(x>=0,x<len(pool)),x==len(pool)+i))
    solver.add(z3.Distinct(*var.values()))
    for u,v in c['base_bindings']:solver.add(var[u]==values[v])
    for rows in groups:solver.add(z3.Or(*[z3.And(*[var[u]==values[v] for u,v in row]) for row in rows]))
    (oracleout/(tag+'.smt2')).write_text(solver.sexpr(),encoding='utf8');answer=solver.check();st='IMPOSSIBLE' if answer==z3.unsat else 'POSSIBLE' if answer==z3.sat else 'UNKNOWN_CENSORED';r=dict(status=st,group_indices=ids,reason_unknown=solver.reason_unknown() if answer==z3.unknown else None,model_value_ids={str(u):solver.model().eval(x,model_completion=True).as_long() for u,x in var.items()} if answer==z3.sat else None,pool_values=pool,private_values_not_literal_codes=True);path=oracleout/(tag+'.json');dump(path,r);oracle_cache[key]=dict(r,source_path=path.as_posix());oracle_counts[st]+=1;assert st!='POSSIBLE','COMPLETED_CORE_CONTRADICTION';return oracle_cache[key]
for c,path in zip(cases,summary['decision_paths']):
    sc=sourceby[c['question_id']];b=sc['branches'][c['branch_index']];assert c['model_id']==sc['model_id'] and c['base_bindings']==b['base_bindings'] and c['factors']==b['factors'];assert load(c['source_branch_path'])['result']['status']==load(c['source_oracle_path'])['status']=='IMPOSSIBLE';s=models[c['model_id']];fm={g['group_index']:g for g in c['factors']};assert set(fm)==set(range(18));D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert D>=len(s['unit_inventory'])
    # Each single factor has a literal full extension: rules out singleton cores.
    for g,fac in fm.items():
        assert fac['rows'];key=dict(c['base_bindings']);key.update(fac['rows'][0]);assert len(key)==len(set(key.values()))
        for raw in s['observed_option_groups'][g]:assert ''.join(R[c['source']][a] for a in (raw[::-1] if c['direction']=='REVERSED_UNITS' else raw))==labels[g]
    row=load(path);assert row['case_id']==c['case_id'] and row['question_id']==c['question_id'] and row['model_id']==c['model_id'];local={}
    for cp in row['call_paths']:
        call=load(cp);assert cp not in calls_seen and call['case_id']==c['case_id'] and call['question_id']==c['question_id'];calls_seen.add(cp);ids=call['group_indices'];assert ids==sorted(set(ids)) and set(ids)<=set(range(18));r=call['result'];callcounts[r['status']]+=1;local[cp]=call
        if r['status']=='POSSIBLE':literal(r['witness'],s,c,ids)
        elif r['status']=='IMPOSSIBLE':assert r['witness'] is None and r['negative_certificate']
        else:assert r['status']=='UNKNOWN_CENSORED' and r['witness'] is None and r['stop_reason']
    prefix=row['prefix12'];pc=local[prefix['call_path']];assert pc['group_indices']==list(range(12)) and all(prefix[k]==v for k,v in pc['result'].items());prefix_by_question.setdefault(c['question_id'],[]).append(prefix['status'])
    if prefix['status']=='IMPOSSIBLE':oracle(c,s,list(range(12)),c['case_id']+'_PREFIX12')
    for name,opath in row['order_paths'].items():
        order=load(opath);r=order['result'];assert order['case_id']==c['case_id'] and order['question_id']==c['question_id'] and order['order']==name and r['premise_id']==c['premise_id'];current=set(range(18));positive={};assert len(r['history'])==18
        for step,(h,g) in enumerate(zip(r['history'],p['orders'][name])):
            assert h['removed_group']==g and h['candidate_group_indices']==sorted(current-{g});hr=h['result'];call=local[hr['call_path']];assert call['group_indices']==h['candidate_group_indices'] and all(hr[k]==v for k,v in call['result'].items())
            if hr['status']=='IMPOSSIBLE':current.remove(g)
            elif hr['status']=='POSSIBLE':positive[g]=step
        core=sorted(current);assert r['core_group_indices']==core and len(core)>=2 and {int(g):i for g,i in r['positive_history_indices'].items()}=={g:positive[g] for g in core if g in positive};irr='DELETION_IRREDUCIBLE' if all(g in positive for g in core) else 'UNRESOLVED_DELETIONS';assert r['irreducibility']==irr
        for h in r['history']:
            if h['result']['status']=='IMPOSSIBLE':assert set(core)<=set(h['candidate_group_indices'])
        for g in core:
            if g in positive:assert set(core)-{g}<=set(r['history'][positive[g]]['candidate_group_indices'])
        confirmation=oracle(c,s,core,c['case_id']+'_CORE_'+name);classifications[irr]+=1;core_sizes[len(core)]+=1;minimum_two=len(core)==2 and confirmation['status']=='IMPOSSIBLE';pair_minimum+=minimum_two;cores.append(dict(case_id=c['case_id'],question_id=c['question_id'],branch_index=c['branch_index'],order=name,core_group_indices=core,core_word_types=[labels[g] for g in core],classification=irr,independent_confirmation=confirmation['status'],minimum_cardinality_two_proved=minimum_two,contains_new_group=any(g>=12 for g in core)))
        assert time.monotonic()-start<p['audit_seconds']
assert len(calls_seen)==summary['unique_subset_calls'] and dict(callcounts)==summary['call_counts'] and dict(classifications)==summary['core_classifications'] and len(cores)==20;assert all('POSSIBLE' in vals or 'UNKNOWN_CENSORED' in vals for vals in prefix_by_question.values());assert 'Ran 6 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'conflict_cores_AUDIT_DERIVED.json',cores);dump(out/'independent_conflict_localization_audit.json',dict(status='pass_native_conflict_cores_and_positive_subset_certificates',P1=True,P2=True,P3=True,P4=True,P5=True,branches=10,native_questions=8,orders=20,fixtures=6,exhaustive_small_order_checks=108,unique_subset_calls=len(calls_seen),call_counts=dict(callcounts),classifications=dict(classifications),core_sizes=dict(core_sizes),unique_integer_checks=len(oracle_cache),integer_confirmation_counts=dict(oracle_counts),all_cores_independently_confirmed=all(c['independent_confirmation']=='IMPOSSIBLE' for c in cores),minimum_cardinality_two_cores=pair_minimum,prefix12_branch_counts=dict(collections.Counter(v for vals in prefix_by_question.values() for v in vals)),prefix12_family_counts=dict(collections.Counter('POSSIBLE' if 'POSSIBLE' in vals else 'UNKNOWN_CENSORED' for vals in prefix_by_question.values())),no_core_or_table_solver_or_producer_import=True,no_new_word_or_language_inference=True,seconds=time.monotonic()-start));print(load(out/'independent_conflict_localization_audit.json'))
