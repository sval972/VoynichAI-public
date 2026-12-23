from pathlib import Path
from datetime import datetime,timezone
import sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.abstention_controls import separation_audit
from src.imaging.glyph_controls import CLASSES,features,decision
from src.imaging.line_support import otsu_foreground
from src.imaging.normalization_controls import normalize_support
O=Path('results/E138/v1');r=load('data/metadata/E138_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
s136=load('results/E136/v1/scores.json');s137=load('results/E137/v1/unknown_scores.json');rp=load('results/E137/v1/adaptive_replay.json');ts={t['label']:normalize_support(otsu_foreground(Image.open(t['path']))[0]) for t in load('results/E136/v1/templates.json')}
records={};summaries={}
for arm in ['old','aspect']:
 known=[];unsupported=[]
 for index,z in enumerate(s136):
  if z['truth'] is None:continue
  f=z['representations']['centered-binary'] if arm=='old' else next(q for q in rp if q['id']==z['id'])
  known.append(dict(id=z['id'],distances=f['distances'],truth=z['truth'],base_choice=f['choice'],gate_rejected=z['gate']['rejected'],source_record_index=index,source_scores='results/E136/v1/scores.json' if arm=='old' else 'results/E137/v1/adaptive_replay.json',image_path=z['path'],image_sha256=z['sha256']))
 for index,z in enumerate(s137):
  f=z['arms'][arm];unsupported.append(dict(id=z['label'],distances=f['distances'],truth=None,base_choice=f['choice'],gate_rejected=z['gate']['rejected'],source_record_index=index,source_scores='results/E137/v1/unknown_scores.json',image_path=z['path'],image_sha256=z['sha256']))
 for index,z in enumerate(s136):
  if z['truth'] is not None:continue
  if arm=='old':f=z['representations']['centered-binary']
  else:
   vec=normalize_support(otsu_foreground(Image.open(z['path']))[0]);ds=[float(np.mean((vec-ts[c])**2)) for c in CLASSES];f=dict(distances=ds,**decision(ds,z['gate']['rejected']))
  unsupported.append(dict(id=z['id'],distances=f['distances'],truth=None,base_choice=f['choice'],gate_rejected=z['gate']['rejected'],source_record_index=index,source_scores='results/E136/v1/scores.json' if arm=='old' else 'aspect feature of fixed E136blank image',image_path=z['path'],image_sha256=z['sha256']))
 audit=separation_audit(known,unsupported);records[arm]=dict(known=known,unsupported=unsupported,decisions=audit.pop('decisions'));summaries[arm]=audit
 for row in records[arm]['decisions']:
  if row['id'].startswith('blank_') or row['id'] in [z['label'] for z in s137]:row['unsupported_family']='blank' if row['id'].startswith('blank_') else 'constructed-unknown'
dump(O/'scores_and_decisions.json',records);dump(O/'summary.json',summaries);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),synthetic_only=True,adaptive_reuse=True,new_manuscript_access=False,new_feature_tuning=False));print(summaries)