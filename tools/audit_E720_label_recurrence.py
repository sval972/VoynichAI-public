from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
start=time.perf_counter();out=Path('results/E720/v1');reg=load('data/metadata/E720_preregistration.json')
for n in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E720_'+n+'.json')['bindings'])
with gzip.open('results/E719/v1/TRAIN_source_rows.jsonl.gz','rt',encoding='utf8') as f:rows=[json.loads(line) for line in f]
ready=load('results/E719/v1/readiness.json');pairs=load('results/E719/v1/pairs.json');selected=load('results/E719/v1/candidates.json')
labels=load(out/'labels.json');targets=load(out/'targets.json');assert set(targets)==set(reg['views'])
assert len(labels)==len(selected)==17
for l,p in zip(labels,selected):
    z=rows[p['source_indices']['ZL']];i=rows[p['source_indices']['IT']]
    assert l==dict(locus_id=p['locus_id'],word=z['strict_tokens'][0],page=p['page'],folio_group=p['folio_group'],split='train',role=p['role'],source_indices=p['source_indices'])
    assert z['strict_tokens']==i['strict_tokens'] and len(z['strict_tokens'])==1 and p['paired_single'] and p['role'] in ('Lf','Lp')
expected_indices={'PAIRED_EQUAL':[p['source_indices'] for p in pairs if p['paired_plain_equal'] and p['role'] in ('P0','P1')]}
for s in ('ZL','IT'):expected_indices[s+'_PLAIN']=[{s:i} for i,r in enumerate(rows) if r['source_id']==s and r['locus_type'] in ('P0','P1') and ready[i]['plain']]
for view,indices in expected_indices.items():
    assert [t['source_indices'] for t in targets[view]]==indices
    for t,index in zip(targets[view],indices):
        rr=[rows[i] for i in index.values()];r=rr[0]
        assert all(x['strict_tokens']==r['strict_tokens'] and x['locus_id']==r['locus_id'] and x['page']==r['page'] and x['split']=='train' for x in rr)
        assert t==dict(locus_id=r['locus_id'],tokens=r['strict_tokens'],page=r['page'],folio_group=r['folio_group'],split='train',role=r['locus_type'],source_indices=index)
        assert r['locus_type'] in ('P0','P1')
records=load(out/'records.json')
with gzip.open(out/'hits.jsonl.gz','rt',encoding='utf8') as f:hits=[json.loads(line) for line in f]
assert len(records)==51 and len(hits)==209
expected_hits=[];expected_records=[];regions=('OWN_PAGE','OTHER_FACE','OTHER_TRAIN')
for l in labels:
    for view in sorted(targets):
        # Exhaustive nested scan, independent of production's inverted index.
        areas={k:dict(hits=0,hit_indices=[],opportunities=dict(loci=0,tokens=0,pages=set(),groups=set())) for k in regions}
        for ti,t in enumerate(targets[view]):
            area='OWN_PAGE' if t['page']==l['page'] else 'OTHER_FACE' if t['folio_group']==l['folio_group'] else 'OTHER_TRAIN'
            a=areas[area];o=a['opportunities'];o['loci']+=1;o['tokens']+=len(t['tokens']);o['pages'].add(t['page']);o['groups'].add(t['folio_group'])
            for wi,word in enumerate(t['tokens']):
                if word!=l['word']:continue
                a['hits']+=1;a['hit_indices'].append(len(expected_hits))
                expected_hits.append(dict(label_locus=l['locus_id'],word=l['word'],view=view,region=area,target_index=ti,target_locus=t['locus_id'],target_page=t['page'],target_group=t['folio_group'],token_index=wi,source_indices=t['source_indices']))
        for a in areas.values():a['opportunities']['pages']=sorted(a['opportunities']['pages']);a['opportunities']['groups']=sorted(a['opportunities']['groups'])
        assert sum(a['opportunities']['tokens'] for a in areas.values())==sum(len(t['tokens']) for t in targets[view])
        expected_records.append(dict(label_locus=l['locus_id'],label_page=l['page'],label_group=l['folio_group'],word=l['word'],view=view,regions=areas,total_hits=sum(a['hits'] for a in areas.values())))
assert hits==expected_hits and records==expected_records
summary=load(out/'summary.json');assert summary['label_rows']==summary['distinct_label_spellings']==17
for view,ts in targets.items():
    rr=[r for r in records if r['view']==view];ss=summary['views'][view]
    assert ss['target_loci']==len(ts) and ss['target_tokens']==sum(len(t['tokens']) for t in ts)
    assert ss['target_pages']==len({t['page'] for t in ts}) and ss['target_groups']==len({t['folio_group'] for t in ts})
    assert ss['label_rows_with_any_hit']==sum(r['total_hits']>0 for r in rr)
    assert ss['distinct_label_spellings_with_any_hit']==len({r['word'] for r in rr if r['total_hits']})
    for region in regions:
        x=ss['regions'][region];hh=[h for h in hits if h['view']==view and h['region']==region]
        assert x==dict(label_rows_with_hit=len({h['label_locus'] for h in hh}),distinct_label_spellings_with_hit=len({h['word'] for h in hh}),label_weighted_matching_occurrences=len(hh),unique_matching_target_occurrences=len({(h['target_index'],h['token_index']) for h in hh}))
assert not summary['R1_all_own_page_paired'] and not summary['R2_all_anywhere_each_witness']
assert summary['R1_all_own_page_paired']==all(r['regions']['OWN_PAGE']['hits']>0 for r in records if r['view']=='PAIRED_EQUAL')
assert summary['R2_all_anywhere_each_witness']==all(r['total_hits']>0 for r in records if r['view'] in ('ZL_PLAIN','IT_PLAIN'))
perview={v:sorted(r['label_locus'] for r in records if r['view']==v and r['total_hits']) for v in targets}
assert len(perview['PAIRED_EQUAL'])==6 and perview['PAIRED_EQUAL']==perview['ZL_PLAIN']==perview['IT_PLAIN']
assert [summary['views'][v]['regions']['OWN_PAGE']['label_rows_with_hit'] for v in ('PAIRED_EQUAL','ZL_PLAIN','IT_PLAIN')]==[0,1,1]
receipt=load(out/'run_receipt.json');assert receipt['all_complete'] and receipt['fixtures']==14 and receipt['hit_records']==209 and receipt['records']==51
assert time.perf_counter()-start<reg['phase_seconds']
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=14,label_rows=17,distinct_label_spellings=17,view_region_records=51,exact_hit_coordinates=209,all_targets_and_opportunity_denominators_rebuilt=True,own_page_hit_labels={'PAIRED_EQUAL':0,'ZL_PLAIN':1,'IT_PLAIN':1},anywhere_hit_labels=perview,common_anywhere_hit_labels=6,R1=False,R2=False,no_protected_or_new_raw_source=True,seconds=time.perf_counter()-start,limits='Independent exhaustive occurrence scan and complete source-projection reconstruction; no physical role, semantic, population or independent manuscript claim.'))
print(load(out/'independent_audit.json'))
