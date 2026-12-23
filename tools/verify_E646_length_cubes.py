"""Independent literal proof/key check; no producer, compiler or solver import."""
from pathlib import Path
import sys,time,itertools,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.length_cube_refutation_verifier import verify_length_cube
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E646_'+n+'.json')['bindings'])
check_guard('E646_LENGTH_CUBE_QUALIFICATION');out=Path('results/E646/v1');summary=load(out/'summary.json');start=time.monotonic()
def records(paths):
    for path in paths:yield from read(path)
def literal(key,s):
    values={''.join(key[u] for u in w) for w in s['plaintext_words']}
    return all(values.intersection(g) for g in s['observed_option_groups'])
truth={r['case_id']:r for r in read('results/E643/v1/scale_truth_AUDIT_ONLY.jsonl.gz')};families={};counts=collections.Counter();sizes=collections.Counter();gen=collections.Counter();models=questions=keycomparisons=cubecomparisons=0;proofnodes=0;smaller=0
oldrecords=records(load('results/E643/v1/summary.json')['batches'])
for c in records(summary['batches']):
    old=next(oldrecords);assert c['case_id']==old['case_id'] and c['spec']==old['spec'];s=c['spec'];u=s['unit_inventory'];a=s['atom_alphabet'];A=len(a);D=A+A*A;groups=c['original_unbound_groups'];valid=None
    assert len(c['profiles'])==len(old['profiles'])
    if c['kind']=='ORIGINAL_E598':
        identity=tuple(a)
        if identity not in families:
            pool=list(a)+[''.join(v) for v in itertools.product(a,repeat=2)];families[identity]=[dict(zip(u,v)) for v in itertools.permutations(pool,len(u))]
        valid=[];assert c['unbound_complete']
        for key in families[identity]:
            vals={''.join(key[x] for x in w) for w in s['plaintext_words']};factortruth=[bool(vals.intersection(g)) for g in s['observed_option_groups']]
            tabletruth=[any(all(key[x]==v for x,v in row) for row in g) for g in groups];assert factortruth==tabletruth;keycomparisons+=1
            if all(factortruth):valid.append(key)
    else:
        tr=truth[c['case_id']]
        if tr['expected_status']=='POSSIBLE':assert literal(dict(tr['one_full_key']),s)
        else:
            assert s['plaintext_words']==[[0]] and len(s['observed_option_groups'])==2 and all(len(g)==1 for g in s['observed_option_groups']) and s['observed_option_groups'][0][0]!=s['observed_option_groups'][1][0]
    for q,oq in zip(c['profiles'],old['profiles']):
        theta=q['unit_lengths'];lm=dict(zip(u,theta));r=q['result'];before=oq['result'];assert theta==oq['unit_lengths']
        for k in ['status','witness','stop_reason','unit_lengths','required_by_length','capacity_by_length','original_domain','parent_status','no_profile_negative_to_parent_transfer','no_UD_or_message_probability_claim']:assert r[k]==before[k]
        if before['decision'] is None:assert r['decision'] is None
        else:
            for k in ['status','witness','negative_certificate','stop_reason','nodes','states','original_domain']:assert r['decision'][k]==before['decision'][k]
        if valid is not None:assert r['status']==('POSSIBLE' if any(all(len(key[x])==lm[x] for x in u) for key in valid) else 'IMPOSSIBLE')
        if r['status']=='POSSIBLE':
            w=r['witness'];key=dict(w['bindings']);full=dict(w['full_key']);assert len(full)==len(w['full_key'])==len(set(full.values()))==len(u) and set(full)==set(u) and all(set(v)<=set(a) and len(v)==lm[x] for x,v in full.items()) and all(full[x]==v for x,v in key.items()) and literal(full,s)
            n=[theta.count(1),theta.count(2)];b=[sum(len(v)==ell for v in key.values()) for ell in [1,2]]
            assert w['profile_completion_count']==math.prod(math.perm(cap-y,x-y) for cap,x,y in zip([A,A*A],n,b)) and w['parent_unrestricted_completion_count']==math.perm(D-len(key),len(u)-len(key))
            assert q['generalization'] is None
        elif r['status']=='IMPOSSIBLE':
            g=q['generalization']
            if c['unbound_complete']:
                assert g is not None;gen[g['status']]+=1
                if g['status']=='GENERALIZED':
                    proof=g['proof'];ass=dict(proof['assumptions']);assert all(lm[x]==ell for x,ell in ass.items());v=verify_length_cube(u,a,groups,proof,max_seconds=60);assert v['status']=='VERIFIED',v;proofnodes+=v['checked_nodes'];sizes[str(len(ass))]+=1;smaller+=len(ass)<len(u)
                    if valid is not None:
                        for key in valid:assert not all(len(key[x])==ell for x,ell in ass.items());cubecomparisons+=1
                    elif truth[c['case_id']]['expected_status']=='POSSIBLE':assert not all(len(dict(truth[c['case_id']]['one_full_key'])[x])==ell for x,ell in ass.items())
                else:assert g['status']=='UNKNOWN_CENSORED' and g['proof'] is None
            else:assert g is None
        else:assert r['status']=='UNKNOWN_CENSORED' and q['generalization'] is None
        counts[r['status']]+=1;questions+=1
    models+=1
    assert time.monotonic()-start<1200
    if models%250==0:dump(out/'audit_progress.json',dict(models=models,questions=questions,seconds=time.monotonic()-start))
assert summary['status']=='COMPLETE_EXECUTION' and questions==summary['questions']==71568 and models==summary['models']==10696 and keycomparisons==1499520
assert dict(counts)==summary['counts'] and dict(sizes)==summary['cube_sizes'] and dict(gen)==summary['generalized'] and smaller>0 and 'Ran 45 tests' in (out/'fixtures.txt').read_text(encoding='utf8')
dump(out/'independent_length_cube_audit.json',dict(status='pass_original_factors_literal_keys_and_cube_refutations',all_complete=True,P1=True,P2=True,P3=True,models=models,questions=questions,counts=dict(counts),cube_sizes=dict(sizes),generalizations=dict(gen),strictly_smaller_cubes=smaller,original_full_key_comparisons=keycomparisons,possible_parent_key_cube_comparisons=cubecomparisons,checked_proof_nodes=proofnodes,fixtures=45,no_native_or_real_controls=True,no_producer_compiler_or_solver_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_LENGTH_CUBES',questions=questions,cube_sizes=dict(sizes),smaller=smaller,seconds=time.monotonic()-start))
