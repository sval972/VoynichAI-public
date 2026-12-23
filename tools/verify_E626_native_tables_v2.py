from pathlib import Path
import sys,time,math,collections,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,canonical_audit,table_audit,certificate,formal_extension,fits
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.dictionary_dag_code_decision import _local_z3
start=time.monotonic()
for n in ['preregistration','output_freeze','audit_method_freeze','audit_access_amendment_v2']:verify_bindings(load('data/metadata/E626_'+n+'.json')['bindings'])
check_guard('E626_NATIVE_BLIND_TABLE_PILOT');p=load('data/metadata/E626_preregistration.json');out=Path('results/E626/v1');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==16
oracleout=out/'independent_LIA_v2';oracleout.mkdir(exist_ok=False);dump(oracleout/'runtime_provenance.json',inspect_pinned_runtime());z3=_local_z3();canonical=canonical_audit(out/'canonical_patterns.jsonl.gz');models={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json') if m['kind']=='NATIVE_ROUTE_UNION'}
def independent(t,s,mid):
    if t['status']!='COMPLETE':return dict(status='UNSUPPORTED_SCOPE',reason='INCOMPLETE_TABLES',witness=None)
    if t['original_capacity_impossible']:return dict(status='IMPOSSIBLE',reason='INDEPENDENT_ORIGINAL_CAPACITY',witness=None)
    groups=[[row['bindings'] for row in g['rows']] for g in t['tables']];nr=sum(map(len,groups));nt=sum(len(row) for g in groups for row in g)
    if nr>p['oracle_max_rows'] or nt>p['oracle_max_terms']:return dict(status='UNSUPPORTED_SCOPE',reason='FROZEN_FORMULA_SIZE_CAP',rows=nr,terms=nt,witness=None)
    ts=time.monotonic();pool=sorted({v for g in groups for row in g for u,v in row},key=lambda v:(len(v),v));ids={v:i for i,v in enumerate(pool)};units=s['unit_inventory'];D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert D>=len(units);variables={u:z3.Int('native_table_unit_'+str(i)) for i,u in enumerate(units)};solver=z3.SolverFor('QF_LIA');solver.set(timeout=p['oracle_timeout_ms'],rlimit=p['oracle_resource_limit'],random_seed=0)
    for i,u in enumerate(units):x=variables[u];solver.add(z3.Or(z3.And(x>=0,x<len(pool)),x==len(pool)+i))
    solver.add(z3.Distinct(*variables.values()))
    for g in groups:
        terms=[]
        for row in g:
            if time.monotonic()-ts>=p['oracle_compile_seconds']:return dict(status='UNKNOWN_CENSORED',reason='FORMULA_COMPILE_CAP',rows=nr,terms=nt,witness=None)
            terms.append(z3.And(*[variables[u]==ids[v] for u,v in row]))
        solver.add(z3.Or(*terms))
    with gzip.open(oracleout/(mid+'.smt2.gz'),'wt',encoding='utf8') as f:f.write(solver.sexpr())
    begin=time.monotonic();a=solver.check();status='POSSIBLE' if a==z3.sat else 'IMPOSSIBLE' if a==z3.unsat else 'UNKNOWN_CENSORED';w=None
    if a==z3.sat:
        solution=solver.model();values={u:solution.eval(x,model_completion=True).as_long() for u,x in variables.items()};assert len(values)==len(set(values.values()));needed=set();chosen=[]
        for g in groups:
            i=next(i for i,row in enumerate(g) if all(values[u]==ids[v] for u,v in row));chosen.append(i);needed.update(u for u,v in g[i])
        assert all(0<=values[u]<len(pool) for u in needed);w=certificate({u:pool[values[u]] for u in needed},s);w['chosen_input_row_indices']=chosen
    return dict(status=status,witness=w,reason_unknown=solver.reason_unknown() if a==z3.unknown else None,rows=nr,terms=nt,compile_seconds=begin-ts,check_seconds=time.monotonic()-begin,private_sentinels_not_literal_codes=True)
cases={};fresh=collections.Counter();tables=collections.Counter();oracles=collections.Counter();pairs=0;proofs={};pairednegative=set();unconfirmed=set()
for path in summary['case_paths']:
    c,=read(path);mid=c['model_id'];s=models[mid]['spec'];t=c['tables'];r=c['result'];assert c['kind']=='NATIVE_ROUTE_UNION' and c['no_old_or_supplied_word_seed'];pairs+=table_audit(t,s,canonical);fresh[r['status']]+=1;tables[t['status']]+=1;entries=[]
    def add(w,source):
        key=dict(w['bindings']);assert len(key)==len(w['bindings']);cert=certificate(key,s)
        if 'full_completion_count' in w:assert cert['full_completion_count']==w['full_completion_count']
        existing=next((e for e in entries if e['ordinary_certificate']['bindings']==cert['bindings']),None)
        if existing:existing['source_refs'].append(source)
        else:entries.append(dict(ordinary_certificate=cert,formal_certificate=formal_extension(key,s),source_refs=[source]))
    if r['status']=='POSSIBLE':
        assert t['status']=='COMPLETE';add(r['witness'],dict(kind='FRESH_TABLE_SEARCH',path=path));key=dict(r['witness']['bindings']);assert len(r['witness']['chosen_input_row_indices'])==len(t['tables'])
        for g,i in zip(t['tables'],r['witness']['chosen_input_row_indices']):assert all(key[u]==v for u,v in g['rows'][i]['bindings'])
    elif r['status']=='IMPOSSIBLE':assert t['status']=='COMPLETE' and r['witness'] is None
    else:assert r['status']=='UNKNOWN_CENSORED' and r['witness'] is None
    o=independent(t,s,mid);dump(oracleout/(mid+'.json'),o);oracles[o['status']]+=1
    assert not (r['status']=='POSSIBLE' and o['status']=='IMPOSSIBLE') and not (r['status']=='IMPOSSIBLE' and o['status']=='POSSIBLE')
    if o['status']=='POSSIBLE':add(o['witness'],dict(kind='INDEPENDENT_INTEGER_SEARCH',path=(oracleout/(mid+'.json')).as_posix()))
    if r['status']==o['status']=='IMPOSSIBLE':pairednegative.add(mid)
    elif r['status']=='IMPOSSIBLE' or o['status']=='IMPOSSIBLE':unconfirmed.add(mid)
    cases[mid]=c;proofs[mid]=entries;print(dict(model=mid,primary=r['status'],independent=o['status']),flush=True);assert time.monotonic()-start<p['audit_seconds']
assert dict(fresh)==summary['counts'] and dict(tables)==summary['table_counts'] and len(cases)==16
# All fresh output was frozen before this delayed prior-blind comparison.
prior=load('results/E623/v1/positive_proofs_AUDIT_DERIVED.json');prioranswers=load('results/E623/v1/best_union_answers_AUDIT_DERIVED.json');questions=read('results/E622/v1/NATIVE/questions.jsonl.gz');inherited=0;best={};oldmodels={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};members={}
for q in questions:
    mid=q['model_id']
    if mid not in models:continue
    s=models[mid]['spec'];entries=proofs[mid]
    for old in prior[q['question_id']]:
        cert=certificate(dict(old['ordinary_certificate']['bindings']),s);inherited+=1;assert cases[mid]['result']['status']!='IMPOSSIBLE' and mid not in unconfirmed and mid not in pairednegative
        existing=next((e for e in entries if e['ordinary_certificate']['bindings']==cert['bindings']),None);ref=dict(kind='INHERITED_BLIND_E623',question_id=q['question_id'],proof_id=old['proof_id'])
        if existing:existing['source_refs'].append(ref)
        else:entries.append(dict(ordinary_certificate=cert,formal_certificate=formal_extension(dict(cert['bindings']),s),source_refs=[ref]))
    if mid in pairednegative:assert not entries;ordinary=formal='IMPOSSIBLE'
    else:ordinary='POSSIBLE' if entries else 'UNKNOWN_CENSORED';formal='POSSIBLE' if any(e['formal_certificate'] for e in entries) else 'UNKNOWN_CENSORED'
    for i,e in enumerate(entries):e['proof_id']=mid+'_P'+str(i).zfill(3)
    best[mid]=dict(ordinary_status=ordinary,formal_UD_status=formal,primary_status=cases[mid]['result']['status'],independent_status=load(oracleout/(mid+'.json'))['status'],proof_ids=[e['proof_id'] for e in entries],unpaired_negative_preserved_as_unknown=mid in unconfirmed)
    for oldmid in models[mid]['old_model_ids']:
        supported=[e for e in entries if fits(dict(e['ordinary_certificate']['bindings']),oldmodels[oldmid])]
        members[oldmid]=dict(union_model_id=mid,ordinary_status='IMPOSSIBLE' if mid in pairednegative else 'POSSIBLE' if supported else 'UNKNOWN_CENSORED',formal_UD_status='IMPOSSIBLE' if mid in pairednegative else 'POSSIBLE' if any(e['formal_certificate'] for e in supported) else 'UNKNOWN_CENSORED',proof_ids=[e['proof_id'] for e in supported])
    for e in entries:assert any(e['proof_id'] in members[x]['proof_ids'] for x in models[mid]['old_model_ids'])
assert len(best)==16 and len(members)==256
dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'best_native_union_answers_AUDIT_DERIVED.json',best);dump(out/'old_member_projections_AUDIT_DERIVED.json',members)
neword=[mid for mid,v in best.items() if v['ordinary_status']=='POSSIBLE' and not any(prioranswers[q['question_id']]['ordinary_status']=='POSSIBLE' for q in questions if q['model_id']==mid)]
newformal=[mid for mid,v in best.items() if v['formal_UD_status']=='POSSIBLE' and not any(prioranswers[q['question_id']]['formal_UD_status']=='POSSIBLE' for q in questions if q['model_id']==mid)]
assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<p['max_artifact_bytes']
dump(out/'independent_native_table_audit.json',dict(status='pass_native_blind_tables_literals_and_integer_crosscheck',P1=True,P2=True,P3=True,P4=True,P5=True,models=16,fixtures=27,fresh_counts=dict(fresh),table_counts=dict(tables),oracle_counts=dict(oracles),canonical_patterns=len(canonical),literal_length_eligible_pairs=pairs,paired_ordinary_negative_unions=sorted(pairednegative),unconfirmed_negative_unions=sorted(unconfirmed),best_ordinary_counts=dict(collections.Counter(v['ordinary_status'] for v in best.values())),best_formal_counts=dict(collections.Counter(v['formal_UD_status'] for v in best.values())),old_member_ordinary_counts=dict(collections.Counter(v['ordinary_status'] for v in members.values())),old_member_formal_counts=dict(collections.Counter(v['formal_UD_status'] for v in members.values())),new_ordinary_union_positives=neword,new_formal_union_positives=newformal,inherited_blind_refs=inherited,no_completed_disagreement=True,no_compiler_or_table_search_import=True,no_language_or_translation_claim=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_NATIVE_BLIND_TABLES',best=dict(collections.Counter(v['ordinary_status'] for v in best.values()))))
