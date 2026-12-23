from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.supplied_alias_extension import extend_unmapped
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','bridge_code_freeze']:verify_bindings(load('data/metadata/E680_'+n+'.json')['bindings'])
verify_bindings(load('data/metadata/E679_code_freeze.json')['bindings']);verify_bindings(load('data/metadata/E679_comparison_output_v2_freeze.json')['bindings']);check_guard('E680_ALIAS_EXTENSION_QUALIFICATION');assert load('results/E680/v1/QUALIFICATION/summary.json')['all_complete'];base=load('results/E676/v1/ASSOCIATION_V2/supplied_bridge.json');rows=load('results/E676/v1/ASSOCIATION_V2/source_key_rows.json');aliases=load('results/E679/v1/COMPARISON_V2/qualified_program_aliases.json');units=read('results/E679/v1/FONTS_V2/all_used_units.jsonl.gz');extended=extend_unmapped(base,rows,aliases,units);key={}
for old,new in zip(base['entries'],extended['entries'],strict=True):
    if old['status']!='UNMAPPED_PUBLISHED_KEY_GLYPH':assert old==new
    assert old['source_pair']==new['source_pair']
    if new['status']=='RECONSTRUCTED_SUPPLIED_VALUES':
        name=new['source_pair']['code_label'];assert name not in key;key[name]=new['supplied_values']
assert extended['unqualified_key_rows']==base['unqualified_key_rows']==[2,17,23]
out=Path('results/E680/v1/BRIDGE');out.mkdir(exist_ok=False);dump(out/'supplied_bridge.json',extended);dump(out/'supplied_code_relation.json',key);dump(out/'summary.json',dict(all_complete=True,source_pairs=len(extended['entries']),mapped_codes=len(key),statuses=dict(collections.Counter(e['status'] for e in extended['entries'])),changed_source_pair_ids=extended['changed_source_pair_ids'],unqualified_rows_unchanged=True,all_previously_nonunmapped_entries_unchanged=True,no_answer_used=True));print(dict(key_codes=len(key),changed_pairs=extended['changed_source_pair_ids']))
