from pathlib import Path
import sys,itertools,re,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E669_inventory_tables import Inventory
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','provenance_freeze','amendment_v2','code_v2_freeze','descriptors_v2_freeze']:verify_bindings(load('data/metadata/E669_'+n+'.json')['bindings'])
check_guard('E669_CORRECTED_DESCRIPTORS');out=Path('results/E669/v2/DESCRIPTORS');s=load(out/'summary.json');assert s['status']=='COMPLETE' and load(out/'fixtures.json')==dict(passed=True,tests=15)
table=Inventory();n=0;changes=collections.Counter();start=time.monotonic()
for i,(e,x) in enumerate(itertools.zip_longest(read('results/E669/v1/PROVENANCE/all_train_origins.jsonl.gz'),read(out/'all_train_descriptors.jsonl.gz'))):
    assert e is not None and x is not None;r=e['source_record'];d=e['origin_ledger'];assert x['v1_record_index']==i and x['source_id']==r['source_id'] and x['locus_id']==r['locus_id'] and r['split']=='train'
    # Independently test exact documented witness/header pairs, rather than a generic EVA label.
    allowed=(r['source_id'],r['alphabet']) in [('ZL','Eva-'),('IT','EvaT')]
    blocks=[] if allowed else ['SOURCE_ALPHABET_MISMATCH']
    if r['locus_type'] not in ['P0','P1']:blocks.append('NON_P0P1')
    if r['invalid_locus']:blocks.append('INVALID_LOCUS')
    blocks.extend(f for f in ['linked_fragment','truncated','drawing_interruption'] if f in set(r['flags'])|set(r['line_analysis_exclusions']))
    old=e['descriptors'];descs=[]
    for j,seg in enumerate(d['segments']):
        raw=r['raw_text'][seg['between_raw_start']:seg['between_raw_end']];core=bool(re.fullmatch('[abcdefghijklmnopqrstuvxyz]+',raw)) and raw==seg['text'];kinds={seg['left_origin_kind'],seg['right_origin_kind']}
        desc=dict(segment_index=j,RAW_DOT_INTERIOR=bool(core and kinds=={'SOURCE_PERIOD'}),CONSERVATIVE_P0P1_LOCAL=bool(core and kinds=={'SOURCE_PERIOD'} and not blocks),CONSERVATIVE_P0P1_EDGE_SENSITIVITY=bool(core and kinds<={'SOURCE_PERIOD','LOCUS_EDGE'} and not blocks),OLD_STRICT_INTERIOR=old['segments'][j]['OLD_STRICT_INTERIOR'])
        for key in ['RAW_DOT_INTERIOR','OLD_STRICT_INTERIOR']:assert desc[key]==old['segments'][j][key]
        if r['source_id']=='ZL':assert desc==old['segments'][j]
        for key in ['CONSERVATIVE_P0P1_LOCAL','CONSERVATIVE_P0P1_EDGE_SENSITIVITY']:
            if desc[key]!=old['segments'][j][key]:assert r['source_id']=='IT' and desc[key];changes[key]+=1
        descs.append(desc)
    expected=dict(global_blocks=blocks,old_strict_eligible=old['old_strict_eligible'],segments=descs);assert x['descriptors']==expected;table.add(r,d,expected);n+=1
    if time.monotonic()-start>600:raise TimeoutError('Audit cap')
assert n==5464==s['records'] and s['tables']==table.value()
dump(out/'independent_audit.json',dict(all_complete=True,records=n,fixtures=15,changes_from_v1=dict(changes),exact_ZL_parity=True,raw_dot_and_old_strict_parity=True,no_selector_import=True,original_source_ledgers_unchanged=True,seconds=time.monotonic()-start));print(dict(records=n,changes=dict(changes)))
