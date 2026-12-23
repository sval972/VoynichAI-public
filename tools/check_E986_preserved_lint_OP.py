from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E986_io import read,write,sha,now
n=read('data/metadata/E986_owned_padding_note.json')
p='logs/operational_lint/E986_release_v1/stdout.bin';r=read(n['lint_receipt'])
assert sha(p)==r['raw_outputs']['stdout']['sha256']
for name,v in n['bindings'].items():assert sha(name)==v['sha256']
assert subprocess.run(['git','show',':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
v=subprocess.run(['git','diff','--cached','--check','--','.',':(exclude,literal)'+p],cwd=R,capture_output=True)
folder='logs/operational_lint/E986_preserved_lint_v1';(R/folder).mkdir(exist_ok=False)
for label,raw in [('stdout',v.stdout),('stderr',v.stderr)]:(R/folder/(label+'.bin')).open('xb').write(raw)
write(folder+'/receipt.json',dict(utc=now(),returncode=v.returncode,exception={p:sha(p)},reason='Exact original lint stdout embeds deliberately padded owned fixture lines; original return and bytes preserved, never edited',previous_note_SHA256=sha('data/metadata/E986_owned_padding_note.json'),raw_lines_not_displayed=True))
print(json.dumps(dict(returncode=v.returncode,exact_original_lint_output_exception=1,raw_lines_not_displayed=True)))
raise SystemExit(v.returncode)
