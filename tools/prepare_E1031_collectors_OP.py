"""Scope unchanged E913 block collectors, removing all old scientific selectors."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
before={};after={}
old='tools/E913_producer.py';before[old]=sha(old);s=(R/old).read_text();s=s[:s.index('\ndef link(')];s=s.replace('from tools.E913_seed import URL,CAP','CAP=2**21');s+='''
def collect(raw):
 if type(raw)is not bytes or len(raw)>CAP:raise ValueError('HTML bytes cap')
 text=raw.decode('utf-8-sig','strict')
 if any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('Unicode scalar')
 p=Collector();p.feed(text);p.close();return p.result()
'''
new='tools/E1031_collect_A.py';ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);after[new]=sha(new)
old='tools/E913_reference.py';before[old]=sha(old);s=(R/old).read_text();a=s.index(' identity=[];annotations=[];locators=[]');s=s[:a]+''' for row in records:row['text']=' '.join(row['parsed_text'].split())
 return records
''';s=s.replace('from tools.E913_seed import URL,CAP','CAP=2**21').replace('def normalize(raw):','def collect(raw):');new='tools/E1031_collect_B.py';ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);after[new]=sha(new)
assert all(sha(p)==h for p,h in before.items());write('data/metadata/E1031_collector_preparation.json',dict(utc=now(),original_unchanged=before,new_bindings=after,old_scientific_selectors_removed=True,no_actual_source_HTML_processed=True));print('E1031 scoped streaming/event block collectors prepared; originals unchanged, no actual source processed.')
