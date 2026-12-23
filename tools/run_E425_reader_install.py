from pathlib import Path
from datetime import datetime,timezone
import sys,os,time,subprocess,zipfile,email,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
ROOT=Path.cwd().resolve();P=load('data/metadata/E425_preregistration.json');verify_bindings(P['bindings']);R=ROOT/'results/E425/v1';R.mkdir(parents=True,exist_ok=False);RAW=ROOT/'data/raw/E425_reader_wheels';RAW.mkdir();E=ROOT/P['environment'];assert E.resolve().is_relative_to(ROOT) and E.name=='kraken600_cpu_overlay';PY=str(E/'Scripts/python.exe');start=time.monotonic();env=dict(os.environ);stages=[]
for k,rel in [('TEMP','cache/E425_tmp'),('TMP','cache/E425_tmp'),('PIP_CACHE_DIR','cache/pip_E424'),('PYTHONPYCACHEPREFIX','cache/pycache_E425'),('TORCH_HOME','cache/torch_E425'),('CUDA_CACHE_PATH','cache/cuda_E425'),('MPLCONFIGDIR','cache/matplotlib_E425')]:
    d=ROOT/rel;d.mkdir(parents=True,exist_ok=True);env[k]=str(d)
env.update(PIP_CONFIG_FILE=str(ROOT/'cache/E424_pip_empty_config.ini'),PYTHONNOUSERSITE='1',PYTHONIOENCODING='utf-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('PYTHONPATH',None);env.pop('PIP_TARGET',None);env.pop('PIP_PREFIX',None);env.pop('PIP_USER',None)
def sample():return sum(p.stat().st_size for d in [R,RAW,E,ROOT/'cache/pip_E424',ROOT/'cache/E425_tmp'] for p in d.rglob('*') if p.is_file())
def stage(name,cmd):
    remaining=P['maximum_seconds']-(time.monotonic()-start)
    if remaining<=0:raise TimeoutError('Overall setup deadline')
    print(dict(stage=name,remaining_seconds=remaining),flush=True);log=R/(name+'.log')
    with log.open('w',encoding='utf8') as f:
        try:q=subprocess.run(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=remaining);code=q.returncode
        except subprocess.TimeoutExpired:
            stages.append(dict(name=name,command=cmd,returncode='TIMEOUT',log=log.relative_to(ROOT).as_posix()));dump(R/'stages.json',stages);raise
    stages.append(dict(name=name,command=cmd,returncode=code,log=log.relative_to(ROOT).as_posix(),completed_utc=datetime.now(timezone.utc).isoformat(),sampled_bytes=sample()));dump(R/'stages.json',stages)
    if code:raise RuntimeError(name+' returned '+str(code))
    if stages[-1]['sampled_bytes']>P['artifact_planning_bytes']:raise RuntimeError('Observed planning byte limit')
status='incomplete'
try:
    stage('download_frozen_wheels',[PY,'-m','pip','--disable-pip-version-check','download','--no-index','--no-deps','--require-hashes','--only-binary=:all:','--timeout','30','--retries','0','--dest',str(RAW),'--requirement',str(ROOT/'data/metadata/E425_remote_hash_requirements.txt')])
    checked=[]
    for a in P['assets']:
        q=RAW/a['filename'];assert sha(q)==a['sha256'];checked.append(dict(**a,path=q.relative_to(ROOT).as_posix(),bytes=q.stat().st_size))
    assert len(list(RAW.glob('*.whl')))==len(checked);dump(R/'raw_wheel_manifest.json',checked)
    local=R/'offline_hash_requirements.txt';local.write_text('\n'.join(a['name']+' @ '+(ROOT/a['path']).as_uri()+' --hash=sha256:'+a['sha256'] for a in checked)+'\n',encoding='utf8')
    stage('offline_install',[PY,'-m','pip','--disable-pip-version-check','install','--no-index','--no-deps','--ignore-installed','--require-hashes','--no-input','--report',str(R/'offline_install_report.json'),'--requirement',str(local)])
    stage('pip_check',[PY,'-m','pip','--disable-pip-version-check','check'])
    stage('metadata_inventory',[PY,'-X','utf8','tools/E424_runtime_metadata_inventory.py',str(R/'installed_runtime_metadata.json')])
    verify_bindings(P['bindings']);status='pass'
except BaseException as e:dump(R/'failure.json',dict(type=type(e).__name__,message=str(e)));raise
finally:dump(R/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,stages=len(stages),sampled_project_bytes=sample(),no_reader_CoreML_import_or_model_inference=True,no_new_corpus_or_graphics=True,existing_environments_not_install_targets=True))
print(dict(status=status,sampled_bytes=sample()),flush=True)
