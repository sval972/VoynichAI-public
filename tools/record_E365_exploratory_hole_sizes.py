from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E365_preregistration.json');records=[]
for d in reg['printed_records']:
    src=f'results/E365/v1/printed_t{d["threshold"]}_c{d["connectivity"]}.json';data=load(src)
    for vowel in reg['vowel_labels']:
        owner=reg['printed_labels'].index(vowel);sizes=sorted([h['area'] for c in data['components'] if c['area_retained'] and c['owner']==owner for h in c['holes']],reverse=True)
        records.append(dict(role='printed_vowel',label=vowel,threshold=d['threshold'],connectivity=d['connectivity'],source=src,source_sha256=sha(src),all_hole_areas_descending=sizes,one_pixel_holes=sizes.count(1)))
for t in reg['thresholds']:
    for conn in reg['connectivities']:
        src=f'results/E365/v1/word_t{t}_c{conn}.json';data=load(src);holes=[m for m in data['mask_modes'] if m['kind']=='ALL_INK'][0]['holes'];sizes=sorted([h['area'] for h in holes],reverse=True)
        records.append(dict(role='historical_word',threshold=t,connectivity=conn,source=src,source_sha256=sha(src),all_hole_areas_descending=sizes,one_pixel_holes=sizes.count(1)))
p=Path('logs/E365_exploratory_hole_area_diagnostic.json');assert not p.exists();dump(p,dict(postoutcome_exploratory=True,no_new_source_processing_or_views=True,no_new_filter_or_gate_regrading=True,records=records));print([r for r in records if r['role']=='historical_word' and r['connectivity']==8])
