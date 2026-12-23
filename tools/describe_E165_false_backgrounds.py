from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
O=Path('results/E165/v1');p=O/'background_nonempty_details.json';assert not p.exists();outputs=[json.loads(s) for s in (O/'final_outputs.jsonl').read_text().splitlines()];rows=[{k:z[k] for k in ('arm','mode','role','index','predicted_codepoints','decoded_length','exact_selected_log_probability')} for z in outputs if z['role'] in ('reused_letter_free_background','prospective_Gaussian_background') and z['decoded_length']>0];dump(p,rows);print(rows)
