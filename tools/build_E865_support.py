from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E865_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
names=['E857_io.py','E857_release_gate_contract.py','issue_E857_launch_permit.py','run_E857_final.py','prepare_E857_reading.py','record_E857_reading.py','E857_contract.py','E857_reference.py','E857_request.py','run_E857.py','E857_verify.py','qualify_E857.py']
for name in names:
 source='tools/'+name;dest=source.replace('E857','E865');s=(R/source).read_text(encoding='utf8').replace('E857','E865')
 if name=='E857_contract.py':
  begin=s.index('URL=');end=s.index('CERTUTIL=',begin);s=s[:begin]+"CAP=8388608\nASSETS=io.read(io.REG)['assets']\nASSET=ASSETS[0];URL=ASSET['URL'];NAME=ASSET['filename']\n"+s[end:]
  begin=s.index('def plan(');end=s.index('\ndef precheck',begin)
  s=s[:begin]+'''def plan(v,out,raw):
 if set(v)!={'asset','max_GETs','no_redirect_retry','SYNTHETIC'} or type(v['max_GETs'])is not int or v['max_GETs']!=1 or v['no_redirect_retry']is not True:raise ValueError('oneGET plan')
 a=v['asset']
 if type(a)is not dict or set(a)!=set(ASSET) or type(a['cap'])is not int or a['cap']!=CAP or type(a['expected_size'])is not int or not 1<=a['expected_size']<=CAP or type(a['expected_SHA256'])is not str or re.fullmatch('[0-9a-f]{64}',a['expected_SHA256'])is None:raise ValueError('byteidentity profile')
 candidates=[i for i,x in enumerate(ASSETS) if all(a[k]==x[k] for k in ['URL','filename','cap'])]
 if len(candidates)!=1:raise ValueError('fixed source identity')
 i=candidates[0]
 if io.synthetic(out):
  if not io.synthetic(raw) or v['SYNTHETIC']is not True:raise ValueError('synthetic confines')
 elif out!=io.BASE+f'/run/{i:02}' or raw!=io.RAW+f'/{i:02}' or v['SYNTHETIC']is not False or a!=ASSETS[i]:raise ValueError('actualfixedprofile')
 return a
'''+s[end:]
  s=s.replace('bounded OpenCLIP wheel','bounded exact dependency wheel')
 if name=='E857_reference.py':
  s=s.replace('def retained(out,raw):','def retained(out,raw,asset):').replace("r['url']==ASSET['URL']","r['url']==asset['URL']").replace('<=2097152',"<=asset['cap']")
 if name=='E857_request.py':
  s=s.replace("assert out==io.BASE+'/run' and raw==io.RAW;","assert not io.synthetic(out) and not io.synthetic(raw);")
  s=s.replace("permission['approved_exact_URL']==a['URL']","a['URL']in permission['approved_exact_URLs']")
 if name=='run_E857.py':
  s=s.replace('def pipeline(out,raw,asset=p.ASSET,owner=io.owned,clock=time.monotonic):','def item(out,raw,asset=p.ASSET,owner=io.owned,clock=time.monotonic,budget=120):')
  s=s.replace("assert out==io.BASE+'/run' and raw==io.RAW;",'')
  s=s.replace('deadline_seconds=120','deadline_seconds=budget').replace('120-(clock()-begin)','budget-(clock()-begin)').replace('seconds<=120','seconds<=budget')
  s=s[:s.index("if __name__=='__main__':")];dest='tools/E865_item.py'
 if name=='E857_verify.py':
  s=s.replace('def check(out,raw):','def check_item(out,raw):').replace('q.retained(out,raw)','q.retained(out,raw,asset)').replace("complete and end['seconds']<=120","complete and end['seconds']<=start['deadline_seconds']");dest='tools/E865_item_verify.py'
 if name=='qualify_E857.py':
  s=s.replace('from tools.run_E865 import pipeline','from tools.E865_item import item as pipeline').replace('from tools.E865_verify import check','from tools.E865_item_verify import check_item as check')
  s=s.replace('reused_unchanged_LR161_HTTPResponse_13tests_not_fresh=True','per_item_HTTPResponse_fixtures_fresh=True')
  dest='tools/qualify_E865_item.py'
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope labels; six fixed profiles/indexed actual paths/cap8MiB; per-item explicit deadline; batch permission URL membership; retained checker asset argument'))
write('data/metadata/E865_support_build_manifest.json',dict(utc=now(),before_actual_GETs=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
