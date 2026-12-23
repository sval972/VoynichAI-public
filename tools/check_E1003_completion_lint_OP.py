from pathlib import Path
import sys,subprocess,re,base64,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
manifest=io.read('results/E1003/report_artifact_manifest.json');capture=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True);assert capture.returncode in [0,1,2];assert len(capture.stdout)+len(capture.stderr)<2**20
io.write('logs/git_checks/E1003_completion_lint_capture_v1.json',dict(utc=io.now(),command=['git','diff','--cached','--check'],returncode=capture.returncode,stdout_base64=base64.b64encode(capture.stdout).decode('ascii'),stderr_base64=base64.b64encode(capture.stderr).decode('ascii'),stdout_SHA256=hashlib.sha256(capture.stdout).hexdigest(),stderr_SHA256=hashlib.sha256(capture.stderr).hexdigest(),fresh_operational_capture_not_original_source_reading=True))
paths=set();in_header=False
for line in capture.stdout.decode('utf8').splitlines():
 match=re.fullmatch(r'(results/E1003/v1/raw/[01]/headers\.bin):[0-9]+: (new blank line at EOF\.|trailing whitespace\.)',line)
 if match:paths.add(match.group(1));in_header=True
 elif line.startswith('+')and in_header:pass
 elif line=='':pass
 else:raise ValueError('Unclassified completion lint diagnostic')
checked={}
for path in sorted(paths):
 raw=io.local(path).read_bytes();assert io.sha(path)==manifest['hashes'][path];index=subprocess.run(['git','show',':'+path],cwd=R,capture_output=True,check=True).stdout;assert index==raw;checked[path]=hashlib.sha256(index).hexdigest()
args=['git','diff','--cached','--check','--','.']+[':(exclude)'+p for p in sorted(paths)];clean=subprocess.run(args,cwd=R,capture_output=True);assert clean.returncode==0
io.write('data/metadata/E1003_completion_lint_note.json',dict(utc=io.now(),status='PASS_WITH_EXACT_SEALED_RAW_HEADER_EXCEPTIONS',raw_header_index_and_seal_byte_checks=checked,remaining_staged_lint_returncode=0,no_raw_source_or_tracking_change=True,gitattributes_SHA256=io.sha('.gitattributes'),full_fresh_diagnostic_capture='logs/git_checks/E1003_completion_lint_capture_v1.json'))
print('E1003 completion whitespace checks passed; exact sealed raw headers preserved:',len(paths))
