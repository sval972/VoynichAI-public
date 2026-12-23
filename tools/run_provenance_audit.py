"""Execute frozen E018 provenance inventory, never train a model."""
import csv,hashlib,json,re,sys,time
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_matched_prediction import check_priors as older
from tools.run_development_models import load,sha,dump
from src.corpus.provenance_audit import cleaning_stages,text_inventory,edits,case_inventory,sha_text

def check_priors():
 older();b=R/'results/E017/v1';r=load(b/'results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(b/p)==h,p
 for p,h in load('results/E017/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p
class Rows(HTMLParser):
 def __init__(self):super().__init__();self.rows=[];self.row=None;self.cell=None
 def handle_starttag(self,t,a):
  if t=='tr':self.row=[]
  elif t in ['td','th'] and self.row is not None:self.cell=[]
 def handle_data(self,s):
  if self.cell is not None:self.cell.append(s)
 def handle_endtag(self,t):
  if t in ['td','th'] and self.cell is not None:self.row.append(' '.join(''.join(self.cell).split()));self.cell=None
  elif t=='tr' and self.row is not None:self.rows.append(self.row);self.row=None

def main():
 b=R/'results/E018/v1';assert not b.exists();check_priors();b.mkdir(parents=True);start=time.perf_counter();raw=R/'data/raw/E018_sources';m=load('data/metadata/E018_source_manifest.json');ledger=[json.loads(s) for s in (R/'logs/E018_acquisition.jsonl').read_text(encoding='utf-8').splitlines()]
 for f in m['files']:assert sha(f['local_path'])==f['sha256'] and (R/f['local_path']).stat().st_size==f['bytes']
 acquisition={'documents':sum(f['role']=='document' for f in m['files']),'corpora':sum(f['role']=='corpus' for f in m['files']),'bytes':sum(f['bytes'] for f in m['files']),'http_attempts_including_redirects':sum(1+len(f['redirects']) for f in ledger),'failed_requests':sum(f['outcome']=='failed' for f in ledger)}
 assert acquisition['documents']<=20 and acquisition['corpora']<=2 and acquisition['bytes']<=60_000_000 and acquisition['http_attempts_including_redirects']<=40
 selected=R/'data/raw/comparisons/lindemann_bowern/selected';ext=R/'data/raw/comparisons/lindemann_bowern/extension';table=list(csv.DictReader((selected/'Corpora/Historical_texts_statistics.csv').open(encoding='utf-8-sig')));nec={}
 for lev in ['fac','dip']:
  op=ext/f'R code/Historical_texts/original/Necrologium_{lev}.txt';cp=ext/f'Corpora/Historical_texts/Necrologium_{lev}';original=op.read_bytes().decode('utf-8');target=cp.read_bytes().decode('utf-8');ss=cleaning_stages(original);assert ss[-1][1]==target,'Preserve mismatch, do not infer transformation';audit=[]
  for i,(name,s) in enumerate(ss):audit.append({'stage':name,'sha256_utf8':sha_text(s),'inventory':text_inventory(s),'changes':edits(ss[i-1][1],s) if i else []})
  dump(b/f'necrologium_{lev}_transformations.json',audit);rows=[x for x in table if f'Necrologium_{lev}' in x.values()];assert len(rows)==1
  numbered=[int(x.group(1)) for line in original.splitlines() if (x:=re.match(r'^([0-9]+)\s+',line))]
  nec[lev]={'original_path':op.relative_to(R).as_posix(),'cleaned_path':cp.relative_to(R).as_posix(),'original_sha256':sha(op),'cleaned_sha256':sha(cp),'original_inventory':text_inventory(original),'cleaned_inventory_including_terminal_linefeed':text_inventory(target),'analysis_inventory_without_terminal_linefeed':text_inventory(target[:-1]),'cleaning_replay_exact':True,'original_numbered_lines':len(numbered),'number_sequence':numbered,'number_resets':sum(b<=a for a,b in zip(numbered,numbered[1:])),'upstream_statistics_row':rows[0]}
 html=Rows();html.feed((raw/'study_v2.html').read_text(encoding='utf-8'));indices=[i for i,row in enumerate(html.rows) if row and row[0]=='Necrologium Lundense'];assert len(indices)==2,indices
 # Descriptive corpus table and Appendix C have the same work label; use the one followed by Normalized.
 candidates=[html.rows[i:i+3] for i in indices if html.rows[i+1][0]=='Normalized'];assert len(candidates)==1;paper=candidates[0];dump(b/'paper_table_rows.json',paper)
 root=load(raw/'casebooks_root_tree.json');cases=load(raw/'casebooks_cases_tree.json');schema=load(raw/'casebooks_schema_tree.json');commit=load(raw/'casebooks_commit.json');assert not any(x['truncated'] for x in [root,cases,schema]);assert commit['commit']['tree']['sha']==root['sha']
 rt={x['path']:x for x in root['tree']};assert rt['cases']['sha']==cases['sha'] and rt['schema']['sha']==schema['sha'];cs={x['path']:x for x in cases['tree']};st={x['path']:x for x in schema['tree']}
 ids=sorted(int(re.fullmatch(r'CASE([0-9]+)\.xml',x).group(1)) for x in cs);assert ids[:2]==[1,2] and len(ids)==len(cases['tree'])
 blob_checks=[]
 for name,entry in [('casebooks_README.md',rt['README.md']),('casebooks_license.txt',rt['license.txt']),('casebooks_entities.dtd',st['entities.dtd']),('casebooks_schema.rng',st['casebooks.rng']),('CASE1.xml',cs['CASE1.xml']),('CASE2.xml',cs['CASE2.xml'])]:
  data=(raw/name).read_bytes();h=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();assert h==entry['sha'] and len(data)==entry['size'];blob_checks.append({'file':name,'git_blob_sha1':h,'bytes':len(data)})
 inventories={name:case_inventory((raw/name).read_bytes(),(raw/'casebooks_entities.dtd').read_bytes()) for name in ['CASE1.xml','CASE2.xml']};dump(b/'casebooks_exemplar_inventory.json',inventories)
 paths=['experiments/E018_provenance_protocol_v1.md','experiments/E018_exemplar_selection_v1.md','src/corpus/provenance_audit.py','tests/test_provenance_audit.py','tools/run_provenance_audit.py','tools/fetch_provenance_sources.py','src/corpus/structured_tei.py','data/metadata/E018_source_manifest.json','logs/E018_acquisition.jsonl','results/E017/report_artifact_manifest.json','data/metadata/historical_extension_manifest.json','data/raw/comparisons/lindemann_bowern/selected/R code/3_Create_Historical_Corpus.Rmd','data/raw/comparisons/lindemann_bowern/selected/R code/4_Create_Historical_Stat_File.Rmd','data/raw/comparisons/lindemann_bowern/selected/Corpora/Historical_texts_statistics.csv']
 r={'status':'complete','created_at':datetime.now(timezone.utc).isoformat(),'provenance':{'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'new_predictive_or_entropy_outcomes':False},'acquisition':acquisition,'necrologium':nec,'paper_table_rows':paper,'casebooks':{'commit':commit['sha'],'case_files_in_exact_tree':len(ids),'file_id_min':min(ids),'file_id_max':max(ids),'selection':[1,2],'blob_checks':blob_checks,'exemplar_summary':{n:{'choices':len(x['choices']),'glyphs':len(x['glyphs']),'divisions':len(x['body_divisions']),'translation_links':len(x['translation_links']),'interventions':x['body_interventions']} for n,x in inventories.items()}},'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.name:sha(p) for p in b.iterdir() if p.is_file()}}
 dump(b/'results.json',r);print(json.dumps({'status':'complete','acquisition':acquisition,'casebooks':r['casebooks']['exemplar_summary'],'cleaning_replay':'both exact','seconds':r['elapsed_seconds']}))
if __name__=='__main__':main()
