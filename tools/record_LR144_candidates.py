from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR144_io import *
from tools.LR144_policy import tool_text,parse
verify();s,w=tool_text(read(BASE+'/00_search_return.json')['tool_result']);x=parse(s);x.update(utc=now(),wrapper=w,source_sha256=sha(BASE+'/00_search_return.json'),combined_not_per_query=True)
write(BASE+'/candidate_decisions.json',x);print(json.dumps(dict(status=x['status'],candidates=len(x['candidates']),selected=x['selected'],selected_URLs=[x['candidates'][i]['url'] for i in x['selected']])))
