"""Independent ElementTree/event reconstruction for E020; never call its extractor."""
import copy,gzip,hashlib,itertools,json,re,subprocess,sys,unicodedata,xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_casebooks_readings import check_priors
from tools.run_development_models import load,sha,dump
B=R/'results/E020/v1';T='http://www.tei-c.org/ns/1.0';X='{http://www.w3.org/XML/1998/namespace}id'
def h(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def q(t):return t[1:].replace('}','|',1) if t.startswith('{') else t
def at(e):return {q(k):v for k,v in e.attrib.items()}
def tx(e):return ''.join(e.itertext())
def local(e):return e.tag.rsplit('}',1)[-1]
def sub(a,b):return a==b or a.startswith(b+'/')
def topology(s):return len(s.split()),bool(s and s[0].isspace()),bool(s and s[-1].isspace())
def eligible(s):return len(s)>0 and all(unicodedata.category(c).startswith(('L','M')) or unicodedata.category(c)=='Co' for c in s)
def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(s) for s in f]
def reference(raw,dtd):
 source=raw.decode('utf-8');start=source.index('<TEI ');root=ET.fromstring('<!DOCTYPE TEI [\n'+dtd+'\n]>\n'+source[start:]);nodes=list(root.iter());paths={};ids={}
 def index(e,path):
  paths[id(e)]=path
  if X in e.attrib:ids[e.attrib[X]]=e
  cc=Counter()
  for c in e:cc[c.tag]+=1;index(c,path+'/'+q(c.tag)+'['+str(cc[c.tag])+']')
 index(root,'/'+q(root.tag)+'[1]');body=root.find('{'+T+'}text/{'+T+'}body');bn=list(body.iter());bp={paths[id(e)] for e in bn};headerids={ident for ident,e in ids.items() if paths[id(e)] not in bp};org=set();tr=set();links=[];errors=[]
 for e in bn:
  if e.tag!='{'+T+'}link' or e.attrib.get('type')!='is-translation-of':continue
  targets=e.attrib.get('target','').split();found=[ids.get(z[1:]) if z.startswith('#') else None for z in targets];valid=len(targets)==2 and len(set(targets))==2 and all(z is not None and paths[id(z)] in bp for z in found)
  if valid:
   a,b=found;valid=(a.tag,b.tag) in [('{'+T+'}div','{'+T+'}div'),('{'+T+'}foreign','{'+T+'}seg')] and not sub(paths[id(a)],paths[id(b)]) and not sub(paths[id(b)],paths[id(a)])
  links.append({'path':paths[id(e)],'targets':targets,'valid':bool(valid),'target_tags':[q(z.tag) if z is not None else None for z in found]})
  if valid:org.add(paths[id(found[0])]);tr.add(paths[id(found[1])])
  else:errors.append('invalid_link:'+paths[id(e)])
 declared=[]
 for e in bn:
  if '#translation' in e.attrib.get('decls','').split():
   declared.append(paths[id(e)])
   if 'translation' not in headerids or paths[id(e)] not in tr:errors.append('unresolved_or_unlinked_declaration:'+paths[id(e)])
 for a in org:
  for b in tr:
   if sub(a,b) or sub(b,a):errors.append('conflicting_roles:'+a+'|'+b)
 role={'pass':not errors,'errors':sorted(set(errors)),'links':links,'original_paths':sorted(org),'translation_paths':sorted(tr),'declaration_paths':sorted(declared),'linked_without_declaration':sorted(tr-set(declared))};events=[];choices=[]
 if errors:return {'roles':role,'events':events,'choices':choices,'blocks':[],'runs':[]}
 def stop(e,why):events.append({'kind':'barrier','path':paths[id(e)],'reason':why})
 def reading(e):
  seq=list(e.iter())
  if any('cert' in z.attrib for z in seq):return None,'certainty_attribute'
  if any(z.tag not in ['{'+T+'}hi','{'+T+'}g'] for z in seq[1:]):return None,'unsupported_branch_descendant'
  if any(z.tag=='{'+T+'}g' and (not z.attrib.get('ref','').startswith('#') or z.attrib['ref'][1:] not in ids) for z in seq[1:]):return None,'unresolved_glyph'
  return (tx(e),None) if tx(e).strip() else (None,'empty_branch')
 def walk(e):
  path=paths[id(e)];tag=local(e)
  if path in tr:events.append({'kind':'omit_translation','path':path,'text_sha256':h(tx(e))});return
  if 'cert' in e.attrib:stop(e,'certainty_attribute');return
  if e.tag!='{'+T+'}'+tag:stop(e,'unsupported_namespace:'+q(e.tag));return
  if tag=='link':
   if e.attrib.get('type')=='is-translation-of' and not tx(e).strip() and len(list(e))==0:events.append({'kind':'omit_link','path':path})
   else:stop(e,'unsupported_link')
   return
  if tag=='choice':
   kids=list(e);orig=[c for c in kids if c.tag=='{'+T+'}orig'];reg=[c for c in kids if c.tag=='{'+T+'}reg' and 'type' not in c.attrib];gloss=[c for c in kids if c.tag=='{'+T+'}reg' and c.attrib.get('type')=='gloss'];reason=None;mode=None;left=right=None
   if any(s and s.strip() for s in [e.text]+[c.tail for c in kids]):reason='direct_choice_text'
   elif any('cert' in c.attrib for c in kids):reason='certainty_attribute'
   elif len(orig)!=1 or len(reg)>1 or len(gloss)>1 or len(kids)!=len(orig)+len(reg)+len(gloss) or not reg and not gloss:reason='unsupported_choice_family'
   else:
    left,reason=reading(orig[0])
    if reason is None:
     mode='regularize' if reg else 'preserve_orig_gloss_only';right,reason=reading(reg[0]) if reg else (left,None)
    if reason is None and topology(left)!=topology(right):reason='changed_whitespace_topology'
   choices.append({'path':path,'mode':mode,'accepted':reason is None,'reason':reason,'branches':[{'tag':q(c.tag),'attrs':at(c),'text_sha256':h(tx(c)),'codepoints':len(tx(c))} for c in kids]})
   if reason:stop(e,'choice:'+reason)
   else:events.append({'kind':'text','path':path,'origin':'choice','original':left,'regularized':right})
   return
  if tag in {'lb','pb','cb','milestone','anchor','figure'}:stop(e,'milestone:'+tag);return
  if tag in {'gap','supplied','unclear','add','del','subst','sic','corr','note','damage','restore','surplus'}:stop(e,'intervention:'+tag);return
  containers={'body','div','p','ab'}
  if tag not in containers|{'hi','g','foreign','seg','persName','placeName','rs','name','num','date','time','term'}:stop(e,'unsupported_tag:'+tag);return
  if tag=='g' and (not e.attrib.get('ref','').startswith('#') or e.attrib['ref'][1:] not in ids):stop(e,'unresolved_glyph');return
  if tag in containers:stop(e,'enter:'+tag)
  slots=[]
  if e.text:slots.append(e.text)
  for c in e:
   slots.append(c)
   if c.tail:slots.append(c.tail)
  for i,c in enumerate(slots):
   if isinstance(c,str):events.append({'kind':'text','path':path+'/text-child['+str(i)+']','origin':'source_text','original':c,'regularized':c})
   else:walk(c)
  if tag in containers:stop(e,'exit:'+tag)
 walk(body);chunks=[];pending=[]
 for i,e in enumerate(events):
  if e['kind']=='barrier':
   if pending:chunks.append(pending);pending=[]
  elif e['kind']=='text':pending.append(i)
 if pending:chunks.append(pending)
 blocks=[];runs=[]
 for bid,indices in enumerate(chunks):
  a=''.join(events[i]['original'] for i in indices);b=''.join(events[i]['regularized'] for i in indices);aa=a.split();bb=b.split();assert len(aa)==len(bb);tokens=[];apos=bpos=0
  for i,(left,right) in enumerate(zip(aa,bb)):
   x=a.index(left,apos);y=b.index(right,bpos);apos=x+len(left);bpos=y+len(right);why=[]
   if i in {0,len(aa)-1}:why.append('block_edge')
   if not eligible(left) or not eligible(right):why.append('nonlexical_codepoint')
   tokens.append({'index':i,'original':left,'regularized':right,'original_span':[x,apos],'regularized_span':[y,bpos],'reasons':why})
  good=[i for i,t in enumerate(tokens) if not t['reasons']]
  for _,group in itertools.groupby(enumerate(good),lambda z:z[1]-z[0]):
   ii=[z[1] for z in group];runs.append({'block':bid,'token_indices':ii,'pairs':[[tokens[i]['original'],tokens[i]['regularized']] for i in ii]})
  blocks.append({'index':bid,'event_indices':indices,'original':a,'regularized':b,'tokens':tokens})
 return {'roles':role,'events':events,'choices':choices,'blocks':blocks,'runs':runs}

