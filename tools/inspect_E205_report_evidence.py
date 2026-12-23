from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
s=load('results/E205/v1/summary.json')
print({'unique_words':s['unique_literal_words'],'native_gates':s['strict_exact_codebook_gates'],'distinct_layouts':s['distinct_layout_calculations'],'views':{v:{'occurrences':x['occurrences'],'alias':x['calculation_alias'],'models':{m:{k:z[k] for k in ('supported_tokens','one_component_tokens','at_most_two_component_tokens','unparseable_tokens','unique_plaintext_supported_tokens','ambiguous_plaintext_supported_tokens')} for m,z in x['models'].items()}} for v,x in s['views'].items()},'order_all':s['all_order_questions_pass'],'bytes':load('results/E205/v1/execution.json')['artifact_bytes']})
