from pathlib import Path
import sys,platform,struct,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,now
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.version_info[:2]==(3,12) and sys.version_info.releaselevel=='final' and struct.calcsize('P')==8 and sys.platform=='win32'
version='.'.join(map(str,sys.version_info[:3]));env=dict(implementation_name=sys.implementation.name,implementation_version=version,os_name='nt',platform_machine=platform.machine(),platform_python_implementation=platform.python_implementation(),platform_release=platform.release(),platform_system=platform.system(),platform_version=platform.version(),python_full_version=version,python_version='.'.join(map(str,sys.version_info[:2])),sys_platform=sys.platform,extra='')
assert env['platform_machine']=='AMD64' and env['platform_system']=='Windows' and env['platform_python_implementation']=='CPython'
write('results/operations/bioclip_target_environment_20261019/environment.json',dict(utc=now(),runtime=sys.executable,version=sys.version,environment=env,all_values_explicit=True,no_extras=True,no_target_or_packaging_import=True));print(json.dumps(dict(status='EXPLICIT_CURRENT_TARGET_ENVIRONMENT',python=version,system=env['platform_system'],machine=env['platform_machine'])))
