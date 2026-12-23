from pathlib import Path
import sys,zipfile,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E517_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E517_resolution_binding_v1.json')['bindings']);env=Path(p['env_path']);main=next(r for r in load('results/E517/v1/wheel_receipts.json') if r['name'].lower().replace('_','-')=='indic-transliteration');checked=[]
with zipfile.ZipFile(main['raw_path']) as z:
 for member in z.infolist():
  if member.is_dir() or not member.filename.startswith('indic_transliteration/'):continue
  target=(env/member.filename).resolve();assert target.is_relative_to(env.resolve());source=z.read(member);assert target.read_bytes()==source;checked.append(dict(path=target.relative_to(Path.cwd()).as_posix(),sha256=hashlib.sha256(source).hexdigest(),bytes=len(source)))
assert checked;dump(Path('results/E517/v1/independent_core_payload_audit.json'),dict(status='pass',source_wheel_sha256=main['sha256'],core_files_checked=len(checked),all_core_code_and_data_exact_from_wheel=True,paths=checked,no_corpus_or_candidate_values=True));print(dict(core_files_checked=len(checked)),flush=True)
