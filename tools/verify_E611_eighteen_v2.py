"""Independent E611 evidence, literals, pattern and family audit; no search imports."""
from pathlib import Path
import sys,gzip,json,math,time,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
start=time.monotonic()
for name in ['preregistration','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E611_'+name+'.json')['bindings'])
for tag in ['E611_EIGHTEEN_INPUT_PREPARATION_V2','E611_EIGHTEEN_ORDINARY','E611_EIGHTEEN_FORMAL_UD']:check_guard(tag)
out=Path('results/E611/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
def domain(s):return sum(len(s['atom_alphabet'])**i for i in range(1,s['max_codeword_length']+1))
def fresh(s):return sorted(set(s['atom_alphabet'])-{c for g in s['observed_option_groups'] for raw in g for c in raw})
def ud(k):
    if not k:return True
    a=remainder_decision(list(k.values()));b=product_decide(list(k.values()));assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable']==b['uniquely_decodable'];return a['uniquely_decodable']
def support(k,s,qs):
    words=sorted(set(map(tuple,s['plaintext_words'])));encoded={}
    for i,w in enumerate(words):
        if set(w)<=set(k):encoded.setdefault(''.join(k[u] for u in w),[]).append(i)
    hits=[[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda r:(len(r),r))) for i in encoded.get(raw,[])] for g in s['observed_option_groups']]
    good=all(hits) and all(set(w)<=set(k) and ''.join(k[u] for u in w)==raw for w,raw in qs)
    return good,hits,words
def key_valid(k,s):return set(k)<=set(s['unit_inventory']) and len(k)==len(set(k.values())) and all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in k.items())
def literal(w,s,qs,family):
    k=dict(w['bindings']);assert len(k)==len(w['bindings']) and key_valid(k,s);good,hits,words=support(k,s,qs);assert good and hits==w['certain_option_lexical_witness_indices'];unused=[u for u in s['unit_inventory'] if u not in k];assert w['unassigned_units']==unused and w['full_completion_count']==math.perm(domain(s)-len(k),len(unused))>0
    if family=='FORMAL_UD':
        full=dict(w['one_full_formal_UD_key']);assert set(full)==set(s['unit_inventory']) and len(full)==len(w['one_full_formal_UD_key']) and key_valid(full,s) and all(full[u]==v for u,v in k.items()) and all(full[u] in fresh(s) for u in unused);assert ud(k) and ud(full);assert w['fresh_singleton_UD_completion_lower_bound']==math.perm(len(fresh(s)),len(unused)) and w['full_completion_count_is_unrestricted_positive_not_UD_count']
    return k
def signature(s,qs):
    ids={};patterns=[]
    for g in s['observed_option_groups']:
        for raw in g:
            row=[]
            for c in raw:
                if c not in ids:ids[c]=len(ids)
                row.append(ids[c])
            patterns.append(row)
    flat=dict(plaintext_words=s['plaintext_words'],unit_inventory=s['unit_inventory'],max_codeword_length=s['max_codeword_length'],raw_pattern=patterns,both_original_and_auxiliary_capacity_must_be_sufficient=True);p=dict(flat_positive_pattern_payload=flat,option_group_sizes=list(map(len,s['observed_option_groups'])),query_units_and_patterns=[[w,[ids[c] for c in raw]] for w,raw in qs],positive_disjunction_capacity_only=True);return hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest(),p,ids
