"""Independent exhaustive complete-key semantics; no table-engine import."""
from pathlib import Path
import sys,gzip,json,itertools,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.finite_support_refutation_verifier import verify_refutation
start=time.monotonic()
for n in ['preregistration','code_freeze','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E640_'+n+'.json')['bindings'])
check_guard('E640_SOURCEFREE_REFUTATION_QUALIFICATION');out=Path('results/E640/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
cases=read('results/E618/v1/cases.jsonl.gz');truth={r['case_id']:r for r in read('results/E618/v1/large_truth_AUDIT_ONLY.jsonl.gz')};assert len(cases)==69792 and len(truth)==2000
def matches(k,s):return all(k[u]==v for u,v in s['base_bindings']) and all(any(all(k[u]==v for u,v in row) for row in group) for group in s['groups'])
families={};counts=collections.Counter();by_mode={};processed=0;positive=0;proofs=0;proofnodes=0;summary=load(out/'summary.json')
for path in summary['decision_batches']:
    for record in read(path):
        c=cases[processed];assert c['case_id']==record['case_id']==processed;s=c['spec'];units=s['unit_inventory'];alphabet=s['atom_alphabet'];L=s['max_codeword_length'];D=sum(len(alphabet)**n for n in range(1,L+1));allowed=None
        if c['mode']!='ORIGINAL_LARGE':
            identity=(tuple(units),tuple(alphabet),L)
            if identity not in families:
                values=[''.join(v) for n in range(1,L+1) for v in itertools.product(alphabet,repeat=n)];families[identity]=[dict(zip(units,v)) for v in itertools.permutations(values,len(units))];assert len(families[identity]) in [2,120]
            allowed=[k for k in families[identity] if matches(k,s)];expected='POSSIBLE' if allowed else 'IMPOSSIBLE'
        else:
            t=truth[processed];expected=t['expected_status'];assert units==list(range(37)) and len(alphabet) in [59,242]
            if expected=='POSSIBLE':
                teacher=dict(t['one_full_key']);assert set(teacher)==set(units) and len(teacher)==len(set(teacher.values())) and all(1<=len(v)<=L and set(v)<=set(alphabet) for v in teacher.values()) and matches(teacher,s)
            else:u=t['contradictory_unit'];a,b=t['contradictory_values'];assert a!=b and s['groups'][-2:]==[[[[u,a]]],[[[u,b]]]]
        r=record['result'];assert r['status']==expected and r['stop_reason'] is None and r['original_domain']==D
        if expected=='POSSIBLE':
            positive+=1;w=r['witness'];k=dict(w['bindings']);assert len(k)==len(w['bindings'])==len(set(k.values())) and set(k)<=set(units) and all(type(u) is int and type(v) is str and 1<=len(v)<=L and set(v)<=set(alphabet) for u,v in k.items()) and all(k[u]==v for u,v in s['base_bindings']);assert len(w['chosen_input_row_indices'])==len(s['groups'])
            for group,i in zip(s['groups'],w['chosen_input_row_indices']):assert type(i) is int and 0<=i<len(group) and all(u in k and k[u]==v for u,v in group[i])
            unused=[u for u in units if u not in k];assert w['unassigned_units']==unused and w['full_completion_count']==math.perm(D-len(k),len(unused))>0
            if allowed is not None:
                cylinder=[full for full in families[identity] if all(full[u]==v for u,v in k.items())];assert len(cylinder)==w['full_completion_count'] and all(matches(full,s) for full in cylinder)
            else:
                full=dict(k);fresh=[a for a in alphabet if a not in set(''.join(k.values()))];assert len(fresh)>=len(unused);full.update(zip(unused,fresh));assert len(full)==len(set(full.values()))==len(units) and matches(full,s)
        else:
            assert r['witness'] is None and r['negative_certificate'] and r['refutation'] is not None
            checked=verify_refutation(**s,refutation=r['refutation'],max_seconds=60)
            assert checked['status']=='VERIFIED',(c['case_id'],checked)
            proofs+=1;proofnodes+=checked['checked_nodes']
        counts[expected]+=1;by_mode.setdefault(c['mode'],collections.Counter())[expected]+=1;processed+=1
    assert time.monotonic()-start<600;dump(out/'independent_audit_progress.json',dict(processed=processed,seconds=time.monotonic()-start))
assert proofs==summary['negative_proofs']==14987 and proofnodes==summary['refutation_nodes'];assert processed==summary['processed']==69792 and dict(counts)==summary['counts'];assert 'Ran 30 tests' in (out/'fixtures.txt').read_text(encoding='utf8');dump(out/'independent_finite_table_full_key_audit.json',dict(status='pass_all_finite_table_full_key_questions_and_completion_cylinders',P1=True,P2=True,P3=True,P4=True,P5=True,questions=69792,fixtures=30,negative_proofs_verified=proofs,refutation_nodes_checked=proofnodes,counts=dict(counts),by_mode={k:dict(v) for k,v in by_mode.items()},all_complete=True,positive_completion_certificates=positive,no_table_engine_or_producer_import=True,literal_refutation_verifier_only=True,no_native_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_FINITE_TABLES',questions=processed,counts=dict(counts),seconds=time.monotonic()-start))
