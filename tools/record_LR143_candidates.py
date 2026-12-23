from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR143_io import read,write,verify,BASE,now,sha
from tools.LR143_policy import tool_text,parse
verify();raw=read(BASE+'/00_search_return.json');text,wrapper=tool_text(raw['tool_result']);out=parse(text)
out.update(utc=now(),wrapper=wrapper,raw_return_sha256=sha(BASE+'/00_search_return.json'),per_query_zero_counts_inferred=False,search_pool_not_independent_replication=True,source=BASE+'/00_search_return.json')
write(BASE+'/candidate_decisions.json',out)
print(__import__('json').dumps(dict(status=out['status'],wrapper=wrapper,candidates=len(out['candidates']),selected=out['selected'],selected_URLs=[out['candidates'][i]['url'] for i in out['selected']],unparsed_blocks=out['unparsed_blocks'])))
