from pathlib import Path
import sys,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=read('data/metadata/E1056_input_spec.json');w=read('data/metadata/E1056_dependency_wheel.json');p=R/w['path'];assert p.stat().st_size==w['bytes']and sha(p)==w['SHA256'];target=R/s['dependency']['target'];assert target.resolve().is_relative_to(R)and not target.exists()
env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'))
cmd=[sys.executable,'-B','-m','pip','--isolated','--disable-pip-version-check','install','--no-index','--no-deps','--no-compile','--target',str(target),'--cache-dir',str(R/s['dependency']['cache_dir']),str(p)]
write('data/metadata/E1056_dependency_install_intent.json',dict(utc=now(),command=cmd,local_wheel_SHA256=w['SHA256'],network_permitted=False,global_environment_change=False))
with(R/'logs/E1056_dependency_install_stdout.bin').open('xb')as out,(R/'logs/E1056_dependency_install_stderr.bin').open('xb')as err:v=subprocess.run(cmd,cwd=R,env=env,stdout=out,stderr=err,timeout=90)
write('data/metadata/E1056_dependency_install_terminal.json',dict(utc=now(),returncode=v.returncode,stdout_SHA256=sha('logs/E1056_dependency_install_stdout.bin'),stderr_SHA256=sha('logs/E1056_dependency_install_stderr.bin')));assert v.returncode==0
files={p.relative_to(R).as_posix():sha(p)for p in target.rglob('*')if p.is_file()};assert files and not any(p.endswith(('.pyc','.pyo'))for p in files)
size=sum((R/p).stat().st_size for p in files);total=size+w['download_and_cache_bytes'];assert total+s['reserve']<s['artifact_cap'];write('data/metadata/E1056_dependency_installation.json',dict(utc=now(),package=w['package'],version=w['version'],target=s['dependency']['target'],files=files,installed_bytes=size,total_download_cache_installed_bytes=total,no_global_environment_change=True,no_new_environment_outside_project=True,no_source_PDF_parse=True));print('E1056 pinned second PDF engine installed/hash inventoried inside project; no global change or PDF parse.')
