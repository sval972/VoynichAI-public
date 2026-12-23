from pathlib import Path
import sys,re,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E981_io as io
p=io.BASE+'/raw/headers.bin';receipt=io.read(io.SOURCE);h=receipt['header_representation_SHA256'];assert io.sha(p)==h and io.local(p).stat().st_size<=2**20 and subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
folder=io.local('logs/operational_lint/E981_actual_client_headers_v1');folder.mkdir(exist_ok=False);r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
for k,b in [('stdout',r.stdout),('stderr',r.stderr)]: (folder/(k+'.bin')).open('xb').write(b)
issues=[]
for line in r.stdout.decode().splitlines():
 m=re.fullmatch(re.escape(p)+r':(\d+): (trailing whitespace|new blank line at EOF|space before tab in indent)[.]',line)
 if m:issues.append(dict(path=p,line=int(m.group(1)),kind=m.group(2)))
 else:assert line.startswith('+')or not line.strip()
rest=subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)'+p],cwd=R,capture_output=True);assert rest.returncode==0 and not rest.stdout and len(issues)==1
io.write('data/metadata/E981_client_header_spacing_note.json',dict(utc=io.now(),path=p,SHA256=h,bytes=io.local(p).stat().st_size,issues=issues,role='PRESERVED_ACTUAL_GET_CLIENT_HEADER_REPRESENTATION_NOT_WIRE_OCTETS',raw_lint_outputs={k:(folder/(k+'.bin')).relative_to(R).as_posix()for k in ['stdout','stderr']},all_other_staged_text_passed=True,no_raw_header_lines_displayed=True,no_source_trim_or_attribute_change=True));print('One client-header spacing diagnostic preserved exactly; all other staged text passed, no raw header displayed.')
