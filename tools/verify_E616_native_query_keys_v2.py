"""Independent all-cut relational join and layered code audit, no enumerator import."""
from pathlib import Path
import sys,gzip,json,math,itertools,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
start=time.monotonic()
for name in ['preregistration','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E616_'+name+'.json')['bindings'])
check_guard('E616_NATIVE_QUERY_ENUMERATION');out=Path('results/E616/v1');p=load('data/metadata/E616_preregistration.json')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};ledger={m['model_id']:m for m in load('results/E610/v1/model_augmentation_ledger.json')};questions=[q for q in read('results/E610/v1/questions.jsonl.gz') if q['positive_queries']];cases=read(out/'cases.jsonl.gz');renderers=load(out/'renderers.json');alphabets=load('results/E590/v1/alphabets.json');assert len(questions)==len(cases)==240
for source,a in alphabets.items():
    lines=[x.split() for x in Path(source).read_text(encoding='utf-8-sig').splitlines()[4:] if x.strip()];table=dict(lines);assert all(len(x)==2 for x in lines) and len(table)==len(lines) and sorted(table)==a['formal_labels'];assert renderers[source]=={a['label_to_atom'][x]:table[x] for x in a['formal_labels']}
for q,c in zip(questions,cases):
    m=ledger[q['model_id']];s=models[q['model_id']];assert c==dict(question_id=q['question_id'],model_id=q['model_id'],old_question_id=q['origin_E605_question_id'],kind='KNOWN_SUPPLIED' if m['kind']=='KNOWN' else 'NATIVE_FIXED_MAP',source=m['identity']['source'],direction=m['source_cell']['source_cell']['direction'] if m['source_cell'] else 'FORWARD_UNITS',view=m['identity']['view'],origin_refs=q['origin_refs'],spec=dict(unit_inventory=s['unit_inventory'],atom_alphabet=s['atom_alphabet'],max_codeword_length=s['max_codeword_length'],queries=q['positive_queries']))
ud_cache={}
def is_ud(k):
    vals=list(k.values())
    if len(vals)!=len(set(vals)):return False
    if not vals:return True
    sig=tuple(sorted(vals))
    if sig not in ud_cache:
        a=remainder_decision(vals);b=product_decide(vals,max_states=65536);assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable']==b['uniquely_decodable'];ud_cache[sig]=a['uniquely_decodable']
    return ud_cache[sig]
def cut_join(s):
    groups=[];L=s['max_codeword_length'];D=sum(len(s['atom_alphabet'])**n for n in range(1,L+1))
    if D<len(s['unit_inventory']):return set()
    for word,raw in s['queries']:
        n=len(word);d=len(raw)-n;rows=set()
        choices=[()] if L==1 and d==0 else itertools.combinations(range(n),d) if L==2 and 0<=d<=n else []
        for longer in choices:
            longer=set(longer);at=0;k={};bad=False
            for i,u in enumerate(word):
                length=2 if i in longer else 1;v=raw[at:at+length];at+=length
                if u in k and k[u]!=v:bad=True;break
                k[u]=v
            if not bad and at==len(raw) and len(k)==len(set(k.values())):rows.add(tuple(sorted(k.items())))
        groups.append(rows)
    states={()}
    for rows in sorted(groups,key=len):
        nxt=set()
        for before in states:
            a=dict(before)
            for row in rows:
                b=dict(row)
                if any(u in a and a[u]!=v for u,v in b.items()):continue
                k=dict(a,**{})
                k.update(b)
                if len(k)==len(set(k.values())):nxt.add(tuple(sorted(k.items())))
        states=nxt;assert len(states)<=100000 and time.monotonic()-start<1800
        if not states:break
    return states
