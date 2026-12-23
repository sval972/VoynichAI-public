"""Independent literal/source replay; no production label predicate imported."""
from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.ivtff import parse_ivtff,folio_group
reg=load('data/metadata/E351_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
O=Path('results/E351/v1'); rows=load(O/'selected_page_line_ledger.json'); pairs=load(O/'paired_label_ledger.json'); summary=load(O/'summary.json'); split=load('data/metadata/folio_split.json')
raws={s:Path(p).read_text(encoding='utf-8-sig').splitlines() for s,p in (('ZL','data/raw/transcriptions/ZL3b-n.txt'),('IT','data/raw/transcriptions/IT2a-n.txt'))}
lookup={}; clear={}
for row in rows:
    s=row['source_id']; page=row['page']; assert page in reg['allowed_pages'] and row['split']==split[folio_group(page)]['split']=='train'
    original='\n'.join(raws[s][row['source_line_start']-1:row['source_line_end']]); assert original==row['raw_source_lines']
    header=raws[s][0]; page_header=next(x for x in raws[s] if x.startswith('<'+page+'>'))
    replay,_=parse_ivtff(header+'\n'+page_header+'\n'+original+'\n',s,row['source_sha256']); assert len(replay)==1
    for k in ('raw_text','text_without_comments','strict_tokens','boundaries','flags','inline_annotations','locator','locus_type'): assert replay[0][k]==row[k],k
    key=(s,row['locus_id']); assert key not in lookup and row['transcriber'] in ('',None); lookup[key]=row
    clear[key]=(not row['invalid_locus'] and row['locator'] not in '=~&/' and row['locus_type']=='Lz' and not row['flags'] and not row['inline_annotations'] and row['strict_tokens'] is not None and len(row['strict_tokens'])==1 and not row['boundaries'])
expected=load('results/E349/v1/shared_locus_records.json'); assert set(lookup)=={(s,m['locus_id']) for s in ('ZL','IT') for m in expected}
counts=collections.Counter(); page_counts={p:collections.Counter() for p in reg['allowed_pages']}
assert {r['locus_id'] for r in pairs}=={r['locus_id'] for r in expected if r['locus_type']=='Lz'}
for p in pairs:
    z=lookup[('ZL',p['locus_id'])]; i=lookup[('IT',p['locus_id'])]; both=clear[('ZL',p['locus_id'])] and clear[('IT',p['locus_id'])]; equal=z['text_without_comments']==i['text_without_comments']; category='clear_equal' if both and equal else ('clear_disagree' if both else 'not_both_clear_single')
    assert (both,equal,category)==(p['both_clear_single'],p['literal_equal'],p['category']); assert p['ZL_raw_text']==z['raw_text'] and p['IT_raw_text']==i['raw_text']
    counts['labels']+=1; counts['both_clear_single']+=both; counts['clear_equal']+=both and equal; counts[category]+=1
    page_counts[p['page']]['labels']+=1; page_counts[p['page']]['both_clear_single']+=both; page_counts[p['page']]['clear_equal']+=both and equal; page_counts[p['page']][category]+=1
assert counts['labels']==194 and len(rows)==438
for k in ('both_clear_single','clear_equal'): assert summary[k]==counts[k]
for page,c in page_counts.items():
    for k in ('labels','both_clear_single','clear_equal'): assert summary['pages'][page][k]==c[k]
assert summary['gates']['G3']==('PASS' if counts['both_clear_single']*10>=194*9 else 'FAIL')
assert summary['gates']['G4']==('PASS' if counts['clear_equal']*5>=194*4 else 'FAIL')
assert summary['joint_readiness']==all(summary['gates'][g]=='PASS' for g in ('G3','G4'))
out=O/'independent_validation.json'; assert not out.exists(); dump(out,dict(status='pass',original_source_line_replays=len(rows),complete_label_pairs=len(pairs),all_uncertainties_and_disagreements_retained=True,not_independent_handwriting_reading=True,no_protected_text_parsed=True))
print('E351 independent source/literal readiness audit PASS')
