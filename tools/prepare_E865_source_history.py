from pathlib import Path
import sys,json,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
a=read('results/LR162/v1/independent_audit.json');b=read('results/E864/v1/independent_audit.json');assets=[];lookups=[];manual=[]
for i in range(6):
 d=b['projection']['selected_candidate']['descriptor'] if i==4 else a['analyses'][i]['projection']['selected_wheel'];assert d is not None
 assets.append(dict(URL=d['url'],filename=d['filename'],cap=8388608,expected_size=d['size'],expected_SHA256=d['SHA256']))
 path=f'data/metadata/E865_source_history_{i:02}.json'
 s=subprocess.run([sys.executable,'-B','-X','utf8','tools/lookup_source_history.py','--url',d['url'],'--sha256',d['SHA256'],'--output',path],cwd=R,capture_output=True,check=True);lookups.append(dict(path=path,SHA256=sha(path),summary=s.stdout.decode('utf8').strip()))
 s=subprocess.run(['rg','-l','-F','-e',d['filename'],'-e',d['SHA256'],'reports','experiments','data/metadata','tools'],cwd=R,capture_output=True);assert s.returncode in [0,1];paths=s.stdout.decode('utf8').splitlines();manual.append(dict(index=i,matching_known_document_paths=paths,scope='literal substring candidates only, metadata/protocol/report/code; not semantic first-use proof'))
assert sum(a['expected_size'] for a in assets)==3930099 and len({a['URL'] for a in assets})==6
names=[a['filename'] for a in assets];cmd=['rg','--files','--no-ignore','data/raw']
for name in names:cmd.extend(['-g',name])
s=subprocess.run(cmd,cwd=R,capture_output=True);assert s.returncode in [0,1];assert not s.stdout.strip(),'stop: raw filename candidates require review'
write('data/metadata/E865_source_history_preparation.json',dict(utc=now(),before_registration=True,assets=assets,total_expected_bytes=3930099,lookups=lookups,bounded_literal_manual_candidates=manual,selected_exact_raw_filename_scan=dict(command=cmd,returncode=s.returncode,found=[]),known_priors='LR162 five descriptors and E864 safetensors descriptor already human-read; URLs previously unfollowed, package bytes not acquired there. E857 different OpenCLIP wheel only. E861 existing different Torch/TV/NumPy/Pillow runtime bytes, not these six files. Closed negative LR162/E862/E863 unchanged.',index_UNKNOWN_not_firstuse_global_absence_independence_or_pristine=True,no_new_source_body_or_request=True));print(json.dumps(dict(assets=6,total_expected_bytes=3930099,history_summaries=[x['summary'] for x in lookups])))
