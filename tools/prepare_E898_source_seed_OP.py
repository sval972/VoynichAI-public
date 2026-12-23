from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
p='data/raw/catalogue/E896/entity.bin';a=read('results/E896/v1/independent_audit.json');assert sha(p)==a['bindings'][p]
items=read(p)['message']['items'];selected=[x for x in items if x.get('DOI')=='10.21203/rs.3.rs-9755825/v1'];assert len(selected)==1
x=selected[0];links=[v for v in x['link']if v.get('content-type')=='text/html'];assert len(links)==1
write('data/metadata/E898_source_seed.json',dict(utc=now(),parent_path=p,parent_SHA256=sha(p),prior_catalogue_scope='E896',DOI=x['DOI'],title=x['title'],authors=x.get('author'),literal_publisher_HTML_URL=links[0]['URL'],metadata_assertion_not_article_identity_or_method=True,prior_title_DOI_exposed_but_no_abstract_or_body_read=True,no_network=True))
print(json.dumps({'DOI':x['DOI'],'literal_publisher_HTML_URL':links[0]['URL'],'metadata_only':True}))
