from pathlib import Path
from datetime import datetime,timezone
import sys,time,json,re,subprocess,urllib.request,hashlib,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import copy_body
p=load('data/metadata/E517_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E517/v1');raw=Path('data/raw/E517_runtime');o.mkdir(parents=True,exist_ok=False);raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();result=dict(status='NOT_READY',no_package_code_or_corpus_values_executed=True)
try:
 url='https://pypi.org/pypi/indic-transliteration/json';target=raw/'pypi_project.json';req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public software metadata research'})
 with urllib.request.urlopen(req,timeout=30) as response,target.open('xb') as f:assert response.status==200;headers=dict(response.headers);copy_body(response,f,p['metadata_cap'],start+120)
 data=json.loads(target.read_bytes());version=data['info']['version'];assert re.fullmatch('[0-9]+(?:[.][0-9]+)+',version);dump(o/'pypi_receipt.json',dict(url=url,headers=headers,source_sha256=sha(target),bytes=target.stat().st_size,version=version,license_label=data['info'].get('license'),license_expression=data['info'].get('license_expression')))
 report=o/'pip_resolution.json';args=[sys.executable,'-m','pip','--isolated','--disable-pip-version-check','--cache-dir',str(Path('cache/pip_E517').resolve()),'install','--dry-run','--ignore-installed','--only-binary=:all:','--index-url','https://pypi.org/simple','--report',str(report.resolve()),'indic-transliteration=='+version];q=subprocess.run(args,capture_output=True,text=True,timeout=300);(o/'resolver.stdout.txt').write_text(q.stdout,encoding='utf8');(o/'resolver.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0;resolution=load(report);items=resolution['install'];assert 0<len(items)<=32;locked=[]
 for item in items:
  info=item['download_info'];u=urllib.parse.urlsplit(info['url']);filename=urllib.parse.unquote(u.path.rsplit('/',1)[-1]);assert u.scheme=='https' and u.hostname=='files.pythonhosted.org' and not u.username and not u.password and re.fullmatch('[A-Za-z0-9_.-]+[.]whl',filename);h=info['archive_info']['hashes']['sha256'];assert re.fullmatch('[0-9a-f]{64}',h);locked.append(dict(name=item['metadata']['name'],version=item['metadata']['version'],url=info['url'],filename=filename,sha256=h))
 assert len({x['name'].lower().replace('_','-') for x in locked})==len(locked);dump(o/'locked_wheels.json',locked);requirements=o/'locked_requirements.txt';requirements.write_text(''.join(x['name']+'=='+x['version']+' --hash=sha256:'+x['sha256']+'\n' for x in locked),encoding='utf8');result.update(status='RESOLVED_BINARY_RUNTIME',version=version,distributions=len(locked),body_seconds=time.monotonic()-start)
 bindings={q.as_posix():sha(q) for q in o.iterdir() if q.is_file()};bindings[target.as_posix()]=sha(target);dump(Path('data/metadata/E517_resolution_binding_v1.json'),dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings=bindings,before_wheel_acquisition_installation_or_import=True))
except Exception as e:result['error']=dict(type=type(e).__name__,message=str(e))
dump(o/'resolution_status.json',result);print(result,flush=True)