models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};questions=read('results/E610/v1/questions.jsonl.gz');byq={q['question_id']:q for q in questions};oldmodels={m['model_id']:m['spec'] for m in load('results/E605/v1/models.json')};oldqs={q['question_id']:q for q in read('results/E605/v1/questions.jsonl.gz')};ordinary={c['question_id']:c for c in read('results/E614/v1/cases.jsonl.gz')};oldformal={load(p)['question_id']:load(p)['result'] for p in load('results/E608/v1/UD/summary.json')['decision_paths']};oldderived=load('results/E614/v1/best_formal_question_evidence_AUDIT_DERIVED.json');prepared=read(out/'prepared_cases.jsonl.gz');pc={c['question_id']:c for c in prepared};classes={};derived_counts={f:collections.Counter() for f in ['ORDINARY','FORMAL_UD']}
assert len(models)==272 and len(questions)==len(prepared)==512
for q,c in zip(questions,prepared):
    qid=q['question_id'];oldqid=q['origin_E605_question_id'];s=models[q['model_id']];old=oldmodels[q['original_model_id']];oq=oldqs[oldqid];assert c['question_id']==qid and c['model_id']==q['model_id'] and c['old_question_id']==oldqid and oq['model_id']==q['original_model_id'];assert all(s[k]==old[k] for k in s if k!='observed_option_groups') and len(s['observed_option_groups'])==18 and s['observed_option_groups'][:12]==old['observed_option_groups'];assert {(tuple(w),r) for w,r in oq['positive_queries']}<={(tuple(w),r) for w,r in q['positive_queries']};assert len(fresh(s))>=len(s['unit_inventory'])
    ev=ordinary[oldqid];expected=[]
    if ev['negative_refs']:expected.append(dict(family='ORDINARY',premise_id=oldqid+'_ORD_NEG',source_refs=ev['negative_refs']))
    fr=oldformal[oldqid];ref=dict(source_path='results/E608/v1/UD/decisions/'+oldqid+'.json',source_id=oldqid,status=fr['status'])
    if fr['status']=='IMPOSSIBLE':expected.append(dict(family='FORMAL_UD',premise_id=oldqid+'_UD_NEG',source_refs=[ref]))
    for i,v in enumerate(ev['positive_variants']):expected.append(dict(family='ORDINARY',premise_id=oldqid+'_ORD_KEY_'+str(i),bindings=v['bindings'],source_refs=v['source_refs']))
    if fr['status']=='POSSIBLE':expected.append(dict(family='FORMAL_UD',premise_id=oldqid+'_UD_FRESH_KEY',bindings=fr['witness']['bindings'],source_refs=[ref]))
    dw=oldderived[oldqid]['positive_certificate']
    if dw:expected.append(dict(family='FORMAL_UD',premise_id=oldqid+'_UD_DERIVED_KEY',bindings=dw['bindings'],source_refs=[dict(source_path='results/E614/v1/best_formal_question_evidence_AUDIT_DERIVED.json',source_id=oldqid,status='POSSIBLE')]))
    for family,row in c['families'].items():
        assert [a['premise'] for a in row['attempts']]==expected;statuses=[]
        for a in row['attempts']:
            premise=a['premise'];r=a['result'];assert r['premise_id']==premise['premise_id'] and r['premise_family']==premise['family'] and r['target_family']==family and r['no_fresh_solver_call'];positive='bindings' in premise
            if not positive:est='NEEDS_SEARCH' if premise['family']=='FORMAL_UD' and family=='ORDINARY' else 'IMPOSSIBLE'
            else:
                k=dict(premise['bindings']);assert len(k)==len(premise['bindings']) and key_valid(k,old) and support(k,old,oq['positive_queries'])[0]
                if premise['family']=='FORMAL_UD':assert ud(k)
                good,hits,words=support(k,s,q['positive_queries']);est='NEEDS_SEARCH'
                if good:
                    needed={u for hit in hits for u in words[hit[0][1]]}|{u for w,raw in q['positive_queries'] for u in w};pk={u:k[u] for u in needed}
                    if family=='ORDINARY' or (ud(pk) and len(fresh(s))>=len(s['unit_inventory'])-len(pk)):est='POSSIBLE'
            assert r['status']==est
            if est=='POSSIBLE':kk=literal(r['witness'],s,q['positive_queries'],family);assert all(dict(premise['bindings'])[u]==v for u,v in kk.items())
            else:assert r['witness'] is None
            statuses.append(est)
        assert not {'POSSIBLE','IMPOSSIBLE'}<=set(statuses);est='POSSIBLE' if 'POSSIBLE' in statuses else 'IMPOSSIBLE' if 'IMPOSSIBLE' in statuses else 'NEEDS_SEARCH';assert row['status']==est;derived_counts[family][est]+=1
        if est=='POSSIBLE':literal(row['witness'],s,q['positive_queries'],family)
    sig,payload,ids=signature(s,q['positive_queries']);assert c['ordinary_signature']==sig and c['original_domain']==domain(s)>=len(s['unit_inventory']);alphabet=[a for a in s['atom_alphabet'] if a in ids]
    for a in s['atom_alphabet']:
        if alphabet and domain(dict(s,atom_alphabet=alphabet))>=len(s['unit_inventory']):break
        if a not in ids:alphabet.append(a)
    assert alphabet==c['auxiliary_alphabet'] and c['auxiliary_domain']==domain(dict(s,atom_alphabet=alphabet))<=4096;classes.setdefault(sig,dict(representative_question_id=qid,members=[],payload=payload))['members'].append(qid)
