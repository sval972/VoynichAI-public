"""Independent literals, source-pattern classes and constructive key implications.

No search engine, capacity adapter, producer or symbolic compiler is imported.
Prior source inspection begins only after all fresh outputs are frozen.
"""
from pathlib import Path
import sys,gzip,json,math,time,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
start=time.monotonic()
for n in ['preregistration','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E623_'+n+'.json')['bindings'])
for tag in ['E623_BLIND_UNION_PREPARATION','E623_FRESH_CUSTOM','E623_FRESH_SYMBOLIC_ORDINARY','E623_FRESH_SYMBOLIC_FORMAL_UD']:check_guard(tag)
p=load('data/metadata/E623_preregistration.json');out=Path('results/E623/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
models={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json')};questions=read('results/E622/v1/NATIVE/questions.jsonl.gz');byq={q['question_id']:q for q in questions};prepared=read(out/'prepared_cases.jsonl.gz');pc={c['question_id']:c for c in prepared};assert len(models)==len(questions)==len(prepared)==32
def domain(s):return sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
def signature(s):
    ids={};patterns=[]
    for g in s['observed_option_groups']:
        for raw in g:
            row=[]
            for a in raw:
                if a not in ids:ids[a]=len(ids)
                row.append(ids[a])
            patterns.append(row)
    flat=dict(plaintext_words=s['plaintext_words'],unit_inventory=s['unit_inventory'],max_codeword_length=s['max_codeword_length'],raw_pattern=patterns,both_original_and_auxiliary_capacity_must_be_sufficient=True);payload=dict(flat_positive_pattern_payload=flat,option_group_sizes=list(map(len,s['observed_option_groups'])),query_units_and_patterns=[],positive_disjunction_capacity_only=True);return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest(),payload,ids
udcache={}
def ud(key):
    vals=tuple(sorted(key.values()))
    if not vals:return True
    if vals not in udcache:
        a=remainder_decision(list(vals));b=product_decide(list(vals));assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable']==b['uniquely_decodable'];udcache[vals]=a['uniquely_decodable']
    return udcache[vals]
def cert_from_key(key,s):
    assert len(key)==len(set(key.values())) and set(key)<=set(s['unit_inventory']) and all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items());words=sorted(set(map(tuple,s['plaintext_words'])));enc={}
    for i,w in enumerate(words):
        if set(w)<=set(key):enc.setdefault(''.join(key[u] for u in w),[]).append(i)
    certain=[[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda r:(len(r),r))) for i in enc.get(raw,[])] for g in s['observed_option_groups']];assert all(certain);unused=[u for u in s['unit_inventory'] if u not in key];return dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=unused,full_completion_count=math.perm(domain(s)-len(key),len(unused)),certain_option_lexical_witness_indices=certain,one_partial_existence_witness_not_reading_domains=True)
def literal(w,s,formal=False):
    key=dict(w['bindings']);assert len(key)==len(w['bindings']);expected=cert_from_key(key,s)
    for k in ['unassigned_units','full_completion_count','certain_option_lexical_witness_indices']:assert w[k]==expected[k]
    if formal:
        full=dict(w['one_full_formal_UD_key']);fresh=sorted(set(s['atom_alphabet'])-{a for g in s['observed_option_groups'] for raw in g for a in raw});assert len(full)==len(w['one_full_formal_UD_key'])==len(set(full.values()))==len(s['unit_inventory']) and set(full)==set(s['unit_inventory']) and all(full[u]==v for u,v in key.items()) and all(full[u] in fresh for u in w['unassigned_units']);assert ud(key) and ud(full) and w['fresh_singleton_UD_completion_lower_bound']==math.perm(len(fresh),len(w['unassigned_units'])) and w['full_completion_count_is_unrestricted_positive_not_UD_count']
    return key
