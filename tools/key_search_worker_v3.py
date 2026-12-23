"""E066 worker reads exactly one optimizer request; no evaluation ledger imports."""
import sys,json,gzip,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.models.bag_key_search_v3 import search
request_path=Path(sys.argv[1]).resolve();output=Path(sys.argv[2]).resolve();start=int(sys.argv[3]);assert request_path.is_relative_to(ROOT) and output.is_relative_to(ROOT) and not output.exists()
r=json.loads(request_path.read_text(encoding='utf-8'));t=time.perf_counter();result=search(r,start)
output.write_bytes(gzip.compress((json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'),mtime=0));print(json.dumps(dict(view=r['view'],start=start,elapsed_seconds=time.perf_counter()-t,initial_score=result['initial_score'],final_score=result['final_score'],greedy_local_optimum=result['greedy_local_optimum'])),flush=True)
