from pathlib import Path
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz

reg=load('data/metadata/E349_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
split=load('data/metadata/folio_split.json'); folds=load('data/metadata/E005_development_folds.json')['folds']
expected=[]; keys=set(); allowed=set('codes effective_variables fold folio_group locus_id locus_type origins page page_header page_header_line page_variables source source_line source_sha256 split states transcriber'.split())
with gzip.open('results/E007/v1/metadata_loci.jsonl.gz','rt',encoding='utf-8') as f:
    for line in f:
        r=json.loads(line); assert set(r)<=allowed
        assert r['split']=='train'==split[r['folio_group']]['split'] and r['page'] in split[r['folio_group']]['pages'] and r['fold']==folds[r['folio_group']]
        key=(r['source'],r['locus_id'],r['transcriber']); assert key not in keys; keys.add(key)
        if r['states']['I']=='known' and r['codes']['I']=='Z': expected.append(r)
O=Path('results/E349/v1'); assert readgz(O/'zodiac_metadata_rows.jsonl.gz')==expected
sources=sorted(load('data/metadata/E007_annotation_definitions.json')['source_versions']); supports={}
for s in sources:
    records=[r for r in expected if r['source']==s]; types={}
    for r in records: types[r['locus_type']]=types.get(r['locus_type'],0)+1
    supports[s]=dict(loci=len(records),pages=sorted(set(r['page'] for r in records)),physical_groups=sorted(set(r['folio_group'] for r in records)),locus_types=dict(sorted(types.items())),L_type_candidate_groups=sorted(set(r['folio_group'] for r in records if r['locus_type'][:1]=='L')),fold_groups={str(f):sorted(set(r['folio_group'] for r in records if r['fold']==f)) for f in range(5)})
assert supports==load(O/'source_support.json')
eligible=set(r['group'] for r in load('results/E329/v1/group_eligibility.json') if r['eligible_train'])
zl=[r for r in expected if r['source']=='ZL']; it=[r for r in expected if r['source']=='IT']; matches={}
for a in zl:
    for b in it:
        if (a['page'],a['locus_id'],a['locus_type'])==(b['page'],b['locus_id'],b['locus_type']):
            assert a['folio_group']==b['folio_group'] and a['fold']==b['fold']; key=(a['page'],a['locus_id'],a['locus_type']); matches.setdefault(key,[]).append((a,b))
shared=[]
for key,pairs in sorted(matches.items()):
    a,b=pairs[0]; group=a['folio_group']; trans={s:sorted(set(p[i]['transcriber'] or '' for p in pairs)) for i,s in enumerate(('ZL','IT'))}
    shared.append(dict(page=key[0],locus_id=key[1],locus_type=key[2],physical_group=group,fold=a['fold'],L_type_candidate=key[2][:1]=='L',E329_eligible=group in eligible,source_transcribers=trans))
assert shared==load(O/'shared_locus_records.json')
summary=load(O/'summary.json'); groups=sorted(set(r['physical_group'] for r in shared if r['L_type_candidate'])); retained=sorted(set(groups)&eligible)
assert summary['original_TRAIN_shared_L_groups']==groups and summary['E329_eligible_shared_L_groups']==retained and summary['all_shared_zodiac_loci']==len(shared)
assert summary['G2']==(len(groups)>=2) and summary['G3']==(len(retained)>=2) and summary['gates']==dict(G1='PASS',G2='PASS' if len(groups)>=2 else 'FAIL',G3='PASS' if len(retained)>=2 else 'FAIL')
assert summary['E329_eligible_groups_unchanged']==sorted(eligible) and summary['no_native_text_or_images_read'] and summary['no_word_meanings_or_anchor'] and summary['exposed_development_metadata']
fixtures=load(O/'fixtures.json'); assert fixtures==dict(tests=8,failures=0,errors=0)
dump(O/'independent_validation.json',dict(status='pass',all_input_metadata_rows=len(keys),zodiac_metadata_rows=len(expected),source_summaries=len(sources),shared_locus_records=len(shared),independent_direct_pairing_not_production_import=True,no_native_content=True))
print(dict(status='independent_metadata_pass',sources=len(sources),rows=len(expected),shared=len(shared)))
