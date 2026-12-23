import json
from pathlib import Path
m=json.loads(Path('results/E162/v2/metrics.json').read_text());o=[json.loads(z) for z in Path('results/E162/v2/final_outputs.jsonl').read_text().splitlines()]
for z in m:
 if z['arm'].startswith('paired') and (z['mode']=='beam32' or z['role']=='letter_free_background'):print(z['arm'],z['mode'],z['role'],'CER',z['CER'],'edits',z['edit_errors'],'exact',z['exact_lines'],'nonempty',z['nonempty_outputs'])
print('Paired-varied false outputs:')
for z in o:
 if z['arm']=='paired_varied' and z['role']=='letter_free_background' and z['decoded_length']:print(z['mode'],z['index'],z['decoded_length'],z['predicted_codepoints'])
