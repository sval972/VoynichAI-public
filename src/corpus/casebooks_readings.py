"""E020 conservative paired readings with explicit translation and exclusion events."""
import hashlib,re,unicodedata
from collections import Counter
from src.corpus.structured_tei import Node,TEI
X='http://www.w3.org/XML/1998/namespace|id'
CONTAINERS={'body','div','p','ab'}
MILESTONES={'lb','pb','cb','milestone','anchor','figure'}
INTERVENTIONS={'gap','supplied','unclear','add','del','subst','sic','corr','note','damage','restore','surplus'}
TRANSPARENT={'hi','g','foreign','seg','persName','placeName','rs','name','num','date','time','term'}
def sh(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def loc(n):return n.tag.rsplit('|',1)[-1]
def topology(s):return (len(re.findall(r'\S+',s)),bool(s and s[0].isspace()),bool(s and s[-1].isspace()))
def lexical(s):return bool(s) and all(unicodedata.category(c)[0] in 'LM' or unicodedata.category(c)=='Co' for c in s)
def below(path,parent):return path==parent or path.startswith(parent+'/')
def roles(root):
 nodes=[root,*root.elements()];ids={n.attrs[X]:n for n in nodes if X in n.attrs};bodies=[n for n in nodes if n.tag==TEI+'|body'];assert len(bodies)==1;body=bodies[0];bn=[body,*body.elements()];bps={n.path for n in bn};headerids={n.attrs[X] for n in nodes if X in n.attrs and n.path not in bps};originals=set();translations=set();links=[];errors=[]
 for n in bn:
  if n.tag!=TEI+'|link' or n.attrs.get('type')!='is-translation-of':continue
  targets=n.attrs.get('target','').split();found=[ids.get(t[1:]) if t.startswith('#') else None for t in targets];valid=len(targets)==2 and len(set(targets))==2 and all(x is not None and x.path in bps for x in found)
  if valid:
   a,b=found;valid=(loc(a),loc(b)) in [('div','div'),('foreign','seg')] and a.tag==TEI+'|'+loc(a) and b.tag==TEI+'|'+loc(b) and not below(a.path,b.path) and not below(b.path,a.path)
  links.append({'path':n.path,'targets':targets,'valid':bool(valid),'target_tags':[x.tag if x else None for x in found]})
  if valid:originals.add(found[0].path);translations.add(found[1].path)
  else:errors.append('invalid_link:'+n.path)
 declarations=[]
 for n in bn:
  if '#translation' in n.attrs.get('decls','').split():
   declarations.append(n.path)
   if 'translation' not in headerids or n.path not in translations:errors.append('unresolved_or_unlinked_declaration:'+n.path)
 for o in originals:
  for t in translations:
   if below(o,t) or below(t,o):errors.append('conflicting_roles:'+o+'|'+t)
 return body,ids,{'pass':not errors,'errors':sorted(set(errors)),'links':links,'original_paths':sorted(originals),'translation_paths':sorted(translations),'declaration_paths':sorted(declarations),'linked_without_declaration':sorted(translations-set(declarations))}
def extract(root):
 body,ids,role=roles(root);events=[];choices=[]
 if not role['pass']:return {'roles':role,'events':[],'choices':[],'blocks':[],'runs':[]}
 def barrier(n,reason):events.append({'kind':'barrier','path':n.path,'reason':reason})
 def branch(n):
  if any('cert' in c.attrs for c in [n,*n.elements()]):return None,'certainty_attribute'
  if any(c.tag not in [TEI+'|hi',TEI+'|g'] for c in n.elements()):return None,'unsupported_branch_descendant'
  for c in n.elements():
   if c.tag==TEI+'|g' and (not c.attrs.get('ref','').startswith('#') or c.attrs['ref'][1:] not in ids):return None,'unresolved_glyph'
  text=n.text()
  if not text.strip():return None,'empty_branch'
  return text,None
 def walk(n):
  tag=loc(n)
  if n.path in role['translation_paths']:events.append({'kind':'omit_translation','path':n.path,'text_sha256':sh(n.text())});return
  if 'cert' in n.attrs:barrier(n,'certainty_attribute');return
  if n.tag!=TEI+'|'+tag:barrier(n,'unsupported_namespace:'+n.tag);return
  if tag=='link':
   if n.attrs.get('type')=='is-translation-of' and not n.text().strip() and not list(n.elements()):events.append({'kind':'omit_link','path':n.path});return
   barrier(n,'unsupported_link');return
  if tag=='choice':
   children=[c for c in n.children if isinstance(c,Node)];orig=[c for c in children if c.tag==TEI+'|orig'];reg=[c for c in children if c.tag==TEI+'|reg' and 'type' not in c.attrs];gloss=[c for c in children if c.tag==TEI+'|reg' and c.attrs.get('type')=='gloss'];reason=None;mode=None;left=right=None
   if any(isinstance(c,str) and c.strip() for c in n.children):reason='direct_choice_text'
   elif any('cert' in c.attrs for c in children):reason='certainty_attribute'
   elif len(orig)!=1 or len(reg)>1 or len(gloss)>1 or len(children)!=len(orig)+len(reg)+len(gloss) or not reg and not gloss:reason='unsupported_choice_family'
   else:
    left,reason=branch(orig[0])
    if reason is None:
     mode='regularize' if reg else 'preserve_orig_gloss_only';right,reason=branch(reg[0]) if reg else (left,None)
    if reason is None and topology(left)!=topology(right):reason='changed_whitespace_topology'
   choices.append({'path':n.path,'mode':mode,'accepted':reason is None,'reason':reason,'branches':[{'tag':c.tag,'attrs':c.attrs,'text_sha256':sh(c.text()),'codepoints':len(c.text())} for c in children]})
   if reason:barrier(n,'choice:'+reason)
   else:events.append({'kind':'text','path':n.path,'origin':'choice','original':left,'regularized':right})
   return
  if tag in MILESTONES:barrier(n,'milestone:'+tag);return
  if tag in INTERVENTIONS:barrier(n,'intervention:'+tag);return
  if tag not in CONTAINERS|TRANSPARENT:barrier(n,'unsupported_tag:'+tag);return
  if tag=='g' and (not n.attrs.get('ref','').startswith('#') or n.attrs['ref'][1:] not in ids):barrier(n,'unresolved_glyph');return
  if tag in CONTAINERS:barrier(n,'enter:'+tag)
  for index,c in enumerate(n.children):
   if isinstance(c,Node):walk(c)
   elif c:events.append({'kind':'text','path':n.path+'/text-child['+str(index)+']','origin':'source_text','original':c,'regularized':c})
  if tag in CONTAINERS:barrier(n,'exit:'+tag)
 walk(body);blocks=[];runs=[];pending=[]
 def flush():
  if not pending:return
  l=''.join(events[i]['original'] for i in pending);r=''.join(events[i]['regularized'] for i in pending);lm=list(re.finditer(r'\S+',l));rm=list(re.finditer(r'\S+',r));assert len(lm)==len(rm),'Token alignment invariant failed';bid=len(blocks);tokens=[];current=[]
  def endrun():
   if current:runs.append({'block':bid,'token_indices':current.copy(),'pairs':[[tokens[i]['original'],tokens[i]['regularized']] for i in current]});current.clear()
  for i,(a,b) in enumerate(zip(lm,rm)):
   reasons=[]
   if i==0 or i==len(lm)-1:reasons.append('block_edge')
   if not lexical(a[0]) or not lexical(b[0]):reasons.append('nonlexical_codepoint')
   tokens.append({'index':i,'original':a[0],'regularized':b[0],'original_span':[a.start(),a.end()],'regularized_span':[b.start(),b.end()],'reasons':reasons})
   if reasons:endrun()
   else:current.append(i)
  endrun();blocks.append({'index':bid,'event_indices':pending.copy(),'original':l,'regularized':r,'tokens':tokens});pending.clear()
 for i,e in enumerate(events):
  if e['kind']=='barrier':flush()
  elif e['kind']=='text':pending.append(i)
 flush();return {'roles':role,'events':events,'choices':choices,'blocks':blocks,'runs':runs}

def public_record(x):
 # Keep exact source text in ignored local records, hashes/counts in the public inventory.
 out={'roles':x['roles'],'choices':x['choices'],'events':[],'blocks':[],'runs':[]}
 for e in x['events']:
  row={k:v for k,v in e.items() if k not in ['original','regularized']}
  if e['kind']=='text':row.update({side+'_sha256':sh(e[side]) for side in ['original','regularized']});row.update({side+'_codepoints':len(e[side]) for side in ['original','regularized']})
  out['events'].append(row)
 for b in x['blocks']:
  out['blocks'].append({'index':b['index'],'event_indices':b['event_indices'],'original_sha256':sh(b['original']),'regularized_sha256':sh(b['regularized']),'tokens':[{'index':t['index'],'original_sha256':sh(t['original']),'regularized_sha256':sh(t['regularized']),'original_span':t['original_span'],'regularized_span':t['regularized_span'],'reasons':t['reasons']} for t in b['tokens']]})
 for run in x['runs']:out['runs'].append({'block':run['block'],'token_indices':run['token_indices'],'pair_count':len(run['pairs'])})
 return out
