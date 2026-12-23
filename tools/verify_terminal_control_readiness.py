import sys,json,hashlib,re,xml.dom.minidom as MD
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse,unquote
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E038/v1';prior=prior_checks();r=load(out/'results.json');reg=load('data/metadata/E038_preregistration.json');assert sha(reg['protocol'])==reg['sha256']==r['protocol_hash'];assert reg['frozen_utc']<r['created_utc'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in r['hashes'].items():assert sha(p)==h,p
assets=load('data/metadata/E038_acquisition.json');assert len({a['path'] for a in assets})==len(assets);core=Counter(a['candidate'] for a in assets if a['kind']=='core');assert max(core.values())<=6;assert sum(a['kind']!='image' for a in assets)<=32;assert sum(a['kind']=='image' for a in assets)<=8;assert max(Counter(a['candidate'] for a in assets if a['kind']=='image').values(),default=0)<=2
assert sum(a.get('bytes',0) for a in assets)==r['acquired_payload_bytes']<=100_000_000
for a in assets:
 if 'sha256' in a:assert sha(a['path'])==a['sha256'] and (ROOT/a['path']).stat().st_size==a['bytes']<=20_000_000
commits={};trees={}
for source,prefix in [('PGP','pgp'),('VIENNA','vienna')]:
 commit=load('data/raw/E038_sources/'+prefix+'_commit.json');tree=load('data/raw/E038_sources/'+prefix+'_tree.json');assert tree['sha']==commit['sha'] and not tree['truncated'];commits[source]=commit['sha'];trees[source]={x['path']:x for x in tree['tree']}
# GitHub echoes a commit ref in the response sha field. Reconstruct binary Git trees,
# including the root, rather than confusing that echo with the commit's tree object.
for source,table in trees.items():
 prefix='pgp' if source=='PGP' else 'vienna';children={}
 for path,e in table.items():
  parent,_,name=path.rpartition('/');children.setdefault(parent,[]).append((name,e))
 for parent,entries in children.items():
  entries.sort(key=lambda x:(x[0]+('/' if x[1]['type']=='tree' else '')).encode())
  payload=b''.join(e['mode'].lstrip('0').encode()+b' '+name.encode()+b'\0'+bytes.fromhex(e['sha']) for name,e in entries)
  actual=hashlib.sha1(b'tree '+str(len(payload)).encode()+b'\0'+payload).hexdigest()
  expected=table[parent]['sha'] if parent else load('data/raw/E038_sources/'+prefix+'_commit.json')['commit']['tree']['sha']
  assert actual==expected,(source,parent)
blobs=0
for a in assets:
 if a['status']!=200 or 'raw.githubusercontent.com' not in a['url']:continue
 bits=urlparse(a['url']).path.strip('/').split('/');version=bits[2];path=unquote('/'.join(bits[3:]));b=(ROOT/a['path']).read_bytes();gitsha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 if a['candidate'] in trees:
  assert version==commits[a['candidate']];assert trees[a['candidate']][path]['sha']==gitsha;blobs+=1
shape=load(out/'sample_shapes.json')
for name in ['vienna_sample38.xml','vienna_sample39.xml']:
 d=MD.parse(str(ROOT/'data/raw/E038_sources'/name));page=d.getElementsByTagName('Page')[0];attrs={x:page.getAttribute(x) for x in ['imageFilename','imageWidth','imageHeight']};lines=d.getElementsByTagName('TextLine');regions=d.getElementsByTagName('TextRegion');assert shape[name]['page']==attrs;assert shape[name]['lines']==len(lines) and shape[name]['regions']==len(regions);assert len({x.getAttribute('id') for x in lines})==len(lines)
 for line in lines:
  us=line.getElementsByTagName('Unicode');assert us and any(x.firstChild and x.firstChild.nodeValue for x in us)
assert shape['image38_size']==[int(shape['vienna_sample38.xml']['page'][x]) for x in ['imageWidth','imageHeight']]
assert len(shape['vienna_page_xml_paths'])==62 and all(x in trees['VIENNA'] for x in shape['vienna_page_xml_paths'])
anchors={'pgp_conventions.txt':['Alef-lamed ligature','Other diacritical symbols should be omitted','expanded or resolved by the editor'], 'pgp_5862.html':['Primary Language','Judaeo-Arabic','1068'],'pgp_citation_windows.html':['Anyone is welcome to use our transcriptions'],'vml_record.html':['715','171','cc-by-4.0','Script Type Classification'],'vienna_guidelines.md':['line filler = [/]','alef lamed ligature','abbreviation mark'],'vienna_README.md':['CC BY 4.0','Existing Transcriptions Used'],'vienna_LICENSE.MD':['Attribution-ShareAlike'],'pinkas.txt':['1500-1800','Frankfurt','Word level segmentation'],'pinkas_code_LICENSE':['MIT License']}
for name,terms in anchors.items():
 s=(ROOT/'data/raw/E038_sources'/name).read_text(encoding='utf-8-sig')
 for term in terms:assert term in s,(name,term)
d=load(out/'readiness.json');assert [c['id'] for c in d['candidates']]==['PGP','VML','PINKAS','VIENNA']
for c in d['candidates']:
 assert set(c['gates'])=={'G1','G2','G3','G4','G5','G6'};assert c['acquisition_ready']==all(c['gates'][g]=='pass' for g in ['G1','G2','G4','G5','G6']);assert c['terminal_interpretation_ready']==all(x=='pass' for x in c['gates'].values())
assert d['decision']==dict(any_acquisition_ready=False,any_terminal_interpretation_ready=False);assert len(load(out/'discovery.json')['queries'])<=8
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),payload_hashes=len(r['hashes']),git_blobs_verified=blobs,documentary_anchor_checks=sum(len(x) for x in anchors.values()),sample_xml_lines=148,candidate_core_attempts=dict(core),visual_or_historical_judgments_independently_verified=False,verifier_sha256=sha('tools/verify_terminal_control_readiness.py'))
p=out/'validation.json'
if not p.exists():dump(p,v)
print(v)
