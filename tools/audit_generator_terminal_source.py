"""E039: preserve bounded static source anchors; never execute the generator."""
import sys, hashlib
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
OUT=ROOT/'results/E039/v1'
assert not OUT.exists() or not any(OUT.iterdir());OUT.mkdir(parents=True,exist_ok=True)
prior=prior_checks();reg=load('data/metadata/E039_preregistration.json')
assert sha(reg['protocol'])==reg['sha256']
specs={
 'SelfCitationTextGenerator.java':[(119,144),(155,178),(224,304),(313,356)],
 'Glyph.java':[(28,32),(57,69),(97,126),(153,197),(218,268),(301,355),(493,513)],
 'GlyphGroup.java':[(23,68),(85,90)],
 'SlimGroupMorpher.java':[(48,188),(206,216)],
 'AbstractBaseGroupMorpher.java':[(350,389)],
 'Config.java':[(255,272),(301,316),(448,484)],
 'FileTools.java':[(36,47),(71,83)],
 'conf.properties':[(22,46),(48,83)]}
anchors=[];sources=[];tree=load('data/raw/E024_sources/tree.json')['tree'];manifest=load('results/E026/v1/manifest.json')
for name,ranges in specs.items():
 p='data/raw/'+('E025' if name=='GlyphGroup.java' else 'E024')+'_sources/'+name
 raw=(ROOT/p).read_bytes();lines=raw.decode().splitlines()
 entries=[x for x in tree if x['type']=='blob' and x['path'].split('/')[-1]==name and (name!='conf.properties' or x['path']=='source/src/main/resources/conf.properties')];assert len(entries)==1
 gitblob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert gitblob==entries[0]['sha']
 sources.append(dict(path=p,sha256=sha(p),upstream_path=entries[0]['path'],git_blob=gitblob))
 for a,b in ranges:anchors.append(dict(path=p,start=a,end=b,text='\n'.join(lines[a-1:b])))
adapt=[]
for x in manifest['adaptations']['primary']:
 if Path(x['original']).name in specs:
  assert sha(x['original'])==x['original_sha256'] and sha(x['adapted'])==x['adapted_sha256']
  adapt.append(x)
dump(OUT/'anchors.json',anchors)
dump(OUT/'results.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=sha(reg['protocol']),prior_unique_hash_checks=len(prior),sources=sources,adaptations=adapt,terminal_map=[['ol','om'],['or','om'],['al','am'],['ar','am'],['om','og'],['am','ag'],['im','mg'],['in','n'],['iin','im'],['iiin','im']],observations={'trigger':'availablePlaceInLine - morphedGroup.length() <= 0','deterministic_within_trim':True,'post_trim_fit_required':True,'physical_last_position_guaranteed':False,'activation_frequency_measured':False,'no_new_execution':True},operations=['Initial shell regex quoting failed before successful source reads; no source or result changed.','Initial recorder assumed unique upstream basename; conf.properties has executable and resource copies. Resolved to E024-pinned source/src/main/resources/conf.properties; initial code preserved, no results had been written. Dependent verifier reported missing results. Static documentary audit; source semantics are review judgment, not formal verification.']))
print({'status':'recorded','sources':len(sources),'anchors':len(anchors)})
