import json
from pathlib import Path
m=json.loads(Path('results/E161/v1/metrics.json').read_text())
for z in m:
 if z['mode']=='beam32' or z['role']=='letter_free_background':print(z['arm'],z['mode'],z['role'],'CER',z['CER'],'edits',z['edit_errors'],'exact',z['exact_lines'],'nonempty',z['nonempty_outputs'])
o=[json.loads(z) for z in Path('results/E161/v1/final_outputs.jsonl').read_text().splitlines()]
print('Paired varied false output cases:')
for z in o:
 if z['arm']=='paired_varied' and z['role']=='letter_free_background' and z['decoded_length']:print(z['mode'],z['index'],z['decoded_length'],z['predicted_codepoints'])
