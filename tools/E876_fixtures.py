import hashlib
from tools import E876_io as io
def buffer(text,cap=1024):
 raw=text.encode('utf-16-le');assert len(raw)<=cap*2;return dict(hex=(raw+b'\x00'*(cap*2-len(raw))).hex(),count=len(raw)//2,error=0)
def make(folder,variant='good'):
 io.local(folder).mkdir();raw=b"__version__ = 'SYNTHETIC_1.0'\n";query=buffer('\\Device\\Null\x00\x00');api={}
 if variant=='multiple_version':raw=b"__version__ = 'A'\n__version__ = 'B'\n"
 elif variant=='same_metadata':raw=b"__version__ = '6.1.3'\n"
 elif variant=='dynamic_version':raw=b'__version__ = get_version()\n'
 elif variant=='wrong_mapping':query=buffer('\\Device\\NOT_NULL\x00\x00')
 elif variant=='multiple_mapping':query=buffer('\\Device\\Null\x00\\Device\\OTHER\x00\x00')
 elif variant=='query_failure':query['count']=0;query['error']=2
 elif variant=='wrong_type':api={'filetype':1}
 elif variant=='invalid_handle':api={'handle':-1,'open_error':5}
 elif variant=='short_write':api={'written':18}
 elif variant=='write_failure':api={'write_ok':False,'written':0,'write_error':5}
 elif variant=='close_failure':api={'close_ok':False,'close_error':6}
 elif variant!='good':raise ValueError(variant)
 path=folder+'/source.py.bin';io.local(path).open('xb').write(raw);return dict(source=path,source_SHA256=hashlib.sha256(raw).hexdigest(),source_bytes=len(raw),metadata_release='6.1.3',source_cap=262144,binding_cap=8,literal_cap=128,NUL_device_name='NUL',NUL_literal_path='\\\\.\\NUL',expected_NT_mapping='\\Device\\Null',query_WCHAR_cap=1024,expected_file_type=2,synthetic_null_write_ascii='SYNTHETIC_E876_ONLY',fake_query=query,fake_API=api)
