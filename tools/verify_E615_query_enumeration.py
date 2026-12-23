"""Independent full-key and cut-vector oracles; no enumeration engine import."""
from pathlib import Path
import sys,gzip,json,itertools,math,time,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for name in ['preregistration','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E615_'+name+'.json')['bindings'])
check_guard('E615_SOURCE_FREE_QUERY_ENUMERATION');out=Path('results/E615/v1');p=load('data/metadata/E615_preregistration.json');summary=load(out/'summary.json')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
models={m['model_id']:m['spec'] for m in load('results/E598/v1/models.json')};old=read('results/E598/v1/queries.jsonl.gz');scale=read(out/'scale_cases.jsonl.gz');teachers=read(out/'scale_teachers_AUDIT_ONLY.jsonl.gz');assert len(old)==279885 and len(scale)==len(teachers)==5000
for i,(c,t) in enumerate(zip(scale,teachers)):
    s=c['spec'];A=[3,59,242][i%3];M=[3,8,27,37][(i//3)%4];assert c['case_id']==t['case_id']=='S'+str(i).zfill(5) and s['atom_alphabet']==[chr(0xe800+j) for j in range(A)] and s['unit_inventory']==list(range(M));k=dict(t['generating_partial_key']);assert len(k)==len(t['generating_partial_key'])==len(set(k.values())) and 2<=len(k)<=min(8,M);assert set(s['queries'][0][0])==set(k) and len(s['queries'][0][0])==len(k);assert t['query_perturbed']==(i%3==1)
    if not t['query_perturbed']:assert all(''.join(k[u] for u in w)==raw for w,raw in s['queries'])
families={};oracle_cache={};seen=set();counts=collections.Counter();processed=0;total_partials=0
def oracle(s,kind):
    units=s['unit_inventory'];alphabet=s['atom_alphabet'];L=s['max_codeword_length'];qs=s['queries'];queried=sorted({u for w,raw in qs for u in w});D=sum(len(alphabet)**n for n in range(1,L+1));partial=set();full_count=0
    if D<len(units):return partial,0
    if kind=='E598_QUERY_ONLY_WEAKENING':
        identity=(tuple(units),tuple(alphabet),L)
        if identity not in families:
            values=[''.join(c) for n in range(1,L+1) for c in itertools.product(alphabet,repeat=n)];families[identity]=[dict(zip(units,v)) for v in itertools.permutations(values,len(units))];assert len(families[identity]) in [120,1320]
        for k in families[identity]:
            if all(''.join(k[u] for u in w)==raw for w,raw in qs):partial.add(tuple((u,k[u]) for u in queried));full_count+=1
    else:
        word,raw=next((w,raw) for w,raw in qs if len(w)==len(queried) and set(w)==set(queried));assert len(word)==len(set(word))
        for lengths in itertools.product(range(1,L+1),repeat=len(word)):
            if sum(lengths)!=len(raw):continue
            at=0;k={}
            for u,n in zip(word,lengths):k[u]=raw[at:at+n];at+=n
            if len(k)!=len(set(k.values())):continue
            if all(''.join(k[u] for u in w)==v for w,v in qs):partial.add(tuple(sorted(k.items())))
        full_count=len(partial)*math.perm(D-len(queried),len(units)-len(queried))
    return partial,full_count
for path in summary['lineage_batches']:
    for record in read(path):
        if processed<len(old):
            q=old[processed];m=models[q['model_id']];s=dict(unit_inventory=m['unit_inventory'],atom_alphabet=m['atom_alphabet'],max_codeword_length=m['max_codeword_length'],queries=q['constraints']);assert record['lineage_kind']=='E598_QUERY_ONLY_WEAKENING' and record['source_id']==q['query_id'] and record['model_id']==q['model_id']
        else:q=scale[processed-len(old)];s=q['spec'];assert record['lineage_kind']=='SOURCE_FREE_SCALE' and record['source_id']==q['case_id']
        normalized=dict(s,queries=[[list(w),raw] for w,raw in sorted({(tuple(w),raw) for w,raw in s['queries']})]);digest=hashlib.sha256(json.dumps(normalized,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert record['class_id']==digest
        if digest not in oracle_cache:
            row=load(out/'classes'/(digest+'.json'));assert row['class_id']==digest and row['spec']==normalized;r=row['result'];expected,full=oracle(normalized,record['lineage_kind']);got={tuple(map(tuple,k)) for k in r['bindings']};assert len(got)==len(r['bindings'])==r['partial_keys'];assert r['status']=='COMPLETE' and r['enumeration_complete'] and r['stop_reason'] is None and got==expected;assert r['ordinary_answer']==('POSSIBLE' if full else 'IMPOSSIBLE') and r['unrestricted_full_completion_count']==r['unrestricted_full_completion_count_lower_bound']==full;queried=sorted({u for w,raw in s['queries'] for u in w});D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert r['queried_units']==queried and r['unassigned_units']==[u for u in s['unit_inventory'] if u not in queried] and r['original_domain']==D;assert r['unrestricted_completions_per_partial_key']==(math.perm(D-len(queried),len(s['unit_inventory'])-len(queried)) if D>=len(s['unit_inventory']) else 0);oracle_cache[digest]=(r['status'],r['partial_keys'])
        status,n=oracle_cache[digest];counts[status]+=1;total_partials+=n;seen.add(digest);processed+=1
    assert time.monotonic()-start<p['max_seconds'];dump(out/'independent_audit_progress.json',dict(processed=processed,classes=len(oracle_cache),seconds=time.monotonic()-start))
assert processed==summary['processed']==284885 and len(seen)==summary['classes'] and dict(counts)==summary['counts'];assert 'Ran 14 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_query_key_enumeration_audit.json',dict(status='pass_complete_query_only_full_key_and_cut_oracles',P1=True,P2=True,P3=True,P4=True,P5=True,questions=processed,legacy_question_identities=279885,scale_cases=5000,execution_classes=len(seen),fixtures=14,counts=dict(counts),all_binding_sets_and_unrestricted_full_counts_agree=True,no_engine_producer_or_solver_import=True,partial_keys_counted_with_repeated_lineage=total_partials,seconds=time.monotonic()-start));print(dict(status='AUDITED_COMPLETE_QUERY_KEYS',questions=processed,classes=len(seen),seconds=time.monotonic()-start))
