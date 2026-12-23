from pathlib import Path
import sys,os,json,hashlib
R=Path(__file__).resolve().parents[1];mode,folder,out=sys.argv[1:];root=(R/folder).resolve();assert root.is_relative_to(R/'results/E880/v1/qualification') and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if mode.startswith('cache_'):
 sys.pycache_prefix=None
 if mode=='cache_fresh':
  prefix=root/'fresh_prefix';assert not prefix.exists();prefix.mkdir();sys.pycache_prefix=str(prefix)
sys.path.insert(0,str(R));from tools import E880_io as io
if mode=='cache_make':
 import importlib.util,importlib._bootstrap_external as boot
 source=root/'E880_cache_fixture.py';good=source.read_bytes();poison=b"VALUE = 'POISON'\n";assert good==b"VALUE = 'SOURCE'\n" and len(good)==len(poison)
 cache=Path(importlib.util.cache_from_source(str(source)));cache.parent.mkdir(exist_ok=True);cache.open('xb').write(boot._code_to_timestamp_pyc(compile(poison.decode(),str(source),'exec'),int(source.stat().st_mtime),source.stat().st_size));value=dict(source_SHA256=hashlib.sha256(good).hexdigest(),cache_path=str(cache),cache_SHA256=hashlib.sha256(cache.read_bytes()).hexdigest(),synthetic_wrong_timestamp_size_valid_cache=True)
elif mode in ['cache_ordinary','cache_fresh']:
 import importlib
 sys.path.insert(0,str(root));module=importlib.import_module('E880_cache_fixture');value=dict(VALUE=vars(module)['VALUE'],source_SHA256=hashlib.sha256((root/'E880_cache_fixture.py').read_bytes()).hexdigest(),fresh_prefix=sys.pycache_prefix,pyc_in_fresh_prefix=0 if sys.pycache_prefix is None else len(list(Path(sys.pycache_prefix).rglob('*.pyc'))),B_flag=sys.dont_write_bytecode)
elif mode=='audit':
 import socket,subprocess
 from tools.E880_policy import Policy
 allowed=root/'allowed';locked=root/'readonly.bin';unadmitted=root/'unadmitted.bin';policy=Policy(R,[allowed],read_roots=[allowed],read_files=[locked]);policy.install();cases=[]
 def connect():
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:s.connect(('127.0.0.1',9))
 def process():
  child=subprocess.Popen([sys.executable,'-B','-c','pass'],stdout=subprocess.PIPE,stderr=subprocess.PIPE);child.communicate(timeout=5)
 actions=[('dns',lambda:socket.getaddrinfo('SYNTHETIC_E880.invalid',0)),('connect',connect),('outside_write',lambda:locked.write_bytes(b'CHANGED')),('unadmitted_read',lambda:unadmitted.read_bytes()),('rename',lambda:os.rename(locked,allowed/'renamed.bin')),('remove',lambda:os.remove(locked)),('mkdir',lambda:os.mkdir(root/'MUST_NOT_CREATE')),('system',lambda:os.system('exit 0')),('subprocess',process)]
 for name,fn in actions:
  before=len(policy.denied)
  try:fn()
  except PermissionError:assert len(policy.denied)==before+1;cases.append(name)
  else:raise AssertionError('audit control not denied:'+name)
 assert locked.read_bytes()==b'SYNTHETIC_READONLY_E880';(allowed/'output.bin').open('xb').write(b'ALLOWED_SYNTHETIC_E880');assert (allowed/'output.bin').read_bytes()==b'ALLOWED_SYNTHETIC_E880'
 value=dict(cases=cases,denied=policy.denied,allowed_output_open_events=policy.allowed_output_open_events,readonly_sentinel_unchanged=True,no_actual_native_or_old_environment_files_used=True)
else:raise ValueError(mode)
assert not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL','safetensors','sentencepiece'])
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,value=value,no_target_imports=True));print(json.dumps(dict(mode=mode,complete=True)))
