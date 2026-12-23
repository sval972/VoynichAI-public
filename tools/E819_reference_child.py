from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E819_reference import requests,check
paths=[(R/p).resolve() for p in sys.argv[1:]];assert len(paths)==3 and all(p.is_relative_to(R) for p in paths)
bundle=json.loads(paths[0].read_text(encoding='utf8'));actual=json.loads(paths[1].read_text(encoding='utf8'));want=requests()
assert set(actual)=={'records','source_record_only','known_development','no_physical_encoder'} and actual['source_record_only'] is True and actual['known_development'] is True and actual['no_physical_encoder'] is True
records=actual['records'];assert type(records)==list and len(records)==70
assert all(check(record,request,bundle['table_cells']) for record,request in zip(records,want))
summary=dict(status='PASS_EXACT70_SOURCE_RECORDS',checked_records=70,supported=sum(x['status']=='SUPPORTED_LITERAL' for x in records),abstained=sum(x['status']=='ABSTAIN_UNCERTAIN_LITERAL' for x in records),uncertain_literal_leaks=sum(x['status']=='ABSTAIN_UNCERTAIN_LITERAL' and x['literal'] is not None for x in records),independent_producer_import=False)
assert summary['supported']+summary['abstained']==70 and summary['uncertain_literal_leaks']==0
with paths[2].open('x',encoding='utf8') as f:json.dump(summary,f,indent=2);f.write('\n')
print(json.dumps(summary))
