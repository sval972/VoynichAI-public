"""Independent literal/full-key audit; no sparse adapter or CSP import."""
from pathlib import Path
import sys,time,itertools,math,collections,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for n in ['preregistration','code_freeze','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E637_'+n+'.json')['bindings'])
check_guard('E637_SOURCEFREE_SPARSE_QUALIFICATION');out=Path('results/E637/v1');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['questions']==21392 and summary['fixtures']==29
def read(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(l) for l in f]
def matches(key,s):return all(key[u]==v for u,v in s.get('base_bindings',[])) and all(any(all(key[u]==v for u,v in row) for row in g) for g in s['groups'])
def literal(key,s):
    encoded={''.join(key[u] for u in w) for w in s['plaintext_words'] if set(w)<=set(key)}
    return all(encoded.intersection(g) for g in s['observed_option_groups'])
def cuts(w,raw):
    rows=set()
    for lens in itertools.product([1,2],repeat=len(w)):
        if sum(lens)!=len(raw):continue
        key={};pos=0;valid=True
        for u,n in zip(w,lens):
            v=raw[pos:pos+n];pos+=n
            if u in key and key[u]!=v:valid=False;break
            key[u]=v
        if valid and len(key)==len(set(key.values())):rows.add(tuple(sorted(key.items())))
    return rows
original=load('results/E598/v1/models.json');truth={r['case_id']:r for r in read(out/'scale_truth_AUDIT_ONLY.jsonl.gz')};families={};cache={};counts=collections.Counter();byK={0:collections.Counter(),1:collections.Counter()};models=questions=0;positive=0;comparisons=0
for path in summary['batches']:
    for c in read(path):
        s=c['table_spec'];units=s['unit_inventory'];atoms=s['atom_alphabet'];D=sum(len(atoms)**n for n in range(1,s['max_codeword_length']+1));assert len(atoms)>=len(units)
        if c['kind']=='DERIVED_SOURCEFREE_A3':
            old=original[models];assert c['original_model_id']==old['model_id'];expected=dict(old['spec']);expected['atom_alphabet']=expected['atom_alphabet']+['2'] if old['mode']=='BINARY' else expected['atom_alphabet'];assert c['literal_spec']==expected;assert s['unit_inventory']==expected['unit_inventory'] and s['atom_alphabet']==expected['atom_alphabet'] and s['max_codeword_length']==2 and len(s['groups'])==len(expected['observed_option_groups'])
            for g,raws in zip(s['groups'],expected['observed_option_groups']):
                erows=set()
                for raw in raws:
                    for word in expected['plaintext_words']:
                        ident=(tuple(word),raw)
                        if ident not in cache:cache[ident]=cuts(word,raw)
                        erows.update(cache[ident])
                actual={tuple((u,v) for u,v in row) for row in g};assert len(actual)==len(g) and actual==erows
            ident=tuple(atoms)
            if ident not in families:
                pool=list(atoms)+[a+b for a in atoms for b in atoms];full=[dict(zip(units,v)) for v in itertools.permutations(pool,len(units))];restricted={K:[k for k in full if sum(len(v)==2 for v in k.values())<=K] for K in [0,1]};assert len(full)==1320 and len(restricted[0])==6 and len(restricted[1])==168;families[ident]=(full,restricted)
            full,restricted=families[ident]
            expected_status={}
            for K in [0,1]:
                feasible=False
                for key in restricted[K]:
                    a=matches(key,s);b=literal(key,expected);assert bool(a)==bool(b);comparisons+=1;feasible|=a
                expected_status[K]='POSSIBLE' if feasible else 'IMPOSSIBLE'
        else:
            t=truth[c['case_id']];assert c['mode']==t['mode'];expected_status={int(k):v for k,v in t['expected_status_by_K'].items()};key=dict(t['planted_full_key']);assert len(key)==len(set(key.values()))==len(units)
            if c['mode'] in [0,1]:assert matches(key,s) and sum(len(v)==2 for v in key.values())==c['mode']
            if c['mode']==1:assert s['groups'][-1]==[[[0,key[0]]]] and len(key[0])==2
            if c['mode']==2:
                a,b=s['groups'][-2:];assert len(a)==len(b)==1 and len(a[0])==len(b[0])==1 and a[0][0][0]!=b[0][0][0] and len(a[0][0][1])==len(b[0][0][1])==2
            if c['mode']==3:
                a,b=s['groups'][-2:];assert len(a)==len(b)==1 and a[0][0][0]==b[0][0][0] and a[0][0][1]!=b[0][0][1]
        for K in [0,1]:
            r=c['results_by_K'][str(K)];assert r['status']==expected_status[K] and r['stop_reason'] is None and r['max_expanded_units']==K and r['original_domain']==D and r['no_child_negative_to_parent_transfer'];counts[r['status']]+=1;byK[K][r['status']]+=1;questions+=1
            if r['status']=='POSSIBLE':
                positive+=1;key=dict(r['full_sparse_key']);assert len(key)==len(r['full_sparse_key'])==len(set(key.values()))==len(units) and set(key)==set(units) and all(1<=len(v)<=s['max_codeword_length'] and set(v)<=set(atoms) for v in key.values()) and sum(len(v)==2 for v in key.values())<=K and matches(key,s)
                if c['kind']=='DERIVED_SOURCEFREE_A3':assert literal(key,c['literal_spec'])
                w=r['witness'];partial=dict(w['bindings']);assert len(partial)==len(w['bindings'])==len(set(partial.values())) and all(key[u]==v for u,v in partial.items()) and len(w['chosen_input_row_indices'])==len(s['groups'])
                for group,i in zip(s['groups'],w['chosen_input_row_indices']):assert type(i) is int and 0<=i<len(group) and all(u in partial and partial[u]==v for u,v in group[i])
                unused=[u for u in units if u not in partial];assert w['unassigned_units']==unused and w['full_completion_count']==math.perm(D-len(partial),len(unused))
                if c['kind']=='DERIVED_SOURCEFREE_A3':
                    cylinder=[k for k in full if all(k[u]==v for u,v in partial.items())];assert len(cylinder)==w['full_completion_count'] and all(matches(k,s) for k in cylinder)
                assert r['parent_status']=='POSSIBLE'
            else:assert r['full_sparse_key'] is None and r['witness'] is None and r['negative_certificate'] and r['parent_status']=='NOT_INFERRED' and all(b['status']=='IMPOSSIBLE' for b in r['branches']) and len(r['branches'])==(1 if K==0 else len(units))
        models+=1
    assert time.monotonic()-start<1200;dump(out/'independent_audit_progress.json',dict(models=models,questions=questions,seconds=time.monotonic()-start))
