"""Audit actual no-conflict outcome; never reinterpret missing certificates."""
from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,formal_extension,fits
from tools.E635_prefix_full_key_v2 import retain_formal_full_key
start=time.monotonic()
for n in ['preregistration','proposal_output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E636_'+n+'.json')['bindings'])
check_guard('E636_NATIVE_CONFLICT_PROPOSALS');out=Path('results/E636/v1/VERIFICATION');out.mkdir(exist_ok=False);summary=load('results/E636/v1/PROPOSALS/summary.json');assert summary['status']=='COMPLETE_PROPOSAL_PHASE' and summary['processed_classes']==16 and summary['proposal_class_counts'].get('IMPOSSIBLE',0)==0
cases=read('results/E634/v1/cases_without_answers.jsonl.gz');allcases={c['case_id']:c for c in cases};native={k:c for k,c in allcases.items() if c['kind']=='NATIVE_ROUTE_UNION'};classes={c['class_id']:c for c in read('results/E634/v1/classes_without_answers.jsonl.gz') if c['kind']=='NATIVE_ROUTE_UNION'};assert len(native)==32 and len(classes)==16
def ids(s):
    result={}
    for g in s['observed_option_groups']:
        for raw in g:
            for a in raw:
                if a not in result:result[a]=len(result)
    return result
proofs={cid:[] for cid in native};fresh={};classcounts=collections.Counter();casecounts=collections.Counter();profiles=[]
def add(cid,w,ref,source_full='OBSERVED_KEY'):
    s=native[cid]['spec'];key=dict(w['bindings']);assert len(key)==len(w['bindings']);cert=certificate(key,s)
    if 'full_completion_count' in w:assert cert['full_completion_count']==w['full_completion_count']
    if source_full=='OBSERVED_KEY':
        observed=set(ids(s));assert set(''.join(key.values()))<=observed;formal=formal_extension(key,s)
    else:formal=retain_formal_full_key(key,s,source_full)
    old=next((e for e in proofs[cid] if e['ordinary_certificate']['bindings']==cert['bindings']),None)
    if old:
        old['source_refs'].append(ref)
        if old['formal_certificate'] is None and formal is not None:old['formal_certificate']=formal
        return old
    e=dict(proof_id=cid+'_P'+str(len(proofs[cid])).zfill(3),ordinary_certificate=cert,formal_certificate=formal,source_refs=[ref]);proofs[cid].append(e);return e
for path,cl in zip(summary['decision_paths'],classes.values()):
    d=load(path);r=d['proposal'];assert d['class_id']==cl['class_id'] and d['members']==cl['members'] and d['representative_case_id']==cl['representative_case_id'] and d['no_old_or_teacher_search_seed'] and d['not_a_verified_negative'];assert r['status'] in ['POSSIBLE','UNKNOWN_CENSORED','UNSUPPORTED_SCOPE'] and r['negative_core_group_indices'] is None;classcounts[r['status']]+=1;profiles.append(dict(class_id=cl['class_id'],groups=cl['sample_groups'],status=r['status'],reason=r['reason'],compile_seconds=r['compile_seconds'],check_seconds=r['check_seconds']))
    key=None
    if r['status']=='POSSIBLE':
        w=r['witness'];key=dict(w['bindings']);cert=certificate(key,cl['spec']);assert cert['full_completion_count']==w['full_completion_count'] and len(w['chosen_input_row_indices'])==cl['sample_groups']
        for g,i in zip(cl['groups'],w['chosen_input_row_indices']):assert all(key[u]==v for u,v in g[i])
    else:assert r['witness'] is None and r['stop_reason']
    for cid in cl['members']:
        c=native[cid];fresh[cid]=r['status'];casecounts[r['status']]+=1
        if key is not None:
            a=ids(cl['spec']);b=ids(c['spec']);reverse={j:ch for ch,j in b.items()};rename={ch:reverse[j] for ch,j in a.items()};mapped={u:''.join(rename[ch] for ch in value) for u,value in key.items()};D=sum(len(c['spec']['atom_alphabet'])**n for n in range(1,c['spec']['max_codeword_length']+1));add(cid,dict(bindings=[[u,mapped[u]] for u in sorted(mapped)]),dict(kind='SECONDARY_VERIFIED_PROPOSER_SAT',class_id=cl['class_id'],ordinary_not_translation=True))
    assert time.monotonic()-start<1200
assert dict(classcounts)==summary['proposal_class_counts'] and dict(casecounts)==summary['proposal_case_counts'] and len(fresh)==32
prior=load('results/E635/v1/MATRIX/AUDIT_V2/positive_proofs_AUDIT_DERIVED.json')
for cid in native:
    for e in prior[cid]:add(cid,e['ordinary_certificate'],dict(kind='INHERITED_EXACT_E635',proof_id=e['proof_id']),source_full=e['formal_certificate'])
