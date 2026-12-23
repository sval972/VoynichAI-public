from pathlib import Path
from collections import Counter,defaultdict
import xml.etree.ElementTree as E,sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
OUT=Path('results/E111/v1');p=Path('data/raw/E111_sources/canon_current.xml');root=E.parse(p).getroot();ns={'t':'http://www.tei-c.org/ns/1.0'};rows=[];book=0
local=lambda t:t.rsplit('}',1)[-1]
def walk(el,path,parent,book):
 if local(el.tag)=='div' and el.attrib.get('type')=='book':book=int(path.rsplit('div[',1)[1].split(']')[0])
 if local(el.tag) in ['div','head','p','add','choice','sic','corr']:
  text=''.join(el.itertext());rows.append(dict(path=path,parent=parent,tag=local(el.tag),attributes=el.attrib,book=book,decoded_characters=len(text),decoded_text_sha256=hashlib.sha256(text.encode()).hexdigest()))
 counts=Counter()
 for child in el:
  tag=local(child.tag);counts[tag]+=1;walk(child,path+'/'+tag+'['+str(counts[tag])+']',path,book)
walk(root,'/TEI[1]',None,None)
body=root.find('t:text/t:body',ns);books=[]
for i,el in enumerate([c for c in body if local(c.tag)=='div'],1):books.append(dict(book=i,attributes=el.attrib,tag_counts=dict(Counter(local(x.tag) for x in el.iter())),direct_children=len(el)))
header=root.find('t:teiHeader',ns);metadata=dict(version=header.find('.//t:edition',ns).text,licence=header.find('.//t:licence',ns).attrib,licence_text=''.join(header.find('.//t:licence',ns).itertext()),responsibilities=[dict(role=''.join(x.find('t:resp',ns).itertext()),names=[''.join(y.itertext()) for y in x.findall('t:name',ns)]) for x in header.findall('.//t:respStmt',ns)],bibliography=''.join(header.find('.//t:bibl',ns).itertext()))
text=''.join(body.itertext());summary=dict(source=p.as_posix(),sha256=sha(p),metadata=metadata,tag_counts=dict(Counter(local(x.tag) for x in root.iter())),books=books,selected_nodes=len(rows),literal_angle_characters=dict(left=text.count('<'),right=text.count('>')),literal_square_characters=dict(left=text.count('['),right=text.count(']')),interpretation='TEI tree paths and decoded text hashes only. No reading view, corpus normalization or old/new paragraph concordance created. Literal brackets remain uninterpreted editorial/text characters.',old_version='0.2.0',old_source_unchanged=True,old_hierarchy_gate='unresolved',new_source_gate='explicit hierarchy recovered; extraction and editorial-layer policy require separate registration',main_holdout_used=False)
dump(OUT/'xml_nodes.json',rows);dump(OUT/'xml_summary.json',summary);print({k:v for k,v in summary.items() if k in ['tag_counts','books','literal_angle_characters','literal_square_characters','selected_nodes']})
