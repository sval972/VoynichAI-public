from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
p='results/E1030/v1/source_reading/whole_source_utf8.txt';h='5a5169d8e4e2f66508add45c4247bcb43dc262ec700804866260a126f030e930'
drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),'data/metadata/E1034_known_lead_SHA_history.json')
i=read('results/E1030/v1/source_reading/intent.json');r=read('results/E1030/v1/source_reading/return.json')
assert i['path']==p and i['SHA256']==h and r['status']=='COMPLETE' and sha(p)==h
s=(R/p).read_bytes().decode('utf8');literal='UJI Pen Characters (Version 2)';assert s.count(literal)==1;a=s.index(literal)
write('data/metadata/E1034_lead_review.json',dict(utc=now(),source_path=p,source_SHA256=h,prior_complete_reading=True,known_literal=literal,start=a,end=a+len(literal),literal_occurrences=1,new_human_source_view=False,new_discovery_query=False,namespace_history='data/metadata/E1034_UCI_namespace_history.json',known_hash_history='data/metadata/E1034_known_lead_SHA_history.json',manual_review='Bounded authored report/protocol search UJI Pen Characters/UNIPEN found only E1030 historical preregistration mention of UNIPEN; no completed UJI target entry found. This is not first-use, independence or pristine evidence. Full repository history beyond bounded review remains unknown.',closed_routes=['E1032 UCI175 bundle/body absent/no retry','E1033 README prefix negative/no new grammar or tail','E1029 IAM exact route unavailable/no alternative'],same_provider_not_independent_corpus=True))
print('Known already-read UJI label provenance verified; no source prose or new source view.')
