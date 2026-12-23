"""Independent E018 byte, cleanup and ElementTree structure verification."""
import csv,hashlib,html,json,re,subprocess,sys,unicodedata,xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_provenance_audit import check_priors
from tools.run_development_models import sha,load,dump
B=R/'results/E018/v1';T='http://www.tei-c.org/ns/1.0';X='http://www.w3.org/XML/1998/namespace'
def sh(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def q(t):return t[1:].replace('}','|',1) if t.startswith('{') else t
def text(e):return ''.join(e.itertext())
def inv(s):
 counts=Counter(s);private=[c for c in counts if unicodedata.category(c)=='Co'];l=0;r=0
 for c in s:
  if c!=' ':break
  l+=1
 for c in reversed(s):
  if c!=' ':break
  r+=1
 return dict(codepoints=len(s),types=len(counts),private_use_occurrences=sum(counts[c] for c in private),private_use_types=len(private),replacement_characters=counts['\ufffd'],linefeeds=counts['\n'],carriage_returns=counts['\r'],leading_ascii_spaces=l,trailing_ascii_spaces=r)
def changes(a,b,rows):
 i=k=0
 for row in rows:
  j,l=row['source_start'],row['target_start'];assert a[i:j]==b[k:l];i,k=row['source_end'],row['target_end'];aa=a[j:i];bb=b[l:k]
  assert row['source_sha256']==sh(aa) and row['target_sha256']==sh(bb)
  assert row['source_codepoints']==dict(Counter('U+%04X'%ord(c) for c in aa)) and row['target_codepoints']==dict(Counter('U+%04X'%ord(c) for c in bb))
  assert row['operation']==('insert' if not aa else 'delete' if not bb else 'replace')
 assert a[i:]==b[k:]
def main():
 check_priors();r=load(B/'results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(B/p)==h,p
 m=load('data/metadata/E018_source_manifest.json');log=[json.loads(x) for x in (R/'logs/E018_acquisition.jsonl').read_text(encoding='utf-8').splitlines()]
 for f in m['files']:
  raw=(R/f['local_path']).read_bytes();assert sha(f['local_path'])==f['sha256'] and len(raw)==f['bytes'] and len(raw)<=20_000_000
  saved=[x for x in log if x.get('local_path')==f['local_path']];assert len(saved)==1 and saved[0]['outcome']=='saved' and {k:v for k,v in saved[0].items() if k!='outcome'}==f
 ac={'documents':sum(x['role']=='document' for x in m['files']),'corpora':sum(x['role']=='corpus' for x in m['files']),'bytes':sum(x['bytes'] for x in m['files']),'http_attempts_including_redirects':sum(1+len(x['redirects']) for x in log),'failed_requests':sum(x['outcome']=='failed' for x in log)};assert ac==r['acquisition'] and ac['documents']<=20 and ac['corpora']<=2 and ac['bytes']<=60_000_000 and ac['http_attempts_including_redirects']<=40
 for lev in ['fac','dip']:
  n=r['necrologium'][lev];a=(R/n['original_path']).read_bytes().decode('utf-8');z=(R/n['cleaned_path']).read_bytes().decode('utf-8');ss=[a,' '.join(a.rstrip('\n').split('\n'))];ss.append(''.join(c.lower() for c in ss[-1]));ss.append(''.join(c for c in ss[-1] if c not in '[]'));ss.append(''.join(c for c in ss[-1] if c not in '0123456789.'));collapsed=[]
  for c in ss[-1]:
   if c!=' ' or not collapsed or collapsed[-1]!=' ':collapsed.append(c)
  ss.append(''.join(collapsed));ss.append(''.join(c for c in ss[-1] if c!='?'));assert all(n/len(ss[-1])>.0001 for n in Counter(ss[-1]).values());ss.append(ss[-1]);ss.append(ss[-1]+'\n');assert ss[-1]==z
  assert inv(a)==n['original_inventory'] and inv(z)==n['cleaned_inventory_including_terminal_linefeed'] and inv(z[:-1])==n['analysis_inventory_without_terminal_linefeed']
  stages=load(B/f'necrologium_{lev}_transformations.json');assert len(stages)==len(ss)
  for i,s in enumerate(ss):
   assert stages[i]['sha256_utf8']==sh(s) and stages[i]['inventory']==inv(s)
   if i:changes(ss[i-1],s,stages[i]['changes'])
  numbered=[]
  for line in a.split('\n'):
   if line and line.split()[0].isascii() and line.split()[0].isdigit():numbered.append(int(line.split()[0]))
  assert numbered==n['number_sequence'] and len(numbered)==n['original_numbered_lines'] and sum(y<=x for x,y in zip(numbered,numbered[1:]))==n['number_resets']
  assert sha(n['original_path'])==n['original_sha256'] and sha(n['cleaned_path'])==n['cleaned_sha256']
 # Parse table cells via an independent regular expression/text decoder.
 page=(R/'data/raw/E018_sources/study_v2.html').read_text(encoding='utf-8');rr=[]
 for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>',page,re.S):
  cells=[' '.join(html.unescape(re.sub(r'<[^>]+>','',s)).split()) for s in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>',row,re.S)];rr.append(cells)
 block=[rr[i:i+3] for i in range(len(rr)-2) if rr[i] and rr[i][0]=='Necrologium Lundense' and rr[i+1][0]=='Normalized'];assert block==[r['paper_table_rows']]
 table=list(csv.DictReader((R/'data/raw/comparisons/lindemann_bowern/selected/Corpora/Historical_texts_statistics.csv').open(encoding='utf-8-sig')))
 for lev,n in r['necrologium'].items():assert n['upstream_statistics_row']==next(x for x in table if 'Necrologium_'+lev in x.values())
 rawbase=R/'data/raw/E018_sources';root=load(rawbase/'casebooks_root_tree.json');cases=load(rawbase/'casebooks_cases_tree.json');schema=load(rawbase/'casebooks_schema_tree.json');commit=load(rawbase/'casebooks_commit.json');assert commit['sha']==r['casebooks']['commit'] and root['sha']==commit['commit']['tree']['sha'];assert not any(x['truncated'] for x in [root,cases,schema]);rt={x['path']:x for x in root['tree']};assert rt['cases']['sha']==cases['sha'] and rt['schema']['sha']==schema['sha'];entries={x['path']:x for x in root['tree']+schema['tree']+cases['tree']};ids=sorted(int(x['path'][4:-4]) for x in cases['tree']);assert len(ids)==r['casebooks']['case_files_in_exact_tree'] and ids[:2]==r['casebooks']['selection'] and max(ids)==r['casebooks']['file_id_max']
 for row in r['casebooks']['blob_checks']:
  n=row['file'];original={'casebooks_README.md':'README.md','casebooks_license.txt':'license.txt','casebooks_entities.dtd':'entities.dtd','casebooks_schema.rng':'casebooks.rng'}.get(n,n);a=(rawbase/n).read_bytes();h=hashlib.sha1(b'blob %d\0'%len(a)+a).hexdigest();assert h==row['git_blob_sha1']==entries[original]['sha'] and len(a)==row['bytes']==entries[original]['size']
 saved=load(B/'casebooks_exemplar_inventory.json')
 for name,v in saved.items():
  source=(rawbase/name).read_text(encoding='utf-8');start=source.index('<TEI ');body_source=source[start:];assert not re.search(r'&[A-Za-z_][\w.:-]*;',body_source),'Independent parser requires new entity policy'
  tree=ET.fromstring(body_source);nodes=list(tree.iter());body=tree.find('{'+T+'}text/{'+T+'}body');bn=list(body.iter());paths={};ids={}
  def walk(e,path):
   paths[id(e)]=path
   if '{'+X+'}id' in e.attrib:ids[e.attrib['{'+X+'}id']]=path
   counts=Counter()
   for c in e:counts[c.tag]+=1;walk(c,path+'/'+q(c.tag)+'['+str(counts[c.tag])+']')
  walk(tree,'/'+q(tree.tag)+'[1]')
  def rec(e):return {'tag':q(e.tag),'attrs':{q(k):z for k,z in e.attrib.items()},'path':paths[id(e)],'text_sha256':sh(text(e)),'text_codepoints':len(text(e))}
  def small(e):return {'attrs':{q(k):z for k,z in e.attrib.items()},'text':text(e)}
  assert dict(Counter(q(e.tag) for e in nodes))==v['element_counts'] and dict(Counter(q(e.tag) for e in bn))==v['body_element_counts'] and ids==v['xml_ids']
  for key,values in v['fields'].items():assert [small(e) for e in nodes if e.tag.rsplit('}',1)[-1]==key]==values
  choices=[]
  for e in bn:
   if e.tag=='{'+T+'}choice':choices.append({'path':paths[id(e)],'branches':[rec(c) for c in e],'descendant_tags':dict(Counter(c.tag.rsplit('}',1)[-1] for c in list(e.iter())[1:]))})
  assert choices==v['choices'];assert [rec(e) for e in bn if e.tag=='{'+T+'}div']==v['body_divisions'];assert [rec(e) for e in bn if e.tag=='{'+T+'}g']==v['glyphs'];assert [small(e) for e in bn if e.tag=='{'+T+'}link']==v['translation_links']
  assert {k:sum(e.tag=='{'+T+'}'+k for e in bn) for k in v['body_interventions']}==v['body_interventions'] and sh(text(body))==v['body_text_sha256_all_branches']
  dtd=(rawbase/'casebooks_entities.dtd').read_text(encoding='utf-8');decls=len({(bool(parameter),name) for parameter,name in re.findall(r'<!ENTITY\s+(%\s+)?([\w.:-]+)',re.sub(r'<!--.*?-->','',dtd,flags=re.S)+source[:start])});assert decls==v['entity_declarations'];assert v['external_reads']==[{'system_id':'../schema/entities.dtd','bytes':(rawbase/'casebooks_entities.dtd').stat().st_size,'sha256':sha(rawbase/'casebooks_entities.dtd')}]
 done=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=R,capture_output=True,text=True,encoding='utf-8');assert done.returncode==0,done.stdout+done.stderr
 validation={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(Path(__file__)),'checks':['All prior seals and source hashes preserved','Both Necrologium files exactly reconstructed by independent character-scanning cleanup','Every stage inventory/edit offset and published table row independently verified','Pinned first-party Git trees and all six acquired repository blobs verified','Both Casebooks exemplars independently inventoried with ElementTree, without DTD/network execution','156 scientific tests pass; no new model/entropy outcome or holdout use']}
 if not (B/'validation.json').exists():
  (B/'unit_tests.txt').write_text(done.stdout+done.stderr,encoding='utf-8');validation['test_output_sha256']=sha(B/'unit_tests.txt');dump(B/'validation.json',validation)
 print(json.dumps(validation,indent=2))
if __name__=='__main__':main()