classes={}
for q,c in zip(questions,prepared):
    s=models[q['model_id']]['spec'];assert q['positive_queries']==[] and c['question_id']==q['question_id'] and c['model_id']==q['model_id'] and c['kind']==q['kind'];sig,payload,ids=signature(s);assert sig==c['signature'] and c['original_domain']==domain(s)>=len(s['unit_inventory']);alphabet=[a for a in s['atom_alphabet'] if a in ids]
    for a in s['atom_alphabet']:
        if alphabet and domain(dict(s,atom_alphabet=alphabet))>=len(s['unit_inventory']):break
        if a not in ids:alphabet.append(a)
    assert c['auxiliary_alphabet']==alphabet and c['auxiliary_domain']==domain(dict(s,atom_alphabet=alphabet)) and c['custom_scope_supported']==(c['auxiliary_domain']<=4096);classes.setdefault(sig,dict(representative_question_id=q['question_id'],members=[],payload=payload))['members'].append(q['question_id'])
assert classes==load(out/'ordinary_classes.json');fresh={name:{} for name in ['CUSTOM','SYMBOLIC_ORDINARY','SYMBOLIC_FORMAL_UD']};freshcounts={};candidates={q['question_id']:{} for q in questions};sources_hashed={}
def ref(path,kind,qid):
    if path not in sources_hashed:sources_hashed[path]=sha(path)
    return dict(source_kind=kind,source_path=path,source_sha256=sources_hashed[path],source_question_id=qid)
def add(qid,key,reference):
    sig=tuple(sorted(key.items()));v=candidates[qid].setdefault(sig,dict(bindings=[list(p) for p in sig],source_refs=[]));assert reference not in v['source_refs'];v['source_refs'].append(reference)
cs=load(out/'CUSTOM/summary.json');assert not cs['halt'];ccounts=collections.Counter()
for path,(sig,g) in zip(cs['decision_paths'],classes.items()):
    row=load(path);assert row['signature']==sig and row['source_question_id']==g['representative_question_id'];q=byq[row['source_question_id']];s=models[q['model_id']]['spec'];c=pc[q['question_id']];r=row['auxiliary_result'];st=r['status'];sourcekey=None
    if st=='POSSIBLE':
        aux=dict(s,atom_alphabet=c['auxiliary_alphabet']);a=literal(r['witness'],aux);sourcekey=literal(row['original_certificate'],s);assert sourcekey==a
    elif st=='IMPOSSIBLE':assert r['negative_certificate'] and r['stop_reason'] is None and c['auxiliary_domain']<=4096
    elif st=='UNSUPPORTED_SCOPE':assert c['auxiliary_domain']>4096
    else:assert st=='UNKNOWN_CENSORED' and r['stop_reason']
    assert [v['question_id'] for v in row['projections']]==g['members'];sourceids=signature(s)[2]
    for v in row['projections']:
        qid=v['question_id'];tq=byq[qid];ts=models[tq['model_id']]['spec'];assert v['model_id']==tq['model_id'] and v['status']==st and qid not in fresh['CUSTOM'];fresh['CUSTOM'][qid]=st;ccounts[st]+=1
        if st=='POSSIBLE':
            key=literal(v['witness'],ts);reverse={i:a for a,i in signature(ts)[2].items()};assert key=={u:''.join(reverse[sourceids[a]] for a in value) for u,value in sourcekey.items()};add(qid,key,ref(path,'FRESH_CUSTOM',qid))
        else:assert v['witness'] is None
assert len(cs['decision_paths'])==cs['processed_classes'] and sum(ccounts.values())==cs['processed_questions'] and dict(ccounts)==cs['counts'];freshcounts['CUSTOM']=dict(ccounts)
for name in ['SYMBOLIC_ORDINARY','SYMBOLIC_FORMAL_UD']:
    summary=load(out/name/'summary.json');assert not summary['halt'];counts=collections.Counter()
    for path,q in zip(summary['decision_paths'],questions):
        row=load(path);assert row['question_id']==q['question_id'] and row['model_id']==q['model_id'];s=models[q['model_id']]['spec'];r=row['result'];st=r['status'];fresh[name][q['question_id']]=st;counts[st]+=1
        if st=='POSSIBLE':add(q['question_id'],literal(r['witness'],s,name=='SYMBOLIC_FORMAL_UD'),ref(path,'FRESH_'+name,q['question_id']))
        elif st=='IMPOSSIBLE':assert r['negative_certificate'] and r.get('reason_unknown') is None
        else:assert st in ['UNKNOWN_CENSORED','UNSUPPORTED_SCOPE']
    assert len(summary['decision_paths'])==summary['processed_questions'] and dict(counts)==summary['counts'];freshcounts[name]=dict(counts)
