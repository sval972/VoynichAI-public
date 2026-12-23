"""Verify explicit hash-bound preserved header paths; display no added lines."""
from pathlib import Path
import sys,re,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
scope,tag=sys.argv[1:];assert re.fullmatch('E[0-9]+',scope)and re.fullmatch('[A-Za-z0-9_]+',tag)
paths={};notice='data/metadata/'+scope+'_owned_header_spacing_note.json';n=read(notice);f=read('data/metadata/'+scope+('_process_partial.json'if scope=='E978'else'_code_freeze.json'))
if scope=='E978':assert f['original_code_freeze_ABSENT']and all(not(R/p).exists()for p in f['original_missing_paths'])
for p,h in n['paths'].items():
 assert p.startswith('results/'+scope+'/v1/qualification/')and p.endswith('/headers.bin')and f['bindings'][p]==h
 paths[p]=h
actual='data/metadata/'+scope+'_client_header_spacing_note.json'
if(R/actual).exists():
 n=read(actual);p=n['path'];assert p=='results/'+scope+'/v1/raw/headers.bin'and read('results/'+scope+'/v1/raw/packet.json')['header_representation_SHA256']==n['SHA256'];paths[p]=n['SHA256']
for p,h in paths.items():assert sha(p)==h and subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
cmd=['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)];r=subprocess.run(cmd,cwd=R,capture_output=True);folder=R/'logs/operational_lint'/tag;folder.mkdir(parents=True,exist_ok=False)
for key,b in [('stdout',r.stdout),('stderr',r.stderr)]:(folder/(key+'.bin')).open('xb').write(b)
write((folder/'receipt.json').relative_to(R).as_posix(),dict(utc=now(),returncode=r.returncode,excluded_hash_bound_paths=paths,all_other_staged_text_passed=r.returncode==0 and not r.stdout,source_and_attributes_unchanged=True,raw_outputs_not_displayed=True))
print(json.dumps(dict(returncode=r.returncode,excluded_header_paths=len(paths),raw_outputs_not_displayed=True)));assert r.returncode==0 and not r.stdout
