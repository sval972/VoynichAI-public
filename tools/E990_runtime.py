from pathlib import Path
import sys,hashlib,json,datetime,re,urllib.parse,xml.parsers.expat,pyexpat,xml.etree.ElementTree,_elementtree
from tools.E981_runtime import identify
def snapshot():
 paths={str(Path(sys.executable).resolve())};descriptors=[]
 for module in [json,hashlib,datetime,re,urllib.parse,xml.parsers.expat,pyexpat,xml.etree.ElementTree,_elementtree]:
  d=dict(name=module.__name__,origin=getattr(getattr(module,'__spec__',None),'origin',None),file=getattr(module,'__file__',None),builtin_member=module.__name__ in sys.builtin_module_names);descriptors.append(dict(**d,classification=identify(d)))
  if d['file']:paths.add(str(Path(d['file']).resolve()))
 for name in [f'python{sys.version_info.major}{sys.version_info.minor}.dll','python3.dll']:
  p=Path(sys.base_prefix)/name
  if p.is_file():paths.add(str(p.resolve()))
 return dict(selected_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(paths)],module_descriptors=descriptors,Expat_version=pyexpat.EXPAT_VERSION,not_full_environment_or_module_execution_trace=True,shared_Expat_engine_not_independent_source_truth=True)
def qualify():
 from tools.E981_runtime import qualify as Q
 Q();return dict(status='PASS',selected_runtime_snapshot=snapshot(),existing_file_builtin_descriptor_controls=True)
