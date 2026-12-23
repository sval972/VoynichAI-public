"""Independent boundaries, exhaustive key partition and completion audit."""
from pathlib import Path
import sys,time,itertools,math,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze','audit_method_freeze']:
    verify_bindings(load('data/metadata/E643_'+n+'.json')['bindings'])
check_guard('E643_SOURCEFREE_EXACT_LENGTH_QUALIFICATION')
out=Path('results/E643/v1');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['questions']==71568 and summary['fixtures']==58
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
def literal(key,s):
    encoded={''.join(key[u] for u in word) for word in s['plaintext_words']}
    return all(bool(encoded.intersection(raws)) for raws in s['observed_option_groups'])
def forced(word,raw,lengths):
    boundaries=[0]+list(itertools.accumulate(lengths[u] for u in word))
    if boundaries[-1]!=len(raw):return None
    pieces=[raw[a:b] for a,b in zip(boundaries,boundaries[1:])];key=dict(zip(word,pieces))
    if len(key)!=len(set(key.values())) or any(key[u]!=piece for u,piece in zip(word,pieces)):return None
    return tuple(sorted(key.items()))
original=load('results/E598/v1/models.json');truth={r['case_id']:r for r in read(out/'scale_truth_AUDIT_ONLY.jsonl.gz')};start=time.monotonic();families={};counts=collections.Counter();models=questions=fullcomparisons=positive=capacityfail=0
for path in summary['batches']:
    for c in read(path):
        s=c['spec'];units=s['unit_inventory'];alphabet=s['atom_alphabet'];A=len(alphabet);L=s['max_codeword_length'];D=sum(A**n for n in range(1,L+1));allkeys=None;parent_expected=None
        if c['kind']=='ORIGINAL_E598':
            old=original[models];assert c['case_id']==old['model_id'] and s==old['spec'];identity=tuple(alphabet)
            if identity not in families:
                pool=list(alphabet)+[a+b for a in alphabet for b in alphabet];keys=[dict(zip(units,v)) for v in itertools.permutations(pool,len(units))];by_lengths={}
                for key in keys:by_lengths.setdefault(tuple(len(key[u]) for u in units),[]).append(key)
                assert len(keys) in [120,1320];families[identity]=(keys,by_lengths)
            allkeys,by_lengths=families[identity];assert [p['unit_lengths'] for p in c['profiles']]==[list(v) for v in itertools.product([1,2],repeat=3)];parent_expected=any(literal(k,s) for k in allkeys)
        else:assert c['kind']=='SOURCEFREE_SCALE' and len(c['profiles'])==1
        any_possible=False
        for profile in c['profiles']:
            lengths=profile['unit_lengths'];lm=dict(zip(units,lengths));required=[lengths.count(1),lengths.count(2)];capacity=[A,A*A];impossible=any(n>cap for n,cap in zip(required,capacity));t=profile['compilation'];r=profile['result'];assert t['status']=='COMPLETE' and t['unit_lengths']==r['unit_lengths']==lengths and t['required_by_length']==r['required_by_length']==required and t['capacity_by_length']==r['capacity_by_length']==capacity and t['profile_capacity_impossible']==impossible and t['original_domain']==r['original_domain']==D
            if impossible:assert t['tables'] is None;capacityfail+=1
            else:
                assert len(t['tables'])==len(s['observed_option_groups'])
                for rawgroup,table in zip(s['observed_option_groups'],t['tables']):
                    assert table['status']=='COMPLETE';expected={}
                    for ri,raw in enumerate(rawgroup):
                        for wi,word in enumerate(s['plaintext_words']):
                            row=forced(word,raw,lm)
                            if row is not None:expected.setdefault(row,[]).append([ri,wi])
                    actual={tuple((u,v) for u,v in row['bindings']):row['supports'] for row in table['rows']};assert len(actual)==len(table['rows']) and actual==expected
            allowed=None
            if allkeys is not None:
                profilekeys=by_lengths.get(tuple(lengths),[]);assert len(profilekeys)==(0 if impossible else math.prod(math.perm(cap,n) for cap,n in zip(capacity,required)))
                allowed=[]
                for key in profilekeys:
                    is_literal=literal(key,s);is_table=all(any(all(key[u]==v for u,v in row['bindings']) for row in g['rows']) for g in t['tables']);assert is_literal==is_table;fullcomparisons+=1
                    if is_literal:allowed.append(key)
                expected_status='POSSIBLE' if allowed else 'IMPOSSIBLE'
            else:
                tr=truth[c['case_id']];expected_status=tr['expected_status'];assert not impossible and A in [59,242] and len(units) in [23,26,27,37]
                if expected_status=='POSSIBLE':
                    teacher=dict(tr['one_full_key']);assert set(teacher)==set(units) and len(teacher)==len(set(teacher.values())) and all(len(teacher[u])==lm[u] and set(teacher[u])<=set(alphabet) for u in units) and literal(teacher,s)
                else:
                    assert s['plaintext_words']==[[0]] and len(s['observed_option_groups'])==2 and all(len(g)==1 for g in s['observed_option_groups']);a,b=[g[0] for g in s['observed_option_groups']];assert a!=b and len(a)==len(b)==lm[0] and tr['contradictory_raws']==[a,b]
            assert r['status']==expected_status and r['no_profile_negative_to_parent_transfer'];counts[expected_status]+=1;questions+=1;any_possible|=expected_status=='POSSIBLE'
            if expected_status=='POSSIBLE':
                positive+=1;w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(units) and all(len(v)==lm[u] and set(v)<=set(alphabet) for u,v in key.items());assert len(w['chosen_input_row_indices'])==len(t['tables'])
                for group,i in zip(t['tables'],w['chosen_input_row_indices']):assert type(i) is int and 0<=i<len(group['rows']) and all(key.get(u)==v for u,v in group['rows'][i]['bindings'])
                bound=[sum(len(v)==n for v in key.values()) for n in [1,2]];pc=math.prod(math.perm(cap-s,n-s) for cap,n,s in zip(capacity,required,bound));uc=math.perm(D-len(key),len(units)-len(key));assert w['profile_completion_count']==pc>0 and w['parent_unrestricted_completion_count']==uc and r['decision']['witness']['full_completion_count']==uc and w['unassigned_units']==[u for u in units if u not in key]
                full=dict(w['full_key']);assert len(full)==len(w['full_key'])==len(set(full.values()))==len(units) and set(full)==set(units) and all(full[u]==v for u,v in key.items()) and all(len(full[u])==lm[u] and set(full[u])<=set(alphabet) for u in units) and literal(full,s) and r['parent_status']=='POSSIBLE'
                if allkeys is not None:
                    fixed=[k for k in profilekeys if all(k[u]==v for u,v in key.items())];broad=[k for k in allkeys if all(k[u]==v for u,v in key.items())];assert len(fixed)==pc and len(broad)==uc and all(literal(k,s) for k in broad)
            else:
                assert r['witness'] is None and r['parent_status']=='NOT_INFERRED'
                if impossible:assert r['stop_reason']=='LENGTH_SPECIFIC_CAPACITY' and r['decision'] is None
                else:assert r['decision']['status']=='IMPOSSIBLE' and r['decision']['negative_certificate']
        if parent_expected is not None:assert any_possible==parent_expected
        models+=1
    assert time.monotonic()-start<1200;dump(out/'independent_audit_progress.json',dict(models=models,questions=questions,full_key_comparisons=fullcomparisons,seconds=time.monotonic()-start))
assert models==summary['models']==10696 and questions==71568 and fullcomparisons==1499520 and dict(counts)==summary['counts'];assert 'Ran 58 tests' in (out/'fixtures.txt').read_text(encoding='utf8');dump(out/'independent_fixed_length_full_key_audit.json',dict(status='pass_exact_profiles_rows_full_keys_and_both_counts',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,models=models,questions=questions,small_questions=69568,scale_questions=2000,full_key_comparisons=fullcomparisons,counts=dict(counts),profile_capacity_failures=capacityfail,positive_certificates=positive,fixtures=58,parent_equals_union_of_profiles=True,no_compiler_or_producer_import=True,no_native_or_real_control_search=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_FIXED_LENGTH_SUPPORT',questions=questions,counts=dict(counts),seconds=time.monotonic()-start))
