from pathlib import Path
import sys,subprocess,re,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
root=io.BASE+'/release_lint';io.local(root).mkdir(exist_ok=False)
first=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);assert first.returncode==2 or first.returncode==1
for label,data in [('stdout',first.stdout),('stderr',first.stderr)]:
 assert len(data)<=2**20;io.local(root+'/fresh_full_check_'+label+'.bin').open('xb').write(data)
paths=set();messages=0
for line in first.stdout.decode('utf8').splitlines():
 match=re.fullmatch(r'(results/E1003/v1/qualification/.+/headers\.bin):[0-9]+: (new blank line at EOF\.|trailing whitespace\.)',line)
 if match:paths.add(match.group(1));messages+=1
 elif line in ['+X-Owned: ','']:pass
 else:raise ValueError('Unclassified staged lint diagnostic: '+line)
assert paths
f=io.read(io.FREEZE);checked={}
for path in sorted(paths):
 raw=io.local(path).read_bytes();assert io.sha(path)==f['bindings'][path];index=subprocess.run(['git','show',':'+path],cwd=R,capture_output=True,check=True).stdout;assert index==raw;checked[path]=hashlib.sha256(index).hexdigest()
second=subprocess.run(['git','diff','--cached','--check','--','.',':(exclude,glob)results/E1003/v1/qualification/**/headers.bin'],cwd=R,capture_output=True)
for label,data in [('stdout',second.stdout),('stderr',second.stderr)]:io.local(root+'/non_header_check_'+label+'.bin').open('xb').write(data)
assert second.returncode==0
io.write('data/metadata/E1003_preserved_header_lint_note.json',dict(utc=io.now(),status='PASS_WITH_EXACT_FROZEN_HEADER_EXCEPTIONS',first_initial_tool_lint_output_was_truncated_not_retained_here=True,separate_fresh_complete_lint_capture=True,raw_header_diagnostics=messages,exact_frozen_and_index_byte_checked_headers=checked,non_header_lint_returncode=0,raw_headers_not_whitespace_repaired=True,no_gitattributes_ignore_LFS_or_source_byte_change=True,gitattributes_SHA256=io.sha('.gitattributes')))
print('E1003 lint classified only preserved header bytes; exact freeze/index bytes checked and all other staged paths clean:',len(paths))
