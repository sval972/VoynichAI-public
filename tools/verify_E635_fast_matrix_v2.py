"""Reuse audited immutable matrix inputs; independently check actual gate stop."""
from pathlib import Path
import sys,time,collections,copy,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,formal_extension,fits
from tools.E635_prefix_full_key_v2 import retain_formal_full_key
start=time.monotonic()
for n in ['preregistration','qualification_output_freeze','matrix_code_freeze','matrix_input_freeze','matrix_output_freeze','matrix_audit_method_freeze','prefix_full_key_amendment_v2']:verify_bindings(load('data/metadata/E635_'+n+'.json')['bindings'])
for tag in ['E635_FAST_MATRIX_READINESS','E635_FRESH_FAST_BOOLEAN_MATRIX']:check_guard(tag)
qa=load('results/E635/v1/QUAL/independent_finite_table_full_key_audit.json');oldinputaudit=load('results/E634/v1/independent_boolean_matrix_audit.json');assert all(qa[k] and oldinputaudit[k] for k in ['P1','P2','P3','P4','P5']) and qa['negative_core_questions_checked']==14987
inputroot=Path('results/E635/v1/MATRIX');out=inputroot/'AUDIT_V2';out.mkdir(exist_ok=False);summary=load(inputroot/'summary.json');assert summary['status']=='CONTROL_GATE_NOT_MET' and summary['control_gate'] is False and not summary['halt'];cases=read('results/E634/v1/cases_without_answers.jsonl.gz');classes=read('results/E634/v1/classes_without_answers.jsonl.gz');bycase={c['case_id']:c for c in cases};assert len(cases)==64 and len(classes)==32
stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E635_prefix_full_key_v2'));(out/'prefix_full_key_fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==6
def ids(s):
    result={}
    for group in s['observed_option_groups']:
        for raw in group:
            for a in raw:
                if a not in result:result[a]=len(result)
    return result
def certain(s,key):
    words=sorted(set(map(tuple,s['plaintext_words'])));encoded={}
    for i,w in enumerate(words):
        if set(w)<=set(key):encoded.setdefault(''.join(key[u] for u in w),[]).append(i)
    return [[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda r:(len(r),r))) for i in encoded.get(raw,[])] for g in s['observed_option_groups']]
proofs={cid:[] for cid in bycase};fresh={};freshcounts={};profile=[]
def add(cid,w,ref,formal_source="OBSERVED_KEY"):
    s=bycase[cid]['spec'];key=dict(w['bindings']);assert len(key)==len(w['bindings']);cert=certificate(key,s)
    if 'full_completion_count' in w:assert cert['full_completion_count']==w['full_completion_count']
    if formal_source=='OBSERVED_KEY':
        observed={a for g in s['observed_option_groups'] for raw in g for a in raw};assert set(''.join(key.values()))<=observed;candidate_formal=formal_extension(key,s)
    else:candidate_formal=retain_formal_full_key(key,s,formal_source)
    existing=next((e for e in proofs[cid] if e['ordinary_certificate']['bindings']==cert['bindings']),None)
    if existing:
        existing['source_refs'].append(ref)
        if existing['formal_certificate'] is None and candidate_formal is not None:existing['formal_certificate']=candidate_formal
        return existing
    e=dict(proof_id=cid+'_P'+str(len(proofs[cid])).zfill(3),ordinary_certificate=cert,formal_certificate=candidate_formal,source_refs=[ref]);proofs[cid].append(e);return e
