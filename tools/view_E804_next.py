from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E804_io as io
def main():
 base='results/E804/v1/catalogue_reading';p=io.read(base+'/plan.json');assert p['ready'] and p['after_terminal_audit'] and io.sha(p['source_path'])==p['source_sha256']
 for c in p['chunks']:
  receipt=io.local(base+f"/view_{c['index']:03d}.json")
  if not receipt.exists():
   b=io.local(c['path']).read_bytes();assert io.sha(c['path'])==c['sha256'] and len(b.decode())==c['characters']
   io.write(receipt.relative_to(io.R).as_posix(),dict(utc=io.now(),chunk=c,emitted_to_guard_log_for_same_agent_reading=True,external_review=False))
   print(b.decode());return
 raise RuntimeError('All chunks already emitted; no repeat')
if __name__=='__main__':main()