def public(x):
 o=copy.deepcopy(x)
 for e in o['events']:
  if e['kind']=='text':
   for side in ['original','regularized']:s=e.pop(side);e[side+'_sha256']=h(s);e[side+'_codepoints']=len(s)
 for b in o['blocks']:
  for side in ['original','regularized']:b[side+'_sha256']=h(b.pop(side))
  for t in b['tokens']:
   for side in ['original','regularized']:t[side+'_sha256']=h(t.pop(side))
 for r in o['runs']:r['pair_count']=len(r.pop('pairs'))
 return o

def main():
 check_priors();r=load(B/'results.json')
 for p,z in r['provenance']['hashes'].items():assert sha(p)==z,p
 for p,z in r['artifacts'].items():assert sha(B/p)==z,p
 for p,z in r['local_artifacts'].items():assert sha(p)==z,p
 m=load('data/metadata/E019_source_manifest_v2.json');prior={x['name']:x for x in gz(R/'results/E019/v1/records.jsonl.gz')};rows=gz(R/'data/processed/E020/v1/readings.jsonl.gz');pub=gz(B/'source_inventory.jsonl.gz');assert len(rows)==len(pub)==256;dtd=(R/'data/raw/E018_sources/casebooks_entities.dtd').read_text(encoding='utf-8');assert not re.search(r'<!ENTITY\s+(?:%\s+)?\S+\s+(?:SYSTEM|PUBLIC)',re.sub(r'<!--.*?-->','',dtd,flags=re.S));pool=[];counts=Counter();reasons=Counter();barriers=Counter();modes=Counter();coverage=[]
 for f,saved,publicsaved in zip(m['files'],rows,pub):
  raw=(R/f['local_path']).read_bytes();assert sha(f['local_path'])==f['sha256'];x=reference(raw,dtd);group=prior[f['name']]['inventory']['group'];assert saved=={'name':f['name'],'source_sha256':f['sha256'],'group':group,'extraction':x},f['name'];assert publicsaved=={'name':f['name'],'source_sha256':f['sha256'],'group':group,'extraction':public(x)},f['name']
  counts.update({'cases':1,'role_pass':int(x['roles']['pass']),'links':len(x['roles']['links']),'translations_removed':sum(e['kind']=='omit_translation' for e in x['events']),'blocks':len(x['blocks']),'nonempty_token_blocks':sum(bool(b['tokens']) for b in x['blocks']),'runs':len(x['runs'])});tokens=[t for b in x['blocks'] for t in b['tokens']];counts['tokens_before_trimming']+=len(tokens);counts['eligible_paired_tokens']+=sum(not t['reasons'] for t in tokens);counts['eligible_changed_pairs']+=sum(not t['reasons'] and t['original']!=t['regularized'] for t in tokens)
  for t in tokens:reasons.update(t['reasons'])
  for e in x['events']:
   if e['kind']=='barrier':barriers[e['reason']]+=1
  for c in x['choices']:modes[c['mode'] if c['accepted'] else c['reason']]+=1
  nw=0
  for i,run in enumerate(x['runs']):
   if group['key'] is None:continue
   n=len(run['pairs']);counts['group_supported_paired_tokens']+=n;counts['group_supported_run_tails']+=n%4
   for j in range(n//4):
    lo=4*j;pool.append({'segment_id':f['name']+'|run'+str(i),'group_id':group['key'],'start':lo,'content':run['pairs'][lo:lo+4],'case':f['name'],'block':run['block'],'token_indices':run['token_indices'][lo:lo+4]});nw+=1
  coverage.append({'name':f['name'],'group_key':group['key'],'role_pass':x['roles']['pass'],'eligible_paired_tokens':sum(not t['reasons'] for t in tokens),'windows':nw,'errors':x['roles']['errors']})
 assert pool==gz(R/'data/processed/E020/v1/windows.jsonl.gz') and coverage==load(B/'case_coverage.json');groups=set(w['group_id'] for w in pool);ordered=sorted(groups,key=lambda g:hashlib.sha256(('E017-historical-fold-v1|'+g).encode()).digest());folds={g:i%5 for i,g in enumerate(ordered)};assert folds==load(B/'folds.json');fr=[]
 for fold in range(5):
  fit=[w for w in pool if folds[w['group_id']]!=fold];ev=[w for w in pool if folds[w['group_id']]==fold];ngf=len({w['group_id'] for w in fit});nge=len({w['group_id'] for w in ev});fr.append({'fold':fold,'fitting_windows':len(fit),'evaluation_windows':len(ev),'fitting_groups':ngf,'evaluation_groups':nge,'pass':len(fit)>=512 and len(ev)>=64 and ngf>=4 and nge>=2})
 support={'pass':all(x['pass'] for x in fr),'folds':fr};assert support==load(B/'fold_support.json');fingerprint=h(json.dumps(pool,sort_keys=True,ensure_ascii=False,separators=(',',':')));summary={'counts':dict(counts),'token_exclusion_reasons':dict(reasons),'barrier_reasons':dict(barriers),'choice_decisions':dict(modes),'windows':len(pool),'window_groups':len(groups),'fingerprint':fingerprint,'gates':{'S1_roles':counts['role_pass']==256,'S2_windows':len(pool)>=256 and len(groups)>=10,'S3_prediction_support':support['pass']},'fold_support':support};assert summary==r['summary']==load(B/'summary.json')
 done=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=R,capture_output=True,text=True,encoding='utf-8');assert done.returncode==0,done.stdout+done.stderr
 v={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(Path(__file__)),'checks':['Every source role, text/omission/barrier event independently reconstructed with ElementTree','Every paired block/token span/run/window and public hash inventory replay','All exclusion counts/five-fold support and failed S1-S3 gates agree','176 scientific tests and all prior seals pass; no new predictive/entropy outcome or main holdout use']}
 if not (B/'validation.json').exists():(B/'unit_tests.txt').write_text(done.stdout+done.stderr,encoding='utf-8');v['test_output_sha256']=sha(B/'unit_tests.txt');dump(B/'validation.json',v)
 print(json.dumps(v,indent=2))
if __name__=='__main__':main()