pre={cid:list(entries) for cid,entries in proofs.items()};implications=[]
for cid,c in native.items():
    if c['sample_groups']!=42:continue
    weak='S18_'+c['model_id'].removesuffix('_42');assert native[weak]['spec']==dict(c['spec'],observed_option_groups=c['spec']['observed_option_groups'][:18])
    for e in pre[cid]:
        target=add(weak,e['ordinary_certificate'],dict(kind='LITERAL_POSITIVE42_TO18',source_case_id=cid,source_proof_id=e['proof_id']),source_full=e['formal_certificate']);implications.append(dict(source_case_id=cid,target_case_id=weak,source_proof_id=e['proof_id'],target_proof_id=target['proof_id']))
best={};counts={};formals={};oldmembers={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};members={}
for cid,c in native.items():
    ordinary='POSSIBLE' if proofs[cid] else 'UNKNOWN_CENSORED';formal='POSSIBLE' if any(e['formal_certificate'] for e in proofs[cid]) else 'UNKNOWN_CENSORED';sample=str(c['sample_groups']);counts.setdefault(sample,collections.Counter())[ordinary]+=1;formals.setdefault(sample,collections.Counter())[formal]+=1;best[cid]=dict(model_id=c['model_id'],sample_groups=c['sample_groups'],fresh_proposal_status=fresh[cid],ordinary_status=ordinary,formal_UD_status=formal,proof_ids=[e['proof_id'] for e in proofs[cid]])
    for oldmid in c['old_model_ids']:
        os=oldmembers[oldmid];s=c['spec'];assert all(os[k]==s[k] for k in s if k!='observed_option_groups');member=dict(os,observed_option_groups=os['observed_option_groups']+(s['observed_option_groups'][18:] if c['sample_groups']==42 else []));assert len(member['observed_option_groups'])==c['sample_groups'];supported=[e for e in proofs[cid] if fits(dict(e['ordinary_certificate']['bindings']),member)];memberid='S'+sample+'_'+oldmid.removesuffix('_18')+'_'+sample;members[memberid]=dict(union_case_id=cid,old_member_model_id=oldmid,ordinary_status='POSSIBLE' if supported else 'UNKNOWN_CENSORED',formal_UD_status='POSSIBLE' if any(e['formal_certificate'] for e in supported) else 'UNKNOWN_CENSORED',proof_ids=[e['proof_id'] for e in supported])
    for e in proofs[cid]:assert any(e['proof_id'] in m['proof_ids'] for m in members.values() if m['union_case_id']==cid)
assert len(best)==32 and len(members)==512 and 'Ran 49 tests' in Path('results/E636/v1/PROPOSALS/fixtures.txt').read_text(encoding='utf8') and time.monotonic()-start<1200
dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'best_native_answers_AUDIT_DERIVED.json',best);dump(out/'member_projections_AUDIT_DERIVED.json',members);dump(out/'prefix_implications_AUDIT_DERIVED.json',implications);dump(out/'proposal_resource_profile.json',profiles);dump(out/'independent_no_core_probe_audit.json',dict(status='pass_preserved_no_conflict_outcome_and_secondary_literal_certificates',P1=True,P2=True,P3=True,P4=True,P5=True,primary_prediction_P1='FAIL_NO_CERTIFICATE_WITHIN_RESOURCES',matched_control_prediction_P2='NOT_APPLICABLE_NO_PROPOSED_CORE',old_positive_compatibility_P3='PASS',classes=16,original_cases=32,fixtures=49,proposal_class_counts=dict(classcounts),proposal_case_counts=dict(casecounts),proposed_conflicts=0,independently_confirmed_conflicts=0,matched_control_trials=0,teacher_files_parsed=False,secondary_fresh_positive_cases=casecounts['POSSIBLE'],best_ordinary_counts_by_sample={s:dict(v) for s,v in counts.items()},best_formal_counts_by_sample={s:dict(v) for s,v in formals.items()},member_ordinary_counts_by_sample={str(sample):dict(collections.Counter(v['ordinary_status'] for k,v in members.items() if k.startswith('S'+str(sample)+'_'))) for sample in [18,42]},member_formal_counts_by_sample={str(sample):dict(collections.Counter(v['formal_UD_status'] for k,v in members.items() if k.startswith('S'+str(sample)+'_'))) for sample in [18,42]},no_model_or_language_excluded=True,no_boolean_engine_or_capacity_adapter_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_NO_CONFLICT_CERTIFICATES',ordinary={s:dict(v) for s,v in counts.items()},formal={s:dict(v) for s,v in formals.items()}))
