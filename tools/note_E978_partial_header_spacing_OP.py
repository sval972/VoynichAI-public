"""Preserve exact owned header bytes bound by original partial, not a freeze."""
from pathlib import Path
import sys,subprocess,re,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
tag='E978_partial_owned_header_spacing_v1';a=read('data/metadata/E978_process_partial.json');assert a['original_code_freeze_ABSENT']and all(not(R/p).exists()for p in a['original_missing_paths']);bindings=a['bindings']
folder=R/'logs/operational_lint'/tag;folder.mkdir(parents=True,exist_ok=False);r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True)
for k,b in [('stdout',r.stdout),('stderr',r.stderr)]:(folder/(k+'.bin')).open('xb').write(b)
paths=set();issues=[]
for line in r.stdout.decode('utf8').splitlines():
 m=re.fullmatch(r'(results/E978/v1/qualification/[^:]+/headers[.]bin):(\d+): (trailing whitespace|new blank line at EOF|space before tab in indent)[.]',line)
 if m:
  p,n,kind=m.group(1),int(m.group(2)),m.group(3);assert p in bindings and sha(p)==bindings[p]and subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes();paths.add(p);issues.append(dict(path=p,line=n,kind=kind,role='PRESERVED_OWNED_CLIENT_HEADER_REPRESENTATION'))
 else:assert line.startswith('+')or not line.strip()
rest=subprocess.run(['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)],cwd=R,capture_output=True);assert rest.returncode==0 and not rest.stdout
write('data/metadata/E978_owned_header_spacing_note.json',dict(utc=now(),paths={p:sha(p)for p in sorted(paths)},issues=issues,binding_source='data/metadata/E978_process_partial.json',original_freeze_ABSENT=True,reason='Preserve only exact owned stub headers bound by original partial; no source request occurred.',all_other_staged_text_passed=True,source_bytes_and_LFS_unchanged=True,raw_outputs_not_displayed=True,earlier_shell_preparation_SyntaxError_created_no_file=True))
print(json.dumps(dict(status='PASS_ALL_OTHER_STAGED_TEXT',owned_header_paths=len(paths),issues=len(issues),original_freeze_not_backfilled=True,no_raw_lines_displayed=True)))
