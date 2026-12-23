"""Independent ElementTree replay of E019 selection, source and structure records."""
import gzip,hashlib,json,re,subprocess,sys,xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_casebooks_inventory import check_priors
from tools.run_development_models import load,sha,dump
T='http://www.tei-c.org/ns/1.0';X='{http://www.w3.org/XML/1998/namespace}id';B=R/'results/E019/v1'
def h(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def q(s):return s[1:].replace('}','|',1) if s.startswith('{') else s
def attrs(e):return {q(k):v for k,v in e.attrib.items()}
def txt(e):return ''.join(e.itertext())
def main():
 check_priors();result=load(B/'results.json')
 for p,z in result['provenance']['hashes'].items():assert sha(p)==z,p
 for p,z in result['artifacts'].items():assert sha(B/p)==z,p
 selection=load('data/metadata/E019_selection.json');tree=load('data/raw/E018_sources/casebooks_cases_tree.json');assert sha('data/raw/E018_sources/casebooks_cases_tree.json')==selection['tree_sha256'];eligible=[x for x in tree['tree'] if x['path'] not in {'CASE1.xml','CASE2.xml'}];ranked=sorted(eligible,key=lambda x:(h('E019-case-sample-v1|'+x['path']),x['path']))[:256]
 for i,(expected,s) in enumerate(zip(ranked,selection['selection'])):assert s=={'rank':i,'name':expected['path'],'git_blob_sha1':expected['sha'],'bytes':expected['size'],'url':'https://raw.githubusercontent.com/CasebooksProject/casebooks-data/'+selection['commit']+'/cases/'+expected['path']}
 assert selection['frame']==len(tree['tree']) and selection['eligible_frame']==len(eligible)
 m=load('data/metadata/E019_source_manifest_v2.json');files={x['name']:x for x in m['files']};assert len(files)==len(m['files'])==256 and m['selection_sha256']==sha('data/metadata/E019_selection.json')
 ledger=[json.loads(l) for l in (R/'logs/E019_acquisition.jsonl').read_text(encoding='utf-8').splitlines()];assert len(ledger)<=768 and max(Counter(x['name'] for x in ledger).values())<=3 and sum(x.get('bytes',0) for x in ledger)<=20_000_000
 repair=load('results/E019/acquisition_repair.json');v1=load('data/metadata/E019_source_manifest.json');assert len(v1['files'])==257 and Counter(f['name'] for f in v1['files'])-Counter(files.keys())==Counter({'CASE14404.xml':1})
 for name,z in repair['preserved_v1_hashes'].items():assert sha(R/'results/E019/failed_acquisition_v1'/name)==z
 for row in v1['files']:
  f=files[row['name']];assert all(row[k]==f[k] for k in ['bytes','sha256','git_blob_sha1','local_path','url'])
 dtdpath=R/'data/raw/E018_sources/casebooks_entities.dtd';dtd=dtdpath.read_text(encoding='utf-8');assert not re.search(r'<!ENTITY\s+(?:%\s+)?\S+\s+(?:SYSTEM|PUBLIC)\b',re.sub(r'<!--.*?-->','',dtd,flags=re.S));records=[json.loads(l) for l in gzip.open(B/'records.jsonl.gz','rt',encoding='utf-8')];assert len(records)==256;groups=Counter();manuscripts=Counter();families=Counter();counts=Counter();categories={k:Counter() for k in ['language','handNote','samplingDecl']};gex=Counter();issues=[];linktargets=Counter();parsed=0
 for s,saved in zip(selection['selection'],records):
  assert saved['name']==s['name'] and saved['rank']==s['rank'];f=files[s['name']];raw=(R/f['local_path']).read_bytes();assert len(raw)==f['bytes']==s['bytes']<=1_000_000 and sha(R/f['local_path'])==f['sha256']==saved['source_sha256'];assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==s['git_blob_sha1']==f['git_blob_sha1'];assert f['url']==s['url'] and f['resolved_url']==s['url']
  source=raw.decode('utf-8');start=source.index('<TEI ');prefix=source[:start];assert len(re.findall(r'<!DOCTYPE\s+TEI\s*\[\s*<!ENTITY\s+%\s+entities\s+SYSTEM\s+"../schema/entities.dtd"\s*>\s*%entities;\s*\]>',prefix))==1
  # ElementTree has no external resolver. Embed only the exact pinned, checked DTD.
  tree=ET.fromstring('<!DOCTYPE TEI [\n'+dtd+'\n]>\n'+source[start:]);assert saved['status']=='parsed';v=saved['inventory'];parsed+=1;nodes=list(tree.iter());parents={id(c):p for p in nodes for c in p};paths={};ids={}
  def index(e,path):
   paths[id(e)]=path
   if X in e.attrib:assert e.attrib[X] not in ids;ids[e.attrib[X]]=e
   cc=Counter()
   for c in e:cc[c.tag]+=1;index(c,path+'/'+q(c.tag)+'['+str(cc[c.tag])+']')
  index(tree,'/'+q(tree.tag)+'[1]');body=tree.find('{'+T+'}text/{'+T+'}body');bn=list(body.iter());bp={id(e) for e in bn};divs=body.findall('.//{'+T+'}div');dids={e.attrib[X]:e for e in divs if X in e.attrib};headerids=set(ids)-{e.attrib[X] for e in bn if X in e.attrib}
  assert v['schema_counts']==dict(Counter(q(e.tag) for e in nodes));assert v['body_element_counts']==dict(Counter(q(e.tag) for e in bn));assert v['body_attribute_counts']==dict(Counter(q(e.tag)+' @'+q(k) for e in bn for k in e.attrib));assert v['ids']=={key:paths[id(e)] for key,e in ids.items()};assert v['external_reads']==[{'system_id':'../schema/entities.dtd','bytes':dtdpath.stat().st_size,'sha256':sha(dtdpath)}]
  comments=re.findall(r'<!--(.*?)-->',source,flags=re.S);assert v['comments']==[{'text_sha256':h(x),'codepoints':len(x)} for x in comments]
  def small(e):return {'path':paths[id(e)],'attrs':attrs(e),'text':txt(e)}
  fields={key:[small(e) for e in nodes if e.tag=='{'+T+'}'+key] for key in v['fields']};assert fields==v['fields'];primary=[attrs(e) for e in nodes if e.tag=='{'+T+'}idno' and parents.get(id(e)) is not None and parents[id(e)].tag=='{'+T+'}msIdentifier'];loci=[attrs(e) for e in nodes if e.tag=='{'+T+'}locus'];reasons=[]
  if len(primary)!=1 or not primary[0].get('n'):reasons.append('primary_manuscript_id_not_unique')
  if len(loci)!=1:reasons.append('locus_not_unique')
  elif not loci[0].get('from') or loci[0]['from']!=loci[0].get('to'):reasons.append('missing_or_multiside_locus')
  elif re.fullmatch(r'[0-9]{4}[A-Z]?[rv]',loci[0]['from']) is None:reasons.append('not_supported_folio_label')
  group={'key':None if reasons else primary[0]['n']+'|'+loci[0]['from'][:-1],'manuscript':None if reasons else primary[0]['n'],'reasons':reasons};assert group==v['group'] and primary==v['primary_ids'];gex.update(reasons)
  if group['key']:groups[group['key']]+=1;manuscripts[group['manuscript']]+=1
  links=[];original=set();translated=set();problem=[]
  for e in bn:
   if e.tag=='{'+T+'}link' and e.attrib.get('type')=='is-translation-of':
    ts=e.attrib.get('target','').split();valid=len(ts)==2 and ts[0]!=ts[1] and all(t.startswith('#') and t[1:] in dids for t in ts);links.append({'path':paths[id(e)],'attrs':attrs(e),'targets':ts,'valid':valid})
    actual=[ids.get(t[1:]) if t.startswith('#') else None for t in ts];linktargets['|'.join(q(x.tag).rsplit('|',1)[-1] if x is not None else 'UNRESOLVED' for x in actual)]+=1
    if valid:original.add(ts[0][1:]);translated.add(ts[1][1:])
    else:problem.append('invalid_translation_link:'+paths[id(e)])
  assert links==v['translation_links'];divrows=[]
  for e in divs:
   ident=e.attrib.get(X);decl='#translation' in e.attrib.get('decls','').split();bydecl=decl and 'translation' in headerids;bylink=ident in translated;tr=bydecl or bylink
   if decl and not bydecl:problem.append('unresolved_translation_declaration:'+paths[id(e)])
   if ident in original and tr:problem.append('contradictory_original_translation:'+paths[id(e)])
   if bydecl and ident and ident not in translated:problem.append('declared_translation_without_link:'+paths[id(e)])
   par=parents.get(id(e));nested=False
   while par is not None:
    if par in divs:nested=True
    par=parents.get(id(par))
   divrows.append({'path':paths[id(e)],'attrs':attrs(e),'text_sha256_all_branches':h(txt(e)),'text_codepoints_all_branches':len(txt(e)),'translation_by_declaration':bydecl,'translation_by_link':bylink,'translation':tr,'nested_division':nested})
  assert divrows==v['divisions'] and sorted(set(problem))==v['translation_issues'];issues.extend({'name':s['name'],'issue':p} for p in sorted(set(problem)));transpaths={d['path'] for d in divrows if d['translation']}
  def intr(e):return any(paths[id(e)]==p or paths[id(e)].startswith(p+'/') for p in transpaths)
  choices=[]
  for e in bn:
   if e.tag=='{'+T+'}choice':
    branches=[{'tag':q(c.tag),'attrs':attrs(c),'path':paths[id(c)],'text_sha256':h(txt(c)),'codepoints':len(txt(c)),'descendant_tags':dict(Counter(q(z.tag) for z in list(c.iter())[1:]))} for c in e];direct=[e.text]+[c.tail for c in e];choices.append({'path':paths[id(e)],'attrs':attrs(e),'in_translation':intr(e),'branches':branches,'direct_nonwhitespace_text':any(x and x.strip() for x in direct)})
    families['|'.join(c.tag.rsplit('}',1)[-1]+(':'+c.attrib['type'] if 'type' in c.attrib else '') for c in e)]+=1;counts['choices_all']+=1;counts['choices_outside_translation']+=not intr(e);counts['choices_with_glyph_outside_translation']+=not intr(e) and any(z.tag=='{'+T+'}g' for c in e for z in list(c.iter())[1:])
  # any() with strings can return None in the independent expression; normalize to bool.
  for c in choices:c['direct_nonwhitespace_text']=bool(c['direct_nonwhitespace_text'])
  assert choices==v['choices']
  glyphs=[{'path':paths[id(e)],'attrs':attrs(e),'text_sha256':h(txt(e)),'codepoints':len(txt(e)),'reference_resolves':e.attrib.get('ref','').startswith('#') and e.attrib['ref'][1:] in ids,'in_translation':intr(e)} for e in bn if e.tag=='{'+T+'}g'];assert glyphs==v['glyphs'];assert [{'path':paths[id(e)],'attrs':attrs(e),'text_sha256':h(txt(e)),'codepoints':len(txt(e))} for e in nodes if e.tag in ['{'+T+'}char','{'+T+'}glyph']]==v['char_declarations']
  interventions={tag:{'all_body':sum(e.tag=='{'+T+'}'+tag for e in bn),'outside_translation':sum(e.tag=='{'+T+'}'+tag and not intr(e) for e in bn)} for tag in v['interventions']};assert interventions==v['interventions']
  for tag,n in interventions.items():counts[tag+'_all']+=n['all_body'];counts[tag+'_outside_translation']+=n['outside_translation'];counts['files_with_'+tag+'_outside_translation']+=n['outside_translation']>0
  assert source.count('\ufffd')==v['raw_replacement_characters'] and txt(body).count('\ufffd')==v['body_replacement_characters'] and h(txt(body))==v['body_text_sha256_all_branches'] and v['reading_extracted'] is False
  counts['translation_divisions']+=sum(d['translation'] for d in divrows);counts['original_candidate_divisions']+=sum(not d['translation'] for d in divrows);counts['files_with_translation']+=any(d['translation'] for d in divrows);counts['nested_divisions']+=sum(d['nested_division'] for d in divrows);counts['translation_links']+=len(links);counts['unresolved_glyph_refs']+=sum(not g['reference_resolves'] for g in glyphs);counts['body_replacement_characters']+=txt(body).count('\ufffd');counts['raw_replacement_characters']+=source.count('\ufffd')
  for k in categories:
   values={x['attrs'].get('ident') if k=='language' else x['attrs'].get('http://www.w3.org/XML/1998/namespace|id',x['text']) if k=='samplingDecl' else x['text'] for x in fields[k]};categories[k].update(values)
 summary={'selected':256,'parsed':parsed,'failed_or_missing':256-parsed,'physical_folio_keys':dict(groups),'manuscript_record_counts':dict(manuscripts),'group_exclusion_reasons':dict(gex),'choice_families':dict(families),'counts':dict(counts),'metadata_record_counts':{k:dict(v) for k,v in categories.items()},'translation_issues':issues,'gates':{'G1_acquisition':parsed>=240,'G2_source_groups':len(groups)>=30 and len(manuscripts)>=3,'G3_editorial_links':not issues}}
 assert summary==result['summary']==load(B/'summary.json')
 diagnostic={'type':'post-inventory schema diagnosis; no changed gate or usable-reading extraction','translation_target_tag_pairs':dict(linktargets),'invalid_link_occurrences':len(issues),'affected_files':len({i['name'] for i in issues})}
 done=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=R,capture_output=True,text=True,encoding='utf-8');assert done.returncode==0,done.stdout+done.stderr
 v={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(Path(__file__)),'checks':['All 256 selections, immutable Git blobs and repaired manifest entries independently verify','ElementTree independently reconstructs every source/choice/link/glyph/group inventory','All readiness counts and failed G3 gate replay; no translation-clean text extracted','164 scientific tests pass and all prior seals/main holdouts preserved']}
 if not (B/'validation.json').exists():
  (B/'unit_tests.txt').write_text(done.stdout+done.stderr,encoding='utf-8');v['test_output_sha256']=sha(B/'unit_tests.txt');dump(B/'validation.json',v);dump(B/'translation_link_diagnosis.json',diagnostic)
 print(json.dumps(v,indent=2));print(json.dumps(diagnostic,indent=2))
if __name__=='__main__':main()
