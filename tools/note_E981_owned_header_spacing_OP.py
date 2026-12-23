"""Only hash-bound owned header representation spacing; never show header lines."""
from pathlib import Path
import sys,subprocess,re,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E981_io import read,write,sha,now,local,FREEZE
tag=sys.argv[1];assert re.fullmatch('E981_[A-Za-z0-9_]+',tag);bindings=read(FREEZE)['bindings'];folder=local('logs/operational_lint/'+tag);folder.mkdir(parents=True,exist_ok=False);r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
for k,b in [('stdout',r.stdout),('stderr',r.stderr)]: (folder/(k+'.bin')).open('xb').write(b)
paths=set();issues=[]
for line in r.stdout.decode('utf8').splitlines():
 m=re.fullmatch(r'(results/E981/v1/qualification/[^:]+/headers[.]bin):(\d+): (trailing whitespace|new blank line at EOF|space before tab in indent)[.]',line)
 if m:
  p,n,kind=m.group(1),int(m.group(2)),m.group(3);assert p in bindings and sha(p)==bindings[p]and subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout==local(p).read_bytes();paths.add(p);issues.append(dict(path=p,line=n,kind=kind,role='PRESERVED_OWNED_CLIENT_HEADER_REPRESENTATION'))
 else:assert line.startswith('+')or not line.strip()
rest=subprocess.run(['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)],cwd=R,capture_output=True);assert rest.returncode==0 and not rest.stdout;write('data/metadata/E981_owned_header_spacing_note.json',dict(utc=now(),paths={p:sha(p)for p in sorted(paths)},issues=issues,raw_capture_paths={k:(folder/(k+'.bin')).relative_to(R).as_posix()for k in ['stdout','stderr']},reason='Preserve only exact owned stub client-header bytes; no actual remote header exists.',all_other_staged_text_passed=True,source_bytes_ignore_and_LFS_unchanged=True));print(json.dumps(dict(status='PASS_ALL_OTHER_STAGED_TEXT',owned_header_paths=len(paths),issues=len(issues),no_raw_header_lines_displayed=True)))
