from pathlib import Path
import sys,json,itertools,re,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E668_independent_origin import verify_origin
from tools.E669_inventory_tables import Inventory
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','provenance_freeze']:verify_bindings(load('data/metadata/E669_'+n+'.json')['bindings'])
check_guard('E669_ALL_TRAIN_PROVENANCE');out=Path('results/E669/v1/PROVENANCE');s=load(out/'summary.json');assert s['status']=='COMPLETE' and load(out/'fixtures.json')==dict(passed=True,tests=12)
split=load('data/metadata/folio_split.json');old={(r['view'].split('|')[0],r['locus_id']):r for r in read('results/E030/v1/eligibility.jsonl.gz') if r['view'].endswith('|strict-v1')};retained={(r['view'].split('|')[0],r['locus_id']):r for r in read('results/E030/v1/records.jsonl.gz') if r['view'].endswith('|strict-v1')}
def sources():
    with Path('data/processed/loci.jsonl').open(encoding='utf8') as f:
        for line in f:
            r=json.loads(line)
            if r['split']=='train' and r['source_id'] in ['ZL','IT']:yield r
table=Inventory();seen=set();groups=set();pages=set();segments=0;start=time.monotonic()
for r,e in itertools.zip_longest(sources(),read(out/'all_train_origins.jsonl.gz')):
    assert r is not None and e is not None and e['source_record']==r
    assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
    k=(r['source_id'],r['locus_id']);assert k not in seen;seen.add(k);groups.add(r['folio_group']);pages.add(r['page'])
    d=e['origin_ledger'];legacy=verify_origin(r['raw_text'],d)
    for field in legacy:assert legacy[field]==r[field],field
    blocks=[]
    if r['alphabet']!='Eva-':blocks.append('NON_EVA_ALPHABET')
    if r['locus_type'] not in ['P0','P1']:blocks.append('NON_P0P1')
    if r['invalid_locus']:blocks.append('INVALID_LOCUS')
    blocks.extend(f for f in ['linked_fragment','truncated','drawing_interruption'] if f in set(r['flags'])|set(r['line_analysis_exclusions']))
    eligible=old[k]['eligible'];assert eligible==(k in retained)
    if eligible:assert retained[k]['tokens']==r['segments']==r['strict_tokens'] and not r['line_analysis_exclusions']
    descriptors=[]
    for i,seg in enumerate(d['segments']):
        raw=r['raw_text'][seg['between_raw_start']:seg['between_raw_end']]
        core=bool(re.fullmatch('[abcdefghijklmnopqrstuvxyz]+',raw)) and raw==seg['text']
        kinds={seg['left_origin_kind'],seg['right_origin_kind']};dot=core and kinds=={'SOURCE_PERIOD'};edge=core and kinds<={'SOURCE_PERIOD','LOCUS_EDGE'}
        descriptors.append(dict(segment_index=i,RAW_DOT_INTERIOR=bool(dot),CONSERVATIVE_P0P1_LOCAL=bool(dot and not blocks),CONSERVATIVE_P0P1_EDGE_SENSITIVITY=bool(edge and not blocks),OLD_STRICT_INTERIOR=bool(eligible and i in range(1,len(d['segments'])-1))))
    desc=dict(global_blocks=blocks,old_strict_eligible=eligible,segments=descriptors);assert desc==e['descriptors'];table.add(r,d,desc);segments+=len(descriptors)
    if time.monotonic()-start>600:raise TimeoutError('Audit phase cap')
assert set(old)==seen and s['records']==len(seen) and s['segments']==segments and s['tables']==table.value()
ex=load(out/'training_exposure.json');assert ex['record_keys']==[list(k) for k in sorted(seen)] and ex['folio_groups']==sorted(groups) and ex['pages']==sorted(pages)
dump(out/'independent_audit.json',dict(all_complete=True,records=len(seen),segments=segments,strict_retained_loci=len(retained),P1='PASS',P2='PASS',P3='PASS',no_selector_or_sidecar_producer_import=True,all_source_rows_and_legacy_fields_replayed=True,seconds=time.monotonic()-start));print(dict(records=len(seen),segments=segments,seconds=time.monotonic()-start))