teachers={t['model_id']:t for t in load('results/E610/v1/control_truth_AUDIT_ONLY.json')};priorordinary={c['question_id']:c for c in read('results/E614/v1/cases.jsonl.gz')};priorformal={load(x)['question_id']:load(x)['result'] for x in load('results/E608/v1/UD/summary.json')['decision_paths']};summary=load(out/'summary.json');counts=collections.Counter();keycounts=collections.Counter();profiles={};containment=0;projections=[];aliases=0
for path,c in zip(summary['decision_paths'],cases):
    row=load(path);assert row['question_id']==c['question_id'] and row['model_id']==c['model_id'];s=c['spec'];r=row['query_result'];expected=cut_join(s);actual={tuple(map(tuple,b)) for b in r['bindings']};assert r['enumeration_complete'] and r['status']=='COMPLETE' and r['stop_reason'] is None and actual==expected and len(actual)==len(r['bindings'])==r['partial_keys'];queried=sorted({u for w,raw in s['queries'] for u in w});unused=[u for u in s['unit_inventory'] if u not in queried];D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));per=math.perm(D-len(queried),len(unused));assert r['queried_units']==queried and r['unassigned_units']==unused and r['original_domain']==D and r['unrestricted_completions_per_partial_key']==per and r['unrestricted_full_completion_count']==r['unrestricted_full_completion_count_lower_bound']==len(actual)*per;fresh=sorted(set(s['atom_alphabet'])-{a for w,raw in s['queries'] for a in raw});R=renderers[c['source']];fs=0;rs=0;extensions=0
    assert len(row['keys'])==len(actual)
    for index,krow in enumerate(row['keys']):
        assert krow['key_index']==index and krow['bindings']==r['bindings'][index];key=dict(krow['bindings']);assert set(key)==set(queried) and len(key)==len(set(key.values())) and all(1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for v in key.values()) and all(''.join(key[u] for u in w)==raw for w,raw in s['queries']);formal=is_ud(key);rendered={u:''.join(R[a] for a in (v[::-1] if c['direction']=='REVERSED_UNITS' else v)) for u,v in key.items()};assert krow['rendered_bindings']==[[u,rendered[u]] for u in sorted(rendered)];visible=is_ud(rendered);assert krow['formal_decision']['uniquely_decodable']==formal and krow['rendered_decision']['uniquely_decodable']==visible;fs+=formal;rs+=visible;aliases+=len(rendered)!=len(set(rendered.values()))
        ext=krow['formal_full_extension']
        if formal and len(fresh)>=len(unused):
            assert ext;full=dict(ext['one_full_formal_UD_key']);assert len(full)==len(ext['one_full_formal_UD_key'])==len(set(full.values()))==len(s['unit_inventory']) and set(full)==set(s['unit_inventory']) and all(full[u]==v for u,v in key.items()) and all(full[u] in fresh for u in unused) and is_ud(full);assert ext['fresh_singleton_UD_completion_lower_bound']==math.perm(len(fresh),len(unused));extensions+=1
        else:assert ext is None
    fa='POSSIBLE' if extensions else 'IMPOSSIBLE' if not fs else 'UNKNOWN_CENSORED';vs='SOME_RENDERED_UD_QUERY_KEYS' if rs else 'ALL_QUERY_KEYS_RENDERED_NONUD' if actual else 'NO_ORDINARY_KEY';assert row['formal_UD_answer']==fa and row['rendered_necessary_condition']==vs and r['ordinary_answer']==('POSSIBLE' if actual else 'IMPOSSIBLE');counts['questions']+=1;keycounts['partial_keys']+=len(actual);keycounts['formal_UD_partial_keys']+=fs;keycounts['rendered_UD_partial_keys']+=rs
    if c['kind']=='KNOWN_SUPPLIED':
        full=dict(teachers[c['model_id']]['actual_key']);assert all(''.join(full[u] for u in w)==raw for w,raw in s['queries']) and tuple((u,full[u]) for u in queried) in actual
        if is_ud(full):assert fa=='POSSIBLE'
        group='KNOWN_SUPPLIED'
    else:
        ids={ref['proposal_id'] for ref in c['origin_refs'] if ref.get('proposal_id')};assert len(ids)==1;group=next(iter(ids));old=priorordinary[c['old_question_id']]
        for v in old['positive_variants']:
            key=dict(v['bindings']);assert set(queried)<=set(key) and tuple((u,key[u]) for u in queried) in actual;containment+=1
        if priorformal[c['old_question_id']]['status']=='POSSIBLE':assert fa=='POSSIBLE'
    prof=profiles.setdefault(group,dict(questions=0,ordinary=collections.Counter(),formal_UD=collections.Counter(),rendered=collections.Counter(),partial_keys=0,formal_UD_partial_keys=0,rendered_UD_partial_keys=0));prof['questions']+=1;prof['ordinary'][r['ordinary_answer']]+=1;prof['formal_UD'][fa]+=1;prof['rendered'][vs]+=1;prof['partial_keys']+=len(actual);prof['formal_UD_partial_keys']+=fs;prof['rendered_UD_partial_keys']+=rs;projections.append(dict(question_id=c['question_id'],old_question_id=c['old_question_id'],model_id=c['model_id'],kind=c['kind'],map_id=group,source=c['source'],direction=c['direction'],ordinary=r['ordinary_answer'],formal_UD=fa,rendered_necessary=vs,partial_keys=len(actual),formal_UD_partial_keys=fs,rendered_UD_partial_keys=rs))
assert counts['questions']==summary['processed']==240 and dict(keycounts)==summary['key_counts'] and all(v['questions']==(16 if k=='KNOWN_SUPPLIED' else 32) for k,v in profiles.items());savegz(out/'profiles_AUDIT_DERIVED.jsonl.gz',projections);dump(out/'independent_native_query_key_audit.json',dict(status='pass_complete_native_equation_keys_and_layered_decodability',P1=True,P2=True,P3=True,P4=True,P5=True,questions=240,native=224,known=16,fixtures=14,key_counts=dict(keycounts),map_profiles=profiles,all_native_prior_ordinary_keys_contained=containment,rendered_alias_partial_keys=aliases,distinct_dual_UD_codeword_sets=len(ud_cache),all_native_old_formal_positives_preserved=True,all_known_teachers_contained=True,no_enumerator_producer_or_dictionary_solver_import=True,all_key_sets_and_counts_complete=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_NATIVE_QUERY_KEYS',questions=240,keys=dict(keycounts),profiles={k:dict(formal=v['formal_UD'],rendered=v['rendered']) for k,v in profiles.items()}))
