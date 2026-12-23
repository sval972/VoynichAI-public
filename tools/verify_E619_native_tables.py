"""Literal native certificates and independent integer-factor encoding."""
from pathlib import Path
import sys,gzip,json,time,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.dictionary_dag_code_decision import _local_z3
start=time.monotonic()
for n in ['preregistration','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E619_'+n+'.json')['bindings'])
verify_bindings(load('data/metadata/E619_input_freeze.json')['table_source_bindings']);check_guard('E619_NATIVE_SHARED_TABLES');p=load('data/metadata/E619_preregistration.json');out=Path('results/E619/v1');oracleout=out/'independent_LIA';oracleout.mkdir(exist_ok=False);dump(oracleout/'runtime_provenance.json',inspect_pinned_runtime());z3=_local_z3()
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};qs={q['question_id']:q for q in read('results/E610/v1/questions.jsonl.gz')};priorcases=read('results/E617/v1/cases.jsonl.gz');cases=read(out/'cases.jsonl.gz');assert len(cases)==len(priorcases)==240
def literal(w,s,q):
    k=dict(w['bindings']);assert len(k)==len(w['bindings'])==len(set(k.values())) and set(k)<=set(s['unit_inventory']) and all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in k.items());words=sorted(set(map(tuple,s['plaintext_words'])));encoded={}
    for i,word in enumerate(words):
        if set(word)<=set(k):encoded.setdefault(''.join(k[u] for u in word),[]).append(i)
    certain=[[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda r:(len(r),r))) for i in encoded.get(raw,[])] for g in s['observed_option_groups']];assert all(certain) and all(set(word)<=set(k) and ''.join(k[u] for u in word)==raw for word,raw in q);D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));unused=[u for u in s['unit_inventory'] if u not in k];assert w['full_completion_count']==math.perm(D-len(k),len(unused)) and w['unassigned_units']==unused
    if 'certain_option_lexical_witness_indices' in w:assert w['certain_option_lexical_witness_indices']==certain
    return dict(w,certain_option_lexical_witness_indices=certain,no_global_UD_assumption=True)
def independent(b,s,q,tag):
    pool=sorted({v for u,v in b['base_bindings']}|{v for g in b['factors'] for row in g['rows'] for u,v in row},key=lambda v:(len(v),v));ids={v:i for i,v in enumerate(pool)};units=s['unit_inventory'];D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert D>=len(units) and all(1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for v in pool);variables={u:z3.Int('table_unit_'+str(i)) for i,u in enumerate(units)};solver=z3.SolverFor('QF_LIA');solver.set(timeout=p['oracle_timeout_ms'],rlimit=p['oracle_resource_limit'],random_seed=0)
    for i,u in enumerate(units):x=variables[u];solver.add(z3.Or(z3.And(x>=0,x<len(pool)),x==len(pool)+i))
    solver.add(z3.Distinct(*variables.values()))
    for u,v in b['base_bindings']:solver.add(variables[u]==ids[v])
    for g in b['factors']:solver.add(z3.Or(*[z3.And(*[variables[u]==ids[v] for u,v in row]) for row in g['rows']]))
    (oracleout/(tag+'.smt2')).write_text(solver.sexpr(),encoding='utf8');t=time.monotonic();answer=solver.check();status='POSSIBLE' if answer==z3.sat else 'IMPOSSIBLE' if answer==z3.unsat else 'UNKNOWN_CENSORED';w=None
    if answer==z3.sat:
        model=solver.model();values={u:model.eval(x,model_completion=True).as_long() for u,x in variables.items()};assert len(values)==len(set(values.values()));needed={u for u,v in b['base_bindings']};support=[]
        for g in b['factors']:
            i=next(i for i,row in enumerate(g['rows']) if all(values[u]==ids[v] for u,v in row));support.append(i);needed.update(u for u,v in g['rows'][i])
        assert all(0<=values[u]<len(pool) for u in needed);key={u:pool[values[u]] for u in sorted(needed)};unused=[u for u in units if u not in key];w=literal(dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=unused,full_completion_count=math.perm(D-len(key),len(unused)),chosen_input_row_indices=support),s,q)
    result=dict(status=status,witness=w,reason_unknown=solver.reason_unknown() if answer==z3.unknown else None,seconds=time.monotonic()-t,original_domain=D,private_unused_unit_sentinels_not_literal_codes=True);dump(oracleout/(tag+'.json'),result);return result
