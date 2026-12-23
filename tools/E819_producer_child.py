from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E819_model import forward,requests
input_path=(R/sys.argv[1]).resolve();out=(R/sys.argv[2]).resolve();assert input_path.is_relative_to(R) and out.is_relative_to(R) and not out.exists()
bundle=json.loads(input_path.read_text(encoding='utf8'));records=[forward(r,bundle['table_cells']) for r in requests()]
result=dict(records=records,source_record_only=True,known_development=True,no_physical_encoder=True)
raw=(json.dumps(result,indent=2,ensure_ascii=True)+'\n').encode('utf8');assert len(raw)<=4*1024*1024
with out.open('xb') as f:f.write(raw)
print(json.dumps(dict(records=len(records),supported=sum(x['status']=='SUPPORTED_LITERAL' for x in records),abstained=sum(x['status']=='ABSTAIN_UNCERTAIN_LITERAL' for x in records),bytes=len(raw))))