for g in classes.values():g['proof_source_question_id']=next((qid for qid in g['members'] if pc[qid]['families']['ORDINARY']['status'] in ['POSSIBLE','IMPOSSIBLE']),None)
assert classes==load(out/'ordinary_classes.json');prep=load(out/'preparation_summary.json');assert prep['derived_counts']=={f:dict(v) for f,v in derived_counts.items()};assert 'Ran '+str(prep['fixtures'])+' tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
answers={f:{} for f in ['ORDINARY','FORMAL_UD']};counts={f:collections.Counter() for f in answers};new_negatives=0;paired_new_negatives=0;methods={f:collections.Counter() for f in answers}
osummary=load(out/'ORDINARY/summary.json');assert not osummary['halt']
for path,(sig,g) in zip(osummary['decision_paths'],classes.items()):
    row=load(path);assert row['signature']==sig and row['source_question_id']==(g['proof_source_question_id'] or g['representative_question_id']);sq=byq[row['source_question_id']];ss=models[sq['model_id']];r=row['result'];status=r['status']
    if g['proof_source_question_id']:assert row['method']=='E613_PREFIX_PROOF' and status==pc[row['source_question_id']]['families']['ORDINARY']['status']
    else:
        assert row['method']=='FRESH_E598_EXACT_AUXILIARY_SEARCH' and status in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED']
        if status=='IMPOSSIBLE':
            assert r['negative_certificate'];new_negatives+=1;confirm=row['independent_original_confirmation']
            if confirm:assert confirm['status']!='POSSIBLE';paired_new_negatives+=confirm['status']=='IMPOSSIBLE'
    sourcekey=literal(r['witness'],ss,sq['positive_queries'],'ORDINARY') if status=='POSSIBLE' else None;assert [x['question_id'] for x in row['projections']]==g['members']
    sourceids=signature(ss,sq['positive_queries'])[2]
    for member in row['projections']:
        q=byq[member['question_id']];s=models[q['model_id']];assert member['status']==status and member['model_id']==q['model_id'] and member['question_id'] not in answers['ORDINARY']
        if status=='POSSIBLE':
            k=literal(member['witness'],s,q['positive_queries'],'ORDINARY');ids=signature(s,q['positive_queries'])[2];reverse={i:a for a,i in ids.items()};assert k=={u:''.join(reverse[sourceids[a]] for a in v) for u,v in sourcekey.items()};assert member['witness']['transported_queries']==q['positive_queries']
        else:assert member['witness'] is None
        answers['ORDINARY'][q['question_id']]=member;counts['ORDINARY'][status]+=1;methods['ORDINARY'][row['method']]+=1
assert len(osummary['decision_paths'])==osummary['processed_classes'] and sum(counts['ORDINARY'].values())==osummary['processed_questions'] and dict(counts['ORDINARY'])==osummary['counts']
usummary=load(out/'FORMAL_UD/summary.json');assert not usummary['halt'];seenmodels=set()
for path,q in zip(usummary['decision_paths'],questions):
    row=load(path);assert row['question_id']==q['question_id'] and row['model_id']==q['model_id']
    if q['model_id'] not in seenmodels:assert not q['positive_queries'];seenmodels.add(q['model_id'])
    r=row['result'];status=r['status'];pr=pc[q['question_id']]['families']['FORMAL_UD'];s=models[q['model_id']]
    if row['method']=='E613_PREFIX_PROOF':assert pr['status']==status and pr['status']!='NEEDS_SEARCH' and pr['witness']==r['witness']
    else:assert row['method']=='FRESH_E607_ORIGINAL_FORMAL_UD' and pr['status']=='NEEDS_SEARCH' and status in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED']
    if status=='POSSIBLE':literal(r['witness'],s,q['positive_queries'],'FORMAL_UD')
    elif status=='IMPOSSIBLE':assert r['negative_certificate']
    answers['FORMAL_UD'][q['question_id']]=dict(question_id=q['question_id'],model_id=q['model_id'],status=status,witness=r['witness']);counts['FORMAL_UD'][status]+=1;methods['FORMAL_UD'][row['method']]+=1