assert models==10696 and questions==21392 and dict(counts)==summary['counts']
# Separate delayed control-generator diagnosis. Teacher order deviation disclosed.
oldmodels={m['model_id']:m for m in load('results/E610/v1/models.json')};newmodels={m['model_id']:m for m in load('results/E631/v1/models.json')};oldtruth={t['model_id']:t for t in load('results/E610/v1/control_truth_AUDIT_ONLY.json')};newtruth=load('results/E631/v1/control_truth_AUDIT_ONLY.json');modes={18:collections.Counter(),42:collections.Counter()};records=[]
for t in newtruth:
    old=oldtruth[t['source_teacher_model_id']];assert t['actual_key']==old['actual_key'];key=dict(t['actual_key']);n2=sum(len(v)==2 for v in key.values());assert n2 in [0,1] and all(len(v) in [1,2] for v in key.values());mode='ALL_UNARY' if n2==0 else 'EXACTLY_ONE_DOUBLE'
    for sample,teacher,s in [(18,old,oldmodels[old['model_id']]['spec']),(42,t,newmodels[t['model_id']]['spec'])]:
        assert set(key)==set(s['unit_inventory']) and len(key)==len(set(key.values())) and all(set(v)<=set(s['atom_alphabet']) for v in key.values()) and literal(key,s) and len(teacher['true_raws'])==len(s['observed_option_groups'])==sample and all(raw in group for raw,group in zip(teacher['true_raws'],s['observed_option_groups']));modes[sample][mode]+=1
        if sample==18:assert all(''.join(key[u] for u in word)==raw for word,raw in teacher['queries'])
        records.append(dict(model_id=teacher['model_id'],sample_groups=sample,mode=mode,singleton_units=len(key)-n2,double_units=n2,alphabet_size=len(s['atom_alphabet']),teacher_key_unchanged_across_samples=True))
assert all(dict(v)=={'ALL_UNARY':8,'EXACTLY_ONE_DOUBLE':8} for v in modes.values());dump(out/'control_generator_mode_audit.json',dict(status='pass_literal_keys_and_length_modes',records=records,counts_by_sample={str(k):dict(v) for k,v in modes.items()},not_a_general_mixed_length_control_curriculum=True,teacher_schema_preview_order_deviation='data/metadata/E637_teacher_schema_preview_deviation.json'))
dump(out/'independent_sparse_full_key_audit.json',dict(status='pass_all_supported_sparse_questions',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,models=models,questions=questions,fixtures=29,counts=dict(counts),by_K={str(k):dict(v) for k,v in byK.items()},full_key_literal_comparisons=comparisons,positive_certificates=positive,no_adapter_or_CSP_import=True,teacher_schema_preview_deviation_preserved=True,no_native_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',models=models,questions=questions,counts=dict(counts),seconds=time.monotonic()-start))
