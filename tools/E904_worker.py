from pathlib import Path
import sys
import os
R=Path(__file__).resolve().parents[1]
role,mode,source,out=sys.argv[1:]
assert role in ['producer','reference'] and mode in ['actual','fixture']
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
destination=(R/out).resolve()
assert destination.is_relative_to(R/'results/E904/v1') and not destination.exists()
prefix=destination.parent/(destination.stem+'_fresh_source_cache')
prefix.mkdir(exist_ok=False)
sys.pycache_prefix=str(prefix)
sys.path.insert(0,str(R))
from tools.E904_io import read,write,sha,local,REG,BASE
if role=='producer':
    from tools.E904_producer import analyze
else:
    from tools.E904_reference import analyze
if mode=='fixture':
    assert local(source).is_relative_to(R/'results/E904/v1/qualification')
    fixture=read(source)
    document,config=fixture['source_document'],fixture['configuration']
    hashes={source:sha(source)}
else:
    assert source==REG and out==BASE+'/run/'+role+'.json'
    reg=read(REG)
    paths=[reg['source_path'],reg['configuration_path']]
    hashes={p:sha(p) for p in paths}
    assert all(h==reg['bindings'][p] for p,h in hashes.items())
    assert all(local(p).stat().st_size<=reg['source_byte_cap'] for p in paths)
    document,config=[read(p) for p in paths]
try:
    result=analyze(document,config)
    status,error='DERIVATION_COMPLETE',None
except (ValueError,TypeError,KeyError,IndexError,AssertionError,OverflowError) as e:
    result=None
    status,error='NOT_READY',type(e).__name__
assert all(sha(p)==h for p,h in hashes.items())
assert not any(name in sys.modules for name in ['torch','numpy','PIL','open_clip'])
assert len(list(prefix.rglob('*.pyc')))==0
write(out,dict(role=role,mode=mode,pid=os.getpid(),parent_pid=os.getppid(),status=status,
    error_type=error,result=result,source_hashes=hashes,source_hashes_unchanged=True,
    fresh_source_cache_before_project_imports=True,source_cache_pyc_count=0,
    isolated_no_site_no_bytecode=True,no_model_or_image_library_imports=True))
print('E904 '+role+' terminal retained-score receipt saved; no numeric cases displayed.')
