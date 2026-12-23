from pathlib import Path
import sys,collections,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E656_'+n+'.json')['bindings'])
check_guard('E656_TRAIN_SHORT_CONTEXT_AUDIT_V2')
p=load('data/metadata/E656_preregistration.json');out=Path('results/E656/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(l) for l in f]
split=load('data/metadata/folio_split.json');raw={v:{} for v in p['views']}
for r in read('results/E030/v1/records.jsonl.gz'):
    if r.get('view') not in raw or r.get('split')!='train':continue
    assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
    assert r['locus_id'] not in raw[r['view']] and r['tokens'] and len(r['tokens'])==len(r['units'])==len(r['spans'])
    raw[r['view']][r['locus_id']]=r
refs=read('results/E596/v1/selected_token_references.jsonl.gz')
assert len(refs)==len({(r['view'],r['locus_id'],r['token_index']) for r in refs})
expectedrefs={(v,lid,i):dict(view=v,word=w,locus_id=lid,token_index=i,page=r['page'],folio_group=r['folio_group'],split='train') for v,rs in raw.items() for lid,r in rs.items() for i,w in enumerate(r['tokens'])}
assert expectedrefs=={(r['view'],r['locus_id'],r['token_index']):r for r in refs}
types=load('results/E596/v1/types_by_witness.json');membership=load('results/E596/v1/locus_membership.json')
for v in raw:
    assert set(types[v])=={w for r in raw[v].values() for w in r['tokens']}
    assert {(r['locus_id'],r['page'],r['folio_group']) for r in raw[v].values()}=={(r['locus_id'],r['page'],r['folio_group']) for r in membership[v]}
occ=read(out/'all_short_occurrences.jsonl.gz');got={(r['view'],r['locus_id'],r['token_index']):r for r in occ};assert len(occ)==len(got)
sourcefields=['view','locus_id','page','folio_group','split','tokens','units','spans','paragraph_start','paragraph_end','locus_type','locator','source_line_start','source_line_end','source_sha256']
shortkeys=set()
for v,rs in raw.items():
    for lid,r in rs.items():
        for i,w in enumerate(r['tokens']):
            if sum(1 for _ in w)!=1:continue
            key=(v,lid,i);shortkeys.add(key);o=got[key];n=len(r['tokens'])
            expected={k:r[k] for k in sourcefields}
            expected.update(token_index=i,word=w,position=('only' if n==1 else 'first' if i==0 else 'last' if i+1==n else 'interior'),token_units=r['units'][i],token_spans=r['spans'][i])
            assert o==expected
assert set(got)==shortkeys
summ=load(out/'context_summary.json')
for v,rs in raw.items():
    s=summ[v];vs=[o for o in occ if o['view']==v];words={w for r in rs.values() for w in r['tokens']}
    assert (s['tokens'],s['word_types'],s['loci'],s['folio_groups'],s['short_occurrences'],s['short_types'])==(sum(len(r['tokens']) for r in rs.values()),len(words),len(rs),len({r['folio_group'] for r in rs.values()}),len(vs),len({o['word'] for o in vs}))
    expectedtypes=[]
    for w in sorted({o['word'] for o in vs}):
        rows=[o for o in vs if o['word']==w];expectedtypes.append(dict(word=w,occurrences=len(rows),loci=sorted({o['locus_id'] for o in rows}),folio_groups=sorted({o['folio_group'] for o in rows}),locus_type_counts=dict(collections.Counter(o['locus_type'] for o in rows)),position_counts=dict(collections.Counter(o['position'] for o in rows)),paragraph_start_counts={'flagged_true':sum(o['paragraph_start'] for o in rows),'unmarked_unknown':sum(not o['paragraph_start'] for o in rows)},paragraph_end_counts={'flagged_true':sum(o['paragraph_end'] for o in rows),'unmarked_unknown':sum(not o['paragraph_end'] for o in rows)},P0_occurrence_pointers=[[o['locus_id'],o['token_index']] for o in rows if o['locus_type']=='P0']))
    assert s['types']==expectedtypes
    opportunities=[]
    for lid,r in rs.items():
        n=len(r['tokens'])
        for i,w in enumerate(r['tokens']):opportunities.append((r['locus_type'],'only' if n==1 else 'first' if i==0 else 'last' if i+1==n else 'interior',sum(1 for _ in w)==1))
    roles=sorted({o[0] for o in opportunities});pos=['first','interior','last','only'];joint=sorted({(o[0],o[1]) for o in opportunities})
    assert s['opportunities_by_role']==[dict(locus_type=k,all_tokens=sum(o[0]==k for o in opportunities),short_tokens=sum(o[2] for o in opportunities if o[0]==k)) for k in roles]
    assert s['opportunities_by_position']==[dict(position=k,all_tokens=sum(o[1]==k for o in opportunities),short_tokens=sum(o[2] for o in opportunities if o[1]==k)) for k in pos]
    assert s['opportunities_by_role_position']==[dict(locus_type=k[0],position=k[1],all_tokens=sum(o[:2]==k for o in opportunities),short_tokens=sum(o[2] for o in opportunities if o[:2]==k)) for k in joint]
    assert s['paragraph_false_means']=='unmarked_unknown_not_proven_nonboundary'
pairs=read(out/'all_pair_decisions.jsonl.gz');seen=set();statuses=collections.Counter();reasons=collections.Counter();supported=set()
v1,v2=p['views']
for d in pairs:
    lid=d['locus_id'];i=d['token_index'];assert (lid,i) not in seen;seen.add((lid,i));assert d['views']==[v1,v2]
    a=raw[v1].get(lid);b=raw[v2].get(lid);why=[]
    for name,r,view in [('left',a,v1),('right',b,v2)]:
        if r is None:why.append(name+'_locus_missing');assert d[name] is None
        elif i>=len(r['tokens']):why.append(name+'_position_missing');assert d[name] is None
        else:
            c=d[name];assert {k:c[k] for k in sourcefields}=={k:r[k] for k in sourcefields} and c['word']==r['tokens'][i] and c['token_index']==i and c['token_units']==r['units'][i] and c['token_spans']==r['spans'][i]
            n=len(r['tokens']);assert c['position']==('only' if n==1 else 'first' if i==0 else 'last' if i+1==n else 'interior')
            if len(r['tokens'][i])!=1:why.append(name+'_token_not_short')
    if a is not None and b is not None:
        if a['tokens']!=b['tokens']:why.append('full_token_lists_differ')
        for k in ['page','folio_group','locus_type','locator']:
            if a[k]!=b[k]:why.append(k+'_differs')
        if i<min(len(a['tokens']),len(b['tokens'])) and a['tokens'][i]!=b['tokens'][i]:why.append('literal_at_position_differs')
    assert d['reasons']==why and d['status']==('BLOCKED' if why else 'CORROBORATED_FULL_LOCUS')
    if not why:supported.add(d['left']['word'])
    statuses[d['status']]+=1;reasons.update(why)
assert seen=={(lid,i) for v,lid,i in shortkeys}
assert load(out/'pair_summary.json')==dict(positions=len(seen),status_counts=dict(statuses),block_reason_counts=dict(reasons),corroborated_types=sorted(supported))
assert load(out/'scientific_tests.json')['fixtures']==14 and load(out/'scientific_tests.json')['all_complete']
assert load(out/'execution.json')['status']=='COMPLETE'
e=load(out/'training_exposure.json');assert e['refs_verified']==len(refs) and e['no_new_protected_text_or_images'] and e['no_selection_exceptions_or_model_rerun']
dump(out/'independent_context_audit.json',dict(status='pass_literal_full_source_context_replay',all_complete=True,fixtures=14,all_refs_verified=len(refs),short_occurrences=len(occ),pair_positions=len(pairs),status_counts=dict(statuses),no_producer_import=True))
print(dict(status='AUDITED',short_occurrences=len(occ),pair_statuses=dict(statuses)))

