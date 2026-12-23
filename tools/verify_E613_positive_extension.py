"""Independent complete literal-key oracle for both extension families.

No extension adapter, dictionary compiler, solver or producer import. Global
UD truth uses qualified prefix-path product, not adapter remainder code.
"""
from pathlib import Path
import sys,gzip,json,itertools,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E569_product_automaton_oracle import decide as product_decide
for p in ['data/metadata/E613_preregistration.json','data/metadata/E613_input_freeze.json','data/metadata/E613_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E613_POSITIVE_CONSTRAINT_EXTENSION_MATRIX');p=load('data/metadata/E613_preregistration.json');out=Path('results/E613/v1');start=time.monotonic()
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:yield json.loads(line)
def decisions(eid):
    for path in load('results/'+eid+'/v1/summary.json')['decision_batches']:yield from read(path)
queries=list(read('results/E598/v1/queries.jsonl.gz'));models={eid:{m['model_id']:m for m in load('results/'+eid+'/v1/models.json')} for eid in ['E598','E606']};domains={};families={};extensions={};current_eid=None;current_model=None;old_results=None;counts=collections.Counter();phase_counts={};by_truth={};processed=0;positive=0;negative=0;unknown=0
def domain(alphabet):
    signature=tuple(alphabet)
    if signature in domains:return domains[signature]
    values=[''.join(v) for size in [1,2] for v in itertools.product(alphabet,repeat=size)];keys=list(itertools.permutations(range(len(values)),3));index={key:i for i,key in enumerate(keys)};all_mask=(1<<len(keys))-1;UD={}
    for combo in itertools.combinations(range(len(values)),3):
        r=product_decide([values[i] for i in combo]);assert r['status']=='COMPLETE';UD[combo]=r['uniquely_decodable']
    ud_mask=0;unit_masks=[[0]*len(values) for u in range(3)]
    for ki,key in enumerate(keys):
        bit=1<<ki
        if UD[tuple(sorted(key))]:ud_mask|=bit
        for u,value in enumerate(key):unit_masks[u][value]|=bit
    result=dict(values=values,keys=keys,index=index,all_mask=all_mask,UD_mask=ud_mask,unit_masks=unit_masks);domains[signature]=result;return result