assert len(summary['decision_paths'])==summary['processed_classes']==16
for i,path in enumerate(summary['decision_paths']):
    cl=classes[i];record=load(path);r=record['result'];assert cl['kind']=='KNOWN_BLIND_BASE' and record['class_id']==cl['class_id'] and record['representative_case_id']==cl['representative_case_id'] and record['no_old_supplied_word_or_teacher_seed'];assert [p['case_id'] for p in record['projections']]==cl['members'] and r['status'] in ['POSSIBLE','UNKNOWN_CENSORED'];assert r['negative_core_group_indices'] is None;profile.append(dict(class_id=cl['class_id'],status=r['status'],reason=r['reason'],compilation_complete=r['compilation_complete'],formula_bytes=r['formula_bytes'],compile_seconds=r['compile_seconds'],check_seconds=r['check_seconds']))
    key=None
    if r['status']=='POSSIBLE':
        w=r['witness'];key=dict(w['bindings']);cert=certificate(key,cl['spec']);assert len(key)==len(w['bindings']) and cert['full_completion_count']==w['full_completion_count'] and len(w['chosen_input_row_indices'])==cl['sample_groups']
        for g,j in zip(cl['groups'],w['chosen_input_row_indices']):assert all(key[u]==v for u,v in g[j])
    else:assert r['witness'] is None and r['stop_reason']
    for projection in record['projections']:
        cid=projection['case_id'];c=bycase[cid];s=c['spec'];assert projection['status']==r['status'] and cid not in fresh;fresh[cid]=r['status'];freshcounts.setdefault(str(c['sample_groups']),collections.Counter())[r['status']]+=1
        if key is not None:
            a=ids(cl['spec']);b=ids(s);reverse={j:ch for ch,j in b.items()};rename={ch:reverse[j] for ch,j in a.items()};expected={u:''.join(rename[ch] for ch in code) for u,code in key.items()};w=projection['witness'];assert dict(w['bindings'])==expected and w['source_completion_count']==r['witness']['full_completion_count'] and w['atom_bijection']==[[ch,rename[ch]] for ch in a] and w['certain_option_lexical_witness_indices']==certain(s,expected);add(cid,w,dict(kind='FRESH_FAST_TRACKED_BOOLEAN',class_id=cl['class_id']))
        else:assert projection['witness'] is None
nativeids={c['case_id'] for c in cases if c['kind']=='NATIVE_ROUTE_UNION'};assert set(summary['not_run_case_ids'])==nativeids and not nativeids&set(fresh);assert {k:dict(v) for k,v in freshcounts.items()}==summary['counts_by_kind_sample']['KNOWN_BLIND_BASE'] and freshcounts['18']['POSSIBLE']==8 and freshcounts['42']['POSSIBLE']==8 and freshcounts['18']['POSSIBLE']<12
# Exact-predicate inherited evidence is inspected only after fresh freeze.
oldnative=load('results/E629/v1/positive_proofs_AUDIT_DERIVED.json');oldcontrol=load('results/E628/v1/audited_control_answers.json');old42=load('results/E632/v1/positive_proofs_AUDIT_DERIVED.json')
for cid,c in bycase.items():
    mid=c['model_id']
    if c['sample_groups']==42:
        for e in old42[mid]:add(cid,e['ordinary_certificate'],dict(kind='INHERITED_EXACT_E632',proof_id=e['proof_id']))
    elif c['kind']=='NATIVE_ROUTE_UNION':
        for e in oldnative[mid]:add(cid,e['ordinary_certificate'],dict(kind='INHERITED_EXACT_E629',proof_id=e['proof_id']))
    elif oldcontrol[mid]['fresh_certificate']:add(cid,oldcontrol[mid]['fresh_certificate'],dict(kind='INHERITED_EXACT_E628',model_id=mid))
pre=copy.deepcopy(proofs);dump(out/'positive_proofs_before_prefix_implications.json',pre);implications=[]
for cid,c in bycase.items():
    if c['sample_groups']!=42:continue
    weak='S18_'+c['model_id'].removesuffix('_42');a=bycase[weak]['spec'];b=c['spec'];assert a==dict(b,observed_option_groups=b['observed_option_groups'][:18])
    for e in pre[cid]:
        target=add(weak,e['ordinary_certificate'],dict(kind='LITERAL_STRONGER42_TO_WEAKER18',source_case_id=cid,source_proof_id=e['proof_id']),formal_source=e['formal_certificate']);implications.append(dict(rule='LITERAL_POSITIVE_GROUP_PREFIX',source_case_id=cid,target_case_id=weak,source_proof_id=e['proof_id'],target_proof_id=target['proof_id'],not_a_fresh_search_result=True))
