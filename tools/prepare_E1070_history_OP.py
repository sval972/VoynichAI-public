from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=read('data/metadata/E1069_input_spec.json');a=read('results/E1069/v1/acquisition.json');assert read('data/metadata/E1069_process_outcome.json')['primary']is True;b=a['entity'];assert sha(b['path'])==b['sha256']
subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',s['url'],'--sha256',b['sha256'],'--output','data/metadata/E1070_overview_source_history.json'],cwd=R,check=True)
ledger=read('results/E1069/v1/run/A_ledger.json');assert ledger['status']=='COMPLETE'
write('data/metadata/E1070_overview_identity_pre_review.json',dict(utc=now(),source=b['path'],source_SHA256=b['sha256'],source_bytes=b['retained_bytes'],url=s['url'],dimensions=[823,1024],Pillow_RGB24_SHA256=ledger['private']['decoded_SHA256'],prior_human_image_views=0,prior_mechanical_decoders=2,source_scope='Add21164 catalogue-first-lexicon folio3r overview only',E1069_no_full_resolution_or_ink_truth=True))
print('E1070 exact overview URL/hash history retained; no pixels viewed.')
