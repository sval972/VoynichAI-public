from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,sha,write,now
tag=sys.argv[1];note='data/metadata/E982_original_byte_spacing_note.json';v=read(note)
for p,h in v['bindings'].items():
 assert sha(p)==h,p
 b=subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout
 assert b==(R/p).read_bytes(),p
cmd=['git','diff','--cached','--check','--','.']+[':(exclude,literal)'+p for p in v['bindings']]
result=subprocess.run(cmd,cwd=R,capture_output=True);folder=R/'logs/operational_lint'/tag;folder.mkdir(parents=True,exist_ok=False)
for label,data in [('stdout',result.stdout),('stderr',result.stderr)]:(folder/(label+'.bin')).open('xb').write(data)
write((folder/'receipt.json').relative_to(R).as_posix(),dict(utc=now(),returncode=result.returncode,exception_note=note,exception_note_SHA256=sha(note),hash_bound_exact_opaque_paths=len(v['bindings']),raw_added_lines_not_displayed=True))
print(json.dumps(dict(returncode=result.returncode,hash_bound_original_byte_exceptions=len(v['bindings']),raw_added_lines_not_displayed=True)))
raise SystemExit(result.returncode)