best={};counts={};formalcounts={};oldmembers={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};members={}
for cid,c in bycase.items():
    ordinary='POSSIBLE' if proofs[cid] else 'UNKNOWN_CENSORED';formal='POSSIBLE' if any(e['formal_certificate'] for e in proofs[cid]) else 'UNKNOWN_CENSORED';kind=c['kind'];sample=str(c['sample_groups']);counts.setdefault(kind,{}).setdefault(sample,collections.Counter())[ordinary]+=1;formalcounts.setdefault(kind,{}).setdefault(sample,collections.Counter())[formal]+=1;best[cid]=dict(model_id=c['model_id'],kind=kind,sample_groups=c['sample_groups'],fresh_status=fresh.get(cid,'NOT_RUN'),ordinary_status=ordinary,formal_UD_status=formal,proof_ids=[e['proof_id'] for e in proofs[cid]])
    if kind=='NATIVE_ROUTE_UNION':
        for oldmid in c['old_model_ids']:
            os=oldmembers[oldmid];s=c['spec'];assert all(os[k]==s[k] for k in s if k!='observed_option_groups');member=dict(os,observed_option_groups=os['observed_option_groups']+(s['observed_option_groups'][18:] if c['sample_groups']==42 else []));assert len(member['observed_option_groups'])==c['sample_groups'];supported=[e for e in proofs[cid] if fits(dict(e['ordinary_certificate']['bindings']),member)];memberid='S'+sample+'_'+oldmid.removesuffix('_18')+'_'+sample;members[memberid]=dict(union_case_id=cid,old_member_model_id=oldmid,ordinary_status='POSSIBLE' if supported else 'UNKNOWN_CENSORED',formal_UD_status='POSSIBLE' if any(e['formal_certificate'] for e in supported) else 'UNKNOWN_CENSORED',proof_ids=[e['proof_id'] for e in supported])
        for e in proofs[cid]:assert any(e['proof_id'] in m['proof_ids'] for m in members.values() if m['union_case_id']==cid)
assert len(best)==64 and len(members)==512 and 'Ran 24 tests' in (inputroot/'fixtures.stderr.txt').read_text(encoding='utf8') and time.monotonic()-start<1200
dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'best_matrix_answers_AUDIT_DERIVED.json',best);dump(out/'native_member_projections_AUDIT_DERIVED.json',members);dump(out/'prefix_implications_AUDIT_DERIVED.json',implications);dump(out/'constructor_profile_AUDIT_DERIVED.json',profile)
dump(out/'independent_fast_matrix_audit.json',dict(status='pass_fast_constructor_control_gate_and_exact_prefix_evidence',P1=True,P2=True,P3=True,P4=True,P5=True,original_cases=64,classes=32,searched_control_cases=32,searched_classes=16,native_cases_not_run=32,fixtures=24,prefix_projection_fixtures=6,formal_prefix_retains_actual_full_key=True,fresh_control_counts={k:dict(v) for k,v in freshcounts.items()},best_ordinary_counts={k:{s:dict(v) for s,v in by.items()} for k,by in counts.items()},best_formal_counts={k:{s:dict(v) for s,v in by.items()} for k,by in formalcounts.items()},all_searched_formulas_compiled=all(p['compilation_complete'] for p in profile),native_negative_core_checks=0,positive_prefix_implications=len(implications),negative_prefix_implications=0,reused_unchanged_input_pack_from_successful_E634_audit=True,no_new_native_result=True,no_boolean_engine_or_capacity_adapter_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_FAST_CONTROL_GATE_STOP',native_not_run=32,positive_prefix_implications=len(implications)))