counts=collections.Counter();maincounts=collections.Counter();bcounts=collections.Counter();oraclecounts=collections.Counter();pairednegative=0;newnegativebranches=0;resolved=0;certificates={};best={};branchcount=0;summary=load(out/'summary.json');controlP=0
for path,c,prior in zip(summary['decision_paths'],cases,priorcases):
    for field in ['question_id','model_id','old_question_id','kind','prefix_negative','prefix_source']:assert c[field]==prior[field]
    old=load('results/E617/v1/decisions/'+c['question_id']+'.json');assert len(c['branches'])==len(old['branches'])==len(prior['mandatory_query_keys']);s=models[c['model_id']];query=qs[c['question_id']]['positive_queries'];row=load(path);assert row['question_id']==c['question_id'] and row['model_id']==c['model_id'] and row['prefix_negative']==c['prefix_negative'];assert len(row['branch_paths'])==len(c['branches']);bestbranches=[];nativecert=None
    for i,(b,branchpath) in enumerate(zip(c['branches'],row['branch_paths'])):
        assert b['branch_index']==i and b['base_bindings']==prior['mandatory_query_keys'][i] and len(b['factors'])==18
        for g,source in zip(b['factors'],old['branches'][i]['table_paths']):
            t=load(source);assert g['source_path']==source and g['source_sha256']==sha(source) and g['group_index']==t['group_index'] and g['rows']==[v['bindings'] for v in t['table']['rows']] and t['table']['status']=='COMPLETE'
        br=load(branchpath);assert br['question_id']==c['question_id'] and br['model_id']==c['model_id'] and br['branch_index']==i;r=br['result'];st=r['status'];bcounts[st]+=1;branchcount+=1
        if st=='POSSIBLE':
            w=literal(br['native_certificate'],s,query);assert w['bindings']==r['witness']['bindings'];k=dict(w['bindings']);assert all(k[u]==v for u,v in b['base_bindings']);assert len(w['chosen_input_row_indices'])==18
            for g,j in zip(b['factors'],w['chosen_input_row_indices']):assert 0<=j<len(g['rows']) and all(k[u]==v for u,v in g['rows'][j])
            nativecert=nativecert or w
        elif st=='IMPOSSIBLE':assert r['witness'] is None and r['negative_certificate'];newnegativebranches+=1
        else:assert st=='UNKNOWN_CENSORED' and r['witness'] is None and r['stop_reason']
        o=independent(b,s,query,c['question_id']+'_B'+str(i).zfill(2));oraclecounts[o['status']]+=1;assert not (st=='POSSIBLE' and o['status']=='IMPOSSIBLE') and not (st=='IMPOSSIBLE' and o['status']=='POSSIBLE');pairednegative+=st==o['status']=='IMPOSSIBLE';bst=st
        if st=='UNKNOWN_CENSORED' and o['status']=='POSSIBLE':bst='POSSIBLE';nativecert=nativecert or o['witness'];resolved+=1
        bestbranches.append(bst);assert time.monotonic()-start<p['audit_seconds']
    main='IMPOSSIBLE' if c['prefix_negative'] or bestbranches and all(load(x)['result']['status']=='IMPOSSIBLE' for x in row['branch_paths']) else 'POSSIBLE' if any(load(x)['result']['status']=='POSSIBLE' for x in row['branch_paths']) else 'UNKNOWN_CENSORED';assert row['status']==main;maincounts[main]+=1;bst='IMPOSSIBLE' if c['prefix_negative'] or bestbranches and all(v=='IMPOSSIBLE' for v in bestbranches) else 'POSSIBLE' if 'POSSIBLE' in bestbranches else 'UNKNOWN_CENSORED';counts[bst]+=1;best[c['question_id']]=dict(status=bst,positive_certificate=nativecert,branch_best_statuses=bestbranches,prefix_negative=c['prefix_negative']);certificates[c['question_id']]=nativecert
    if c['kind']=='KNOWN_SUPPLIED':assert bst=='POSSIBLE';controlP+=1
assert branchcount==26 and len(best)==summary['processed']==240 and dict(maincounts)==summary['question_counts'] and dict(bcounts)==summary['branch_counts'] and controlP==16;assert 'Ran 14 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'best_native_answers_AUDIT_DERIVED.json',best);dump(out/'independent_native_shared_table_audit.json',dict(status='pass_native_common_key_tables_and_independent_integer_encoding',P1=True,P2=True,P3=True,P4=True,P5=True,questions=240,branches=26,fixtures=14,main_question_counts=dict(maincounts),best_question_counts=dict(counts),branch_counts=dict(bcounts),oracle_branch_counts=dict(oraclecounts),completed_negative_branches=newnegativebranches,paired_negative_branches=pairednegative,all_completed_negatives_independently_confirmed=pairednegative==newnegativebranches,unknown_branches_resolved_by_literal_LIA_key=resolved,all_known_controls_possible=True,no_completed_disagreement=True,no_table_engine_table_builder_or_producer_import=True,no_new_negative_from_confirmation_unknown=True,seconds=time.monotonic()-start));print(load(out/'independent_native_shared_table_audit.json'))
