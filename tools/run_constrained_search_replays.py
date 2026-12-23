"""Run two independent E076 verification processes at a time, with per-job checkpoints."""
import sys,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha
out=ROOT/'results/E076/v1';m=load(out/'manifest.json');assert m['status']=='search_complete';(out/'replay').mkdir(exist_ok=True)
def verify(job):
 name=job['name'];result=out/'replay'/f'{name}.json'
 if result.exists():
  r=load(result);assert r['status']=='pass' and r['verifier_sha256']==sha('tools/verify_constrained_search_job.py') and r['replay_sha256']==sha('tools/replay_bag_search_v3.py');return name+' preserved replay'
 log=out/'replay'/f'{name}.txt';assert not log.exists()
 with log.open('wb') as f:p=subprocess.run([sys.executable,'-u',str(ROOT/'tools/verify_constrained_search_job.py'),name],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=600)
 assert p.returncode==0,(name,log.read_text(encoding='utf-8'));return name+' verified'
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(verify,j) for j in m['jobs']]
 for future in concurrent.futures.as_completed(futures):print(future.result(),flush=True)
