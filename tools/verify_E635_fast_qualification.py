"""Independent exhaustive complete-key semantics; no table-engine import."""
from pathlib import Path
import sys,gzip,json,itertools,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for n in ['preregistration','qualification_output_freeze']:verify_bindings(load('data/metadata/E635_'+n+'.json')['bindings'])
check_guard('E635_FAST_BOOLEAN_QUALIFICATION');out=Path('results/E635/v1/QUAL')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
cases=read('results/E618/v1/cases.jsonl.gz');truth={r['case_id']:r for r in read('results/E618/v1/large_truth_AUDIT_ONLY.jsonl.gz')};assert len(cases)==69792 and len(truth)==2000
def matches(k,s):return all(k[u]==v for u,v in s['base_bindings']) and all(any(all(k[u]==v for u,v in row) for row in group) for group in s['groups'])
families={};counts=collections.Counter();by_mode={};processed=0;positive=0;core_checks=0;summary=load(out/'summary.json')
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
        else:assert r['witness'] is None and r['negative_certificate']
        if expected=='IMPOSSIBLE' and D>=len(units):
            core=r['negative_core_group_indices'];assert isinstance(core,list) and core and len(set(core))==len(core) and all(type(i) is int and 0<=i<len(s['groups']) for i in core);subset=dict(s,groups=[s['groups'][i] for i in core])
            if c['mode']!='ORIGINAL_LARGE':assert not any(matches(full,subset) for full in families[identity])
            else:
                from src.statistics.finite_support_table_bitset_decision import decide_tables
                independent=decide_tables(**subset,max_nodes=100000,max_states=100000,max_seconds=15);assert independent['status']=='IMPOSSIBLE'
            core_checks+=1
        counts[expected]+=1;by_mode.setdefault(c['mode'],collections.Counter())[expected]+=1;processed+=1
    assert time.monotonic()-start<600;dump(out/'independent_audit_progress.json',dict(processed=processed,seconds=time.monotonic()-start))
assert core_checks==14987;assert processed==summary['processed']==69792 and dict(counts)==summary['counts'];assert 'Ran 16 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_finite_table_full_key_audit.json',dict(status='pass_all_finite_table_full_key_questions_and_completion_cylinders',P1=True,P2=True,P3=True,P4=True,P5=True,questions=69792,fixtures=16,counts=dict(counts),by_mode={k:dict(v) for k,v in by_mode.items()},all_complete=True,positive_completion_certificates=positive,no_boolean_engine_or_producer_import=True,independent_bitset_for_large_cores=True,negative_core_questions_checked=core_checks,no_native_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_FINITE_TABLES',questions=processed,counts=dict(counts),seconds=time.monotonic()-start))
