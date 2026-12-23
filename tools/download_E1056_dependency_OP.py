from pathlib import Path
import sys,subprocess,os,zipfile
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=read('data/metadata/E1056_input_spec.json');d=s['dependency'];root=R/d['download_dir'];cache=R/d['cache_dir'];assert root.resolve().is_relative_to(R)and cache.resolve().is_relative_to(R);root.mkdir(parents=True,exist_ok=False);cache.mkdir(parents=True,exist_ok=False)
env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'))
cmd=[sys.executable,'-B','-m','pip','--isolated','--disable-pip-version-check','download','--only-binary=:all:','--no-deps','--timeout','20','--retries','0','--dest',str(root),'--cache-dir',str(cache),d['package']+'=='+d['version']]
write('data/metadata/E1056_dependency_download_intent.json',dict(utc=now(),command=cmd,package_pin=d,ordinary_package_index_only=True,source_PDF_requests=0,all_destinations_inside_project=True))
with(R/'logs/E1056_dependency_download_stdout.bin').open('xb')as out,(R/'logs/E1056_dependency_download_stderr.bin').open('xb')as err:v=subprocess.run(cmd,cwd=R,env=env,stdout=out,stderr=err,timeout=90)
write('data/metadata/E1056_dependency_download_terminal.json',dict(utc=now(),returncode=v.returncode,stdout_SHA256=sha('logs/E1056_dependency_download_stdout.bin'),stderr_SHA256=sha('logs/E1056_dependency_download_stderr.bin')));assert v.returncode==0
wheels=list(root.glob('*.whl'));assert len(wheels)==1;p=wheels[0]
with zipfile.ZipFile(p)as z:
 names=[n for n in z.namelist()if n.endswith('.dist-info/METADATA')];assert len(names)==1;meta=z.read(names[0]).decode('utf8');assert '\nVersion: '+d['version']+'\n'in '\n'+meta
size=sum(p.stat().st_size for folder in [root,cache]for p in folder.rglob('*')if p.is_file());assert size+s['reserve']<s['artifact_cap']
write('data/metadata/E1056_dependency_wheel.json',dict(utc=now(),path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,SHA256=sha(p),package=d['package'],version=d['version'],package_metadata_member=names[0],download_and_cache_bytes=size,source_PDF_reads=0,no_dependency_install_yet=True));print('E1056 exact pinned binary wheel retained/hash verified inside project; PDF not parsed.')
