from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.font_outline_identity import classify
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['source_code_freeze','source_code_v2_freeze','unit_output_v2_freeze']:verify_bindings(load('data/metadata/E679_'+n+'.json')['bindings'])
rows=read('results/E679/v1/FONTS_V2/all_used_units.jsonl.gz');pairs=[]
for a,b in itertools.product([r for r in rows if r['font_object']==[25,0]],[r for r in rows if r['font_object']==[84,0]]):pairs.append(dict(a=dict(font_object=a['font_object'],encoded_hex=a['encoded_hex']),b=dict(font_object=b['font_object'],encoded_hex=b['encoded_hex']),status=classify(a,b)))
out=Path('results/E679/v1/COMPARISON_V2');out.mkdir(exist_ok=False);dump(out/'all_cross_font_pairs.json',pairs);dump(out/'qualified_program_aliases.json',[p for p in pairs if p['status']=='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS']);dump(out/'summary.json',dict(all_complete=True,pairs=len(pairs),statuses=dict(collections.Counter(p['status'] for p in pairs)),no_key_extension_or_decoder_run=True));print(dict(pairs=len(pairs),statuses=dict(collections.Counter(p['status'] for p in pairs))))
