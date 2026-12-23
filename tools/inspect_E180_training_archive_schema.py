from pathlib import Path
import csv,gzip,json
for v in ('ZL_strict-v1','IT_strict-v1'):
 p=Path('results/E006/v1')/v/'token_predictions.csv.gz'
 with gzip.open(p,'rt',encoding='utf-8',newline='') as f:
  reader=csv.DictReader(f);print(v,reader.fieldnames)
  for row in reader:
   if row['model']=='M2P':print({k:row[k] for k in ('fold','folio_group','locus_id','token_index','length','nll_bits')});break
m=json.loads(Path('data/metadata/folio_split.json').read_text());print('split_keys',list(m));print('fold_keys',list(json.loads(Path('data/metadata/E005_development_folds.json').read_text())))