# Delayed prior evidence: only empty-query, previously discovered blind keys.
oldmodels={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};oldqs={q['question_id']:q for q in read('results/E610/v1/questions.jsonl.gz')};oldanswers=load('results/E611/v1/best_answers_AUDIT_DERIVED.json');old_to_new={mid:q['question_id'] for q in questions for mid in models[q['model_id']]['old_model_ids']};prior_native_refs=0;prior_control_refs=0
for oqid,answer in oldanswers.items():
    oq=oldqs[oqid]
    if oq['positive_queries'] or oq['model_id'] not in old_to_new:continue
    qid=old_to_new[oq['model_id']];m=models[byq[qid]['model_id']];s=m['spec'];old=oldmodels[oq['model_id']]
    for family,field in [('ORDINARY','ordinary'),('FORMAL_UD','formal_UD')]:
        a=answer[field]
        if a['status']!='POSSIBLE':continue
        key=literal(a['witness'],old,family=='FORMAL_UD');cert_from_key(key,s);reference=ref('results/E611/v1/best_answers_AUDIT_DERIVED.json','PRIOR_BLIND_E611_'+family,oqid);add(qid,key,reference);prior_native_refs+=m['kind']=='NATIVE_ROUTE_UNION';prior_control_refs+=m['kind']=='KNOWN_BLIND_BASE'
assert prior_native_refs==8
old_member={mid:{'ORDINARY':dict(status='UNKNOWN_CENSORED',proof_refs=[]),'FORMAL_UD':dict(status='UNKNOWN_CENSORED',proof_refs=[])} for m in models.values() if m['kind']=='NATIVE_ROUTE_UNION' for mid in m['old_model_ids']};best={};proofs={};bestcounts={f:collections.Counter() for f in ['ORDINARY','FORMAL_UD']};bykind={};paired_ord_neg=0;constructed_questions=0
for q in questions:
    qid=q['question_id'];m=models[q['model_id']];s=m['spec'];o=[fresh[n].get(qid,'NOT_RUN') for n in ['CUSTOM','SYMBOLIC_ORDINARY']];u=fresh['SYMBOLIC_FORMAL_UD'].get(qid,'NOT_RUN');assert not {'POSSIBLE','IMPOSSIBLE'}<=set(o);paired_ord_neg+=o==['IMPOSSIBLE','IMPOSSIBLE'];entries=[];hasformal=False;freshset=sorted(set(s['atom_alphabet'])-{a for g in s['observed_option_groups'] for raw in g for a in raw})
    for keytuple,v in candidates[qid].items():
        key=dict(keytuple);w=cert_from_key(key,s);fw=None;unused=w['unassigned_units'];assert not set(''.join(key.values()))&set(freshset)
        if ud(key) and len(freshset)>=len(unused):
            full=dict(key);full.update(zip(unused,freshset));fw=dict(w,formal_UD_partial_key=True,one_full_formal_UD_key=[[u,full[u]] for u in sorted(full)],fresh_singleton_UD_completion_lower_bound=math.perm(len(freshset),len(unused)),full_completion_count_is_unrestricted_positive_not_UD_count=True,not_all_formal_UD_completions=True);literal(fw,s,True);hasformal=True
        entries.append(dict(proof_id=qid+'_P'+str(len(entries)).zfill(3),ordinary_certificate=w,formal_certificate=fw,source_refs=v['source_refs']))
    assert not ('IMPOSSIBLE' in o and entries) and not (u=='IMPOSSIBLE' and hasformal) and not ('IMPOSSIBLE' in o and u=='POSSIBLE');ost='IMPOSSIBLE' if 'IMPOSSIBLE' in o else 'POSSIBLE' if entries else 'UNKNOWN_CENSORED';ust='IMPOSSIBLE' if ost=='IMPOSSIBLE' or u=='IMPOSSIBLE' else 'POSSIBLE' if hasformal else 'UNKNOWN_CENSORED';assert u!='POSSIBLE' or hasformal;constructed_questions+=hasformal and u!='POSSIBLE';best[qid]=dict(model_id=q['model_id'],ordinary_status=ost,formal_UD_status=ust,fresh_custom=o[0],fresh_symbolic_ordinary=o[1],fresh_symbolic_formal_UD=u,proof_ids=[e['proof_id'] for e in entries]);proofs[qid]=entries
    for family,st in [('ORDINARY',ost),('FORMAL_UD',ust)]:bestcounts[family][st]+=1;bykind.setdefault(m['kind'],{f:collections.Counter() for f in bestcounts})[family][st]+=1
    if m['kind']=='KNOWN_BLIND_BASE':assert ost!='IMPOSSIBLE' and ust!='IMPOSSIBLE'
    else:
        for mid in m['old_model_ids']:
            old=oldmodels[mid]
            if ost=='IMPOSSIBLE':old_member[mid]['ORDINARY']=dict(status='IMPOSSIBLE',proof_refs=[qid+'_ORDINARY_UNION_NEGATIVE'])
            if ust=='IMPOSSIBLE':old_member[mid]['FORMAL_UD']=dict(status='IMPOSSIBLE',proof_refs=[qid+'_FORMAL_UNION_NEGATIVE'])
            for entry in entries:
                key=dict(entry['ordinary_certificate']['bindings']);encoded={''.join(key[u] for u in w) for w in old['plaintext_words'] if set(w)<=set(key)}
                if all(set(g)&encoded for g in old['observed_option_groups']):
                    assert old_member[mid]['ORDINARY']['status']!='IMPOSSIBLE';old_member[mid]['ORDINARY']['status']='POSSIBLE';old_member[mid]['ORDINARY']['proof_refs'].append(entry['proof_id'])
                    if entry['formal_certificate']:
                        assert old_member[mid]['FORMAL_UD']['status']!='IMPOSSIBLE';old_member[mid]['FORMAL_UD']['status']='POSSIBLE';old_member[mid]['FORMAL_UD']['proof_refs'].append(entry['proof_id'])
        for entry in entries:assert any(entry['proof_id'] in old_member[mid]['ORDINARY']['proof_refs'] for mid in m['old_model_ids'])