for path in load(out/'summary.json')['decision_batches']:
    for row in read(path):
        eid='E598' if processed<559770 else 'E606';old_family='ORDINARY' if eid=='E598' else 'FORMAL_UD';qid=(processed%559770)//2;target_family='ORDINARY' if processed%2==0 else 'FORMAL_UD';q=queries[qid]
        if current_eid!=eid:
            if old_results is not None:assert next(old_results,None) is None
            current_eid=eid;old_results=decisions(eid);current_model=None
        if processed%2==0:old=next(old_results);assert old['query_id']==qid and old['model_id']==q['model_id']
        m=models[eid][q['model_id']];s=m['spec'];assert s['unit_inventory']==[0,1,2] and s['max_codeword_length']==2;alphabet=s['atom_alphabet'];d=domain(alphabet);values=d['values'];keys=d['keys'];words=sorted(set(map(tuple,s['plaintext_words'])));family_key=(eid,m['mode'],m['profile']);a,b=alphabet[:2];universe=[a,b,a+a,a+b,b+a,b+b];added=[universe[i] for i in range(6) if (1+qid%63)&(1<<i)];groups=s['observed_option_groups']+[added];qs=list(q['constraints']);raws=sorted(set(itertools.chain.from_iterable(groups)),key=lambda raw:(len(raw),raw))
        if qid%2:qs.append([list(words[qid%len(words)]),raws[(qid//7)%len(raws)]])
        if family_key not in families:
            masks={(word,raw):0 for word in words for raw in universe}
            for ki,key in enumerate(keys):
                bit=1<<ki
                for word in words:
                    raw=''.join(values[key[u]] for u in word)
                    if raw in universe:masks[word,raw]|=bit
            raw_masks={raw:0 for raw in universe}
            for (word,raw),mask in masks.items():raw_masks[raw]|=mask
            families[family_key]=(masks,raw_masks)
        masks,raw_masks=families[family_key]
        if current_model!=q['model_id']:
            current_model=q['model_id'];fitting=d['all_mask']
            for group in s['observed_option_groups']:
                union=0
                for raw in group:union|=raw_masks[raw]
                fitting&=union
        old_allowed=fitting
        for word,raw in q['constraints']:old_allowed&=masks[tuple(word),raw]
        old_truth=old_allowed if old_family=='ORDINARY' else old_allowed&d['UD_mask'];assert old['result']['status']==('POSSIBLE' if old_truth else 'IMPOSSIBLE');target_allowed=fitting
        for group in groups:
            union=0
            for raw in group:union|=raw_masks[raw]
            target_allowed&=union
        for word,raw in qs:target_allowed&=masks[tuple(word),raw]
        target_truth=target_allowed if target_family=='ORDINARY' else target_allowed&d['UD_mask'];r=row['result'];status=r['status'];assert row['source_experiment']==eid and row['query_id']==qid and row['model_id']==q['model_id'] and row['target_family']==target_family and r['premise_id']==eid+':'+str(qid) and r['premise_status']==old['result']['status'] and r['premise_family']==old_family and r['target_family']==target_family and r['no_fresh_solver_call'];counts[status]+=1;phase_counts.setdefault(eid+':'+target_family,collections.Counter())[status]+=1;by_truth.setdefault(status,collections.Counter())['POSSIBLE' if target_truth else 'IMPOSSIBLE']+=1
        if status=='IMPOSSIBLE':
            negative+=1;assert not target_truth and old['result']['status']=='IMPOSSIBLE' and not (old_family=='FORMAL_UD' and target_family=='ORDINARY') and r['witness'] is None and r['reason']=='COMPLETED_NEGATIVE_PREFIX_EXTENSION';assert r['negative_certificate']==dict(rule='ADDED_POSITIVE_CONSTRAINTS',ordinary_negative_implies_formal_UD_negative=old_family=='ORDINARY' and target_family=='FORMAL_UD')
        elif status=='POSSIBLE':
            positive+=1;assert target_truth and old['result']['status']=='POSSIBLE' and r['negative_certificate'] is None;w=r['witness'];key=dict(w['bindings']);oldkey=dict(old['result']['witness']['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set([0,1,2]) and all(v in values and oldkey[u]==v for u,v in key.items());fresh=tuple(sorted(set(alphabet)-set(''.join(raws))));signature=(family_key,tuple(sorted(key.items())),fresh)
            if signature not in extensions:
                ext=d['all_mask']
                for u,value in key.items():ext&=d['unit_masks'][u][values.index(value)]
                unused=[u for u in [0,1,2] if u not in key];fresh_mask=0
                if len(fresh)>=len(unused):
                    for assigned in itertools.permutations(fresh,len(unused)):
                        full=dict(key);full.update(zip(unused,assigned));fresh_mask|=1<<d['index'][tuple(values.index(full[u]) for u in [0,1,2])]
                extensions[signature]=(ext,fresh_mask)
            ext,fresh_mask=extensions[signature];unused=[u for u in [0,1,2] if u not in key];assert ext and not ext&~target_allowed and ext.bit_count()==w['full_completion_count']==math.perm(len(values)-len(key),len(unused)) and w['unassigned_units']==unused;certain=[[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda v:(len(v),v))) for i,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for g in groups];assert all(certain) and certain==w['certain_option_lexical_witness_indices'];needed={u for g in certain for option,i in g for u in words[i]}|{u for word,raw in qs for u in word};assert needed==set(key)
            if target_family=='FORMAL_UD':
                assert fresh_mask and not fresh_mask&~target_truth and fresh_mask.bit_count()==w['fresh_singleton_UD_completion_lower_bound']==math.perm(len(fresh),len(unused));assert w['formal_UD_partial_key'] and w['full_completion_count_is_unrestricted_positive_not_UD_count'] and w['UD_fresh_singleton_family_not_all_UD_keys'];full=dict(w['one_full_formal_UD_key']);assert len(full)==3 and len(set(full.values()))==3 and all(full[u]==v for u,v in key.items()) and all(full[u] in fresh for u in unused) and fresh_mask>>d['index'][tuple(values.index(full[u]) for u in [0,1,2])]&1
        else:unknown+=1;assert status=='NEEDS_SEARCH' and r['witness'] is None and r['negative_certificate'] is None and r['reason']
        processed+=1
    assert time.monotonic()-start<=p['audit_seconds'];dump(out/'independent_audit_progress.json',dict(processed=processed,seconds=time.monotonic()-start))
summary=load(out/'summary.json');assert processed==summary['processed'] and dict(counts)==summary['counts'] and {k:dict(v) for k,v in phase_counts.items()}==summary['phase_counts'];assert 'Ran 12 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');complete=processed==1119540;dump(out/'independent_full_key_extension_audit.json',dict(status='pass_exact_positive_extension_and_family_direction_audit',P1=True,P2=True,P3=True,P4=complete,P5=True,questions=processed,registered=1119540,counts=dict(counts),phase_counts={k:dict(v) for k,v in phase_counts.items()},derived_status_vs_exhaustive_truth={k:dict(v) for k,v in by_truth.items()},positive_completion_families=positive,negative_prefix_implications=negative,needs_search_not_exclusion=unknown,all_complete=complete,no_adapter_compiler_solver_or_producer_import=True,UD_oracle='E569_PREFIX_PATH_PRODUCT',source_free_only=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_EXTENSION',complete=complete,questions=processed,counts=dict(counts)))
