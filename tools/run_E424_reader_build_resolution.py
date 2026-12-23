from pathlib import Path
from datetime import datetime,timezone
import sys,os,time,subprocess,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
ROOT=Path.cwd().resolve();P=load('data/metadata/E424_preregistration.json');verify_bindings(P['bindings']);R=ROOT/'results/E424/v1';R.mkdir(parents=True,exist_ok=False);start=time.monotonic();env=dict(os.environ);stages=[]
for name,rel in [('TEMP','cache/E424_tmp'),('TMP','cache/E424_tmp'),('PIP_CACHE_DIR','cache/pip_E424'),('PYTHONPYCACHEPREFIX','cache/pycache_E424'),('TORCH_HOME','cache/torch_E424'),('CUDA_CACHE_PATH','cache/cuda_E424'),('MPLCONFIGDIR','cache/matplotlib_E424')]:
    path=ROOT/rel;path.mkdir(parents=True,exist_ok=True);env[name]=str(path)
config=ROOT/'cache/E424_pip_empty_config.ini';config.write_text('',encoding='utf8');env.update(PIP_CONFIG_FILE=str(config),PYTHONNOUSERSITE='1',PYTHONIOENCODING='utf-8',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('PYTHONPATH',None)
base=P['base_python'];E=ROOT/P['environment'];assert not E.exists()
def storage_bytes():return sum(p.stat().st_size for parent in [R,ROOT/'cache/pip_E424',ROOT/'cache/E424_tmp',E] if parent.exists() for p in parent.rglob('*') if p.is_file())
def run(name,cmd):
    remaining=P['maximum_seconds']-(time.monotonic()-start)
    if remaining<=0:raise TimeoutError('Overall stage deadline')
    log=R/(name+'.log');print(dict(stage=name,remaining_seconds=remaining),flush=True)
    with log.open('w',encoding='utf8') as f:
        try:q=subprocess.run(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,text=True,timeout=remaining);code=q.returncode
        except subprocess.TimeoutExpired:
            stages.append(dict(name=name,command=cmd,returncode='TIMEOUT',log=log.relative_to(ROOT).as_posix()));dump(R/'stages.json',stages);raise
    stages.append(dict(name=name,command=cmd,returncode=code,log=log.relative_to(ROOT).as_posix(),completed_utc=datetime.now(timezone.utc).isoformat(),sampled_new_bytes=storage_bytes()));dump(R/'stages.json',stages)
    if code!=0:raise RuntimeError(name+' returned '+str(code))
    if stages[-1]['sampled_new_bytes']>P['new_cache_planning_bytes']:raise RuntimeError('Observed planning storage budget exceeded')
status='incomplete'
try:
    wh=R/'built_wheels';wh.mkdir()
    run('build_coreml',[base,'-m','pip','--disable-pip-version-check','wheel','--no-deps','--no-build-isolation','--no-index','--wheel-dir',str(wh),str(ROOT/'data/raw/E423_dependency_sources/coremltools-8.1.tar.gz')])
    wheels=list(wh.glob('coremltools-8.1-*.whl'));assert len(wheels)==1;dump(R/'built_wheel_manifest.json',{w.relative_to(ROOT).as_posix():dict(bytes=w.stat().st_size,sha256=sha(w)) for w in wheels})
    run('create_overlay',[base,'-m','venv',str(E)])
    pth=E/'Lib/site-packages/E424_shared_read_only.pth';pth.write_text('\n'.join(P['shared_read_only_paths'])+'\n',encoding='utf8');dump(R/'shared_prerequisite_receipt.json',dict(path=pth.relative_to(ROOT).as_posix(),sha256=sha(pth),paths=P['shared_read_only_paths'],independent_environment=False,original_paths_read_only=True))
    run('resolve_reader',[str(E/'Scripts/python.exe'),'-m','pip','--disable-pip-version-check','install','--dry-run','--report',str(R/'pip_resolution_report.json'),'--only-binary=:all:','--no-input','--timeout','30','--retries','0','--index-url','https://pypi.org/simple','--extra-index-url','https://download.pytorch.org/whl/cu124','--constraint',str(ROOT/'data/metadata/E424_reader_constraints.txt'),str(ROOT/'data/raw/E420_runtime_sources/kraken-6.0.0-py3-none-any.whl'),str(wheels[0]),'torchvision==0.21.0+cu124','numpy==2.0.2'])
    verify_bindings(P['bindings']);status='pass'
except BaseException as e:dump(R/'failure.json',dict(type=type(e).__name__,message=str(e)));raise
finally:
    dump(R/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,stages=len(stages),sampled_new_bytes=storage_bytes(),source_build_code_executed=True,reader_CoreML_import_model_inference=False,no_new_corpus_or_graphics=True,existing_environments_not_install_targets=True,shared_prerequisites_explicit=True))
print(dict(status=status,stages=len(stages),sampled_new_bytes=storage_bytes()),flush=True)