teacher={t['model_id']:t for t in load('results/E610/v1/control_truth_AUDIT_ONLY.json')}
for m in models.values():
    if m['kind']=='KNOWN_BLIND_BASE':cert_from_key(dict(teacher[m['old_model_ids'][0]]['actual_key']),m['spec'])
assert len(old_member)==256 and len(best)==32 and 'Ran 40 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert time.monotonic()-start<p['audit_seconds'];dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'best_union_answers_AUDIT_DERIVED.json',best);dump(out/'old_member_projections_AUDIT_DERIVED.json',old_member);dump(out/'inherited_source_bindings_AUDIT_DERIVED.json',sources_hashed);projected_counts={f:dict(collections.Counter(v[f]['status'] for v in old_member.values())) for f in bestcounts};dump(out/'independent_blind_union_audit.json',dict(status='pass_blind_union_literals_classes_constructive_and_inherited_evidence',P1=True,P2=True,P3=True,P4=True,P5=True,questions=32,fixtures=40,ordinary_classes=len(classes),fresh_method_counts=freshcounts,best_family_counts={f:dict(v) for f,v in bestcounts.items()},best_counts_by_kind={k:{f:dict(v) for f,v in d.items()} for k,d in bykind.items()},paired_ordinary_negative_questions=paired_ord_neg,constructive_or_inherited_formal_positive_questions_beyond_fresh=constructed_questions,inherited_native_blind_positive_refs=prior_native_refs,inherited_control_blind_positive_refs=prior_control_refs,old_native_member_counts=projected_counts,all_old_native_positive_refs_contained=True,no_known_control_rejected=True,no_source_keys_supplied_to_fresh_search=True,no_search_adapter_compiler_or_producer_import=True,all_phases_processed_all_questions=all(len(v)==32 for v in fresh.values()),seconds=time.monotonic()-start));print(load(out/'independent_blind_union_audit.json'))
