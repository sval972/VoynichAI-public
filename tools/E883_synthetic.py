"""Owned, never sys.modules-installed platform fixture; no real version query."""
from pathlib import Path
import hashlib,json,types,sys
from tools.E882_fixtures import good,fake_provider
from tools.E882_reference import capture as reference_capture
from tools.E883_adapter import VersionSlot
def _syscmd_ver(system='',release='',version='',supported_platforms=('win32','win16','dos')):return system,release,version
_syscmd_ver.__module__='platform'
def call_adapter(adapter,*args,**kwargs):return adapter(*args,**kwargs)
def make_spec():
 from tools.E844_io import read
 base=read('data/metadata/E883_preregistration.json');p=Path(__file__).resolve();raw=p.read_bytes();obs=reference_capture(fake_provider(good()),base['api_spec'])['observation']
 return {**base,'platform_source_path':p.as_posix(),'platform_source_bytes':len(raw),'platform_source_SHA256':hashlib.sha256(raw).hexdigest(),'original_function_firstline':_syscmd_ver.__code__.co_firstlineno,'caller_module':__name__,'caller_function':'call_adapter','caller_firstline':call_adapter.__code__.co_firstlineno,'caller_callline':call_adapter.__code__.co_firstlineno,'expected_API_observation':obs,'expected_API_observation_SHA256':hashlib.sha256(json.dumps(obs,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest(),'expected_platform_version':[10,0,23456],'expected_compatibility_triplet':[10,0,12345],'expected_adapter_return':['','','10.0.23456'],'expected_sys_platform':sys.platform}
def owned_module():
 m=types.ModuleType('platform');m.__file__=str(Path(__file__).resolve());m._syscmd_ver=_syscmd_ver;return m
def exercise(spec=None,query=None):
 spec=make_spec() if spec is None else spec;m=owned_module();adapter=VersionSlot(m,spec,lambda:'SYNTHETIC_ORCHESTRATION_ONLY',query=fake_provider(good()) if query is None else query,synthetic=True)
 with adapter:assert call_adapter(adapter)==('','','10.0.23456')
 assert m._syscmd_ver is _syscmd_ver
 return adapter.snapshot()
