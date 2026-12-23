from pathlib import Path
import sys,os,zipfile,zlib,xml.parsers.expat
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E990_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE);before=io.sha(source)
try:
 if io.local(source).stat().st_size>2**21:raise ValueError('source metadata cap')
 if role=='producer':
  from tools.E990_ref_A import inspect_problem
 else:
  from tools.E990_ref_B import inspect_problem
 p=inspect_problem(io.read(source),dest.removesuffix('.json')+'_diagnostics.json');status='COMPLETE';error=None
except(SyntaxError,xml.parsers.expat.ExpatError,ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zipfile.BadZipFile,zlib.error):p=None;status='CONTRACT_REFUSAL';error='CACHED_XML_REFERENCE_CONTRACT_REFUSAL'
assert io.sha(source)==before;io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),raw_SHA256=before,status=status,projection=p,error_type=error));print('E990 cached XML reference actor ended; metadata only, no source text or target follow.')