assert len(usummary['decision_paths'])==usummary['processed_questions'] and dict(counts['FORMAL_UD'])==usummary['counts']
teachers={x['model_id']:x for x in load('results/E610/v1/control_truth_AUDIT_ONLY.json')};bestcounts={f:collections.Counter() for f in answers};profiles={};projections=[];new_vs_old={f:collections.Counter() for f in answers};cross=collections.Counter();bestanswers={}
for q in questions:
    qid=q['question_id'];s=models[q['model_id']];a={f:answers[f].get(qid,dict(status='NOT_RUN',witness=None)) for f in answers};o=a['ORDINARY'];u=a['FORMAL_UD'];assert not (o['status']=='IMPOSSIBLE' and u['status']=='POSSIBLE')
    if o['status']=='IMPOSSIBLE' and u['status'] not in ['POSSIBLE','IMPOSSIBLE']:u=dict(status='IMPOSSIBLE',witness=None);cross['ORDINARY_NEGATIVE_IMPLIES_UD_NEGATIVE']+=1
    if u['status']=='POSSIBLE' and o['status'] not in ['POSSIBLE','IMPOSSIBLE']:literal(u['witness'],s,q['positive_queries'],'ORDINARY');o=dict(status='POSSIBLE',witness=u['witness']);cross['UD_POSITIVE_IMPLIES_ORDINARY_POSITIVE']+=1
    best={'ORDINARY':o,'FORMAL_UD':u}
    if q['model_id'] in teachers:
        t=teachers[q['model_id']];k=dict(t['actual_key']);assert key_valid(k,s) and support(k,s,q['positive_queries'])[0] and o['status']!='IMPOSSIBLE'
        if ud(k):assert u['status']!='IMPOSSIBLE'
    oldqid=q['origin_E605_question_id'];oldstatuses=dict(ORDINARY=ordinary[oldqid]['ordinary_evidence_status'],FORMAL_UD=oldderived[oldqid]['best_known_status'])
    for f in answers:
        st=best[f]['status'];bestcounts[f][st]+=1;assert not (oldstatuses[f]=='IMPOSSIBLE' and st=='POSSIBLE')
        if st=='IMPOSSIBLE' and oldstatuses[f]!='IMPOSSIBLE':new_vs_old[f][oldstatuses[f]]+=1
    for ref in q['origin_refs']:
        row=dict(**ref,question_id=qid,model_id=q['model_id'],ordinary_status=o['status'],formal_UD_status=u['status'],eighteen_observations=True);projections.append(row);key=ref['experiment']+':'+ref['kind'];d=profiles.setdefault(key,{f:collections.Counter() for f in answers});d['ORDINARY'][o['status']]+=1;d['FORMAL_UD'][u['status']]+=1
    bestanswers[qid]=dict(ordinary=o,formal_UD=u)
assert len(projections)==538 and time.monotonic()-start<600
savegz(out/'origin_projections_AUDIT_DERIVED.jsonl.gz',projections)
dump(out/'best_answers_AUDIT_DERIVED.json',bestanswers)
dump(out/'independent_eighteen_observation_audit.json',dict(status='pass_eighteen_observation_evidence_literals_and_families',P1=True,P2=True,P3=True,P4=True,P5=True,questions=512,models=272,classes=len(classes),fixtures=prep['fixtures'],fresh_phase_counts={f:dict(v) for f,v in counts.items()},method_counts={f:dict(v) for f,v in methods.items()},best_counts={f:dict(v) for f,v in bestcounts.items()},new_negative_questions_vs_twelve={f:dict(v) for f,v in new_vs_old.items()},cross_family_implications=dict(cross),new_ordinary_negative_classes=new_negatives,paired_new_ordinary_negative_classes=paired_new_negatives,origin_counts_by_kind={k:{f:dict(v) for f,v in d.items()} for k,d in profiles.items()},all_questions_processed=osummary['processed_questions']==usummary['processed_questions']==512,no_solver_adapter_or_producer_import=True,no_old_negative_rescued=True,no_known_teacher_rejected=True,seconds=time.monotonic()-start))
print(load(out/'independent_eighteen_observation_audit.json'))
