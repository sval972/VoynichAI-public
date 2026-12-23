"""Source-preserving TEI tree with byte anchors and offline-only external entities."""
from dataclasses import dataclass,field
from collections import Counter
from xml.parsers import expat
import hashlib,re
TEI='http://www.tei-c.org/ns/1.0';MENOTA='http://www.menota.org/ns/1.0'
def local(tag):return tag.rsplit('|',1)[-1]
@dataclass
class Node:
 tag:str
 attrs:dict
 start:int
 start_end:int
 path:str
 end:int=0
 children:list=field(default_factory=list)
 def elements(self):
  for child in self.children:
   if isinstance(child,Node):yield child;yield from child.elements()
 def text(self):return ''.join(c.text() if isinstance(c,Node) else c for c in self.children)

def tag_end(raw,start):
 quote=None
 for i in range(start,len(raw)):
  c=raw[i]
  if quote:
   if c==quote:quote=None
  elif c in [34,39]:quote=c
  elif c==62:return i+1
 raise ValueError('Unclosed XML tag')

def parse(raw,external_entities=None):
 allowed=external_entities or {};stack=[];root=None;counts=Counter();attrs=Counter();namespaces=[];comments=[];declarations=[];external_reads=[];ids={}
 parser=expat.ParserCreate(namespace_separator='|');parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_ALWAYS)
 def entity_handler(name,is_parameter,value,base,system_id,public_id,notation):
  declarations.append({'name':name,'parameter':bool(is_parameter),'value':value,'system_id':system_id,'public_id':public_id,'notation':notation})
 def external(context,base,system_id,public_id):
  if system_id not in allowed or public_id is not None:raise ValueError('Unapproved external entity: '+str(system_id))
  data=allowed[system_id];external_reads.append({'system_id':system_id,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
  sub=parser.ExternalEntityParserCreate(context);sub.ExternalEntityRefHandler=lambda *a:(_ for _ in ()).throw(ValueError('Nested external entity refused'))
  sub.EntityDeclHandler=entity_handler;sub.CommentHandler=lambda value:None
  sub.Parse(data,True);return 1
 def start(name,at):
  nonlocal root
  pos=parser.CurrentByteIndex;end=tag_end(raw,pos);counts[name]+=1
  for a in at:attrs[name+' @'+a]+=1
  if stack:
   parent,seq=stack[-1];seq[name]+=1;path=parent.path+'/'+name+'['+str(seq[name])+']'
  else:path='/'+name+'[1]'
  node=Node(name,dict(at),pos,end,path)
  ident=at.get('http://www.w3.org/XML/1998/namespace|id')
  if ident:
   if ident in ids:raise ValueError('Duplicate source xml:id: '+ident)
   ids[ident]=path
  if stack:stack[-1][0].children.append(node)
  else:
   if root is not None:raise ValueError('Multiple roots')
   root=node
  stack.append((node,Counter()))
 def end(name):
  node,_=stack.pop();assert node.tag==name;pos=parser.CurrentByteIndex
  node.end=node.start_end if raw[node.start:node.start_end].rstrip().endswith(b'/>' ) else tag_end(raw,pos)
 def text(value):
  if stack:
   children=stack[-1][0].children
   if children and isinstance(children[-1],str):children[-1]+=value
   else:children.append(value)
 def comment(value):comments.append({'byte_start':parser.CurrentByteIndex,'text':value})
 parser.StartElementHandler=start;parser.EndElementHandler=end;parser.CharacterDataHandler=text;parser.CommentHandler=comment
 parser.EntityDeclHandler=entity_handler;parser.ExternalEntityRefHandler=external
 parser.StartNamespaceDeclHandler=lambda prefix,uri:namespaces.append({'prefix':prefix,'uri':uri})
 parser.SkippedEntityHandler=lambda name,is_parameter:(_ for _ in ()).throw(ValueError('Unresolved entity: '+name))
 parser.Parse(raw,True)
 return root,{'element_counts':dict(sorted(counts.items())),'attribute_counts':dict(sorted(attrs.items())),'namespaces':namespaces,
  'entity_declarations':declarations,'external_reads':external_reads,'comments':comments,'xml_ids':ids}

SAFE_WORD_TAGS={TEI+'|w',MENOTA+'|facs',MENOTA+'|dipl',TEI+'|choice',TEI+'|am',TEI+'|ex',TEI+'|hi',TEI+'|seg'}
INTERVENTIONS={'add','del','supplied','unclear','gap','sic','corr','subst','damage','restore','surplus','note'}

def inventory(raw,external_entities=None):
 root,meta=parse(raw,external_entities);words=[];milestones=[];state={'page':None,'column':None,'line':None};page_event=None;line_event=None
 def traverse(node,ancestors=(),active_level=None,in_word=False):
  nonlocal page_event,line_event
  name=local(node.tag);level=name if node.tag in [MENOTA+'|facs',MENOTA+'|dipl',MENOTA+'|norm'] else active_level
  in_body=any(a.tag==TEI+'|body' for a in ancestors) or node.tag==TEI+'|body'
  if in_body and node.tag in [TEI+'|pb',TEI+'|cb',TEI+'|lb']:
   applied=node.attrs.get('ed')=='ms' and level in [None,'facs']
   before=dict(state)
   if applied:
    if name=='pb':state.update(page=node.attrs.get('n'),column=None,line=None);page_event=node.path;line_event=None
    elif name=='cb':state.update(column=node.attrs.get('n'),line=None);line_event=None
    else:state['line']=node.attrs.get('n');line_event=node.path
   milestones.append({'kind':name,'attrs':node.attrs,'path':node.path,'byte_start':node.start,'byte_end':node.end,
     'inside_word':in_word,'level':level,'applied_to_physical_state':applied,'before':before,'after':dict(state)})
  isword=in_body and node.tag==TEI+'|w';before=dict(state);pe,le=page_event,line_event
  for child in node.children:
   if isinstance(child,Node):traverse(child,(*ancestors,node),level,in_word or isword)
  if not isword:return
  descendants=list(node.elements());fragment=raw[node.start:node.end];variants={};flags=[]
  for variant in ['facs','dipl']:
   found=[c for c in descendants if c.tag==MENOTA+'|'+variant]
   variants[variant]=[{'text':c.text(),'path':c.path,'byte_start':c.start,'byte_end':c.end,
      'fragment_sha256':hashlib.sha256(raw[c.start:c.end]).hexdigest(),'descendant_tags':dict(Counter(x.tag for x in c.elements()))} for c in found]
   if len(found)!=1:flags.append(variant+'_alternative_count_'+str(len(found)))
   for c in found:
    if not c.text():flags.append('empty_'+variant)
    if any(ch.isspace() for ch in c.text()):flags.append('whitespace_'+variant)
    if '\ufffd' in c.text():flags.append('replacement_character_'+variant)
  if in_word:flags.append('nested_word')
  if node.attrs.get('type'):flags.append('word_type_'+node.attrs['type'])
  if not before['page'] or not before['line']:flags.append('missing_physical_anchor')
  if before!=state or any(local(c.tag) in ['pb','cb','lb'] for c in descendants):flags.append('internal_milestone')
  intervening=sorted({local(a.tag) for a in [*ancestors,*descendants] if local(a.tag) in INTERVENTIONS})
  flags += ['intervention_'+x for x in intervening]
  unsupported=sorted({c.tag for c in descendants if c.tag not in SAFE_WORD_TAGS})
  if unsupported:flags.append('unsupported_word_markup')
  mixed=''.join(c for c in node.children if isinstance(c,str))
  if mixed.strip():flags.append('text_outside_alternatives')
  words.append({'record_id':'w@'+str(node.start),'source_xml_id':node.attrs.get('http://www.w3.org/XML/1998/namespace|id'),
   'source_path':node.path,'byte_start':node.start,'byte_end':node.end,'fragment_sha256':hashlib.sha256(fragment).hexdigest(),
   'attrs':node.attrs,'physical_start':before,'physical_end':dict(state),'page_event_path':pe,'line_event_path':le,
   'ancestor_elements':[{'tag':a.tag,'attrs':a.attrs} for a in ancestors if local(a.tag) not in ['TEI','text','body']],
   'variants':variants,'flags':sorted(set(flags)),'unsupported_descendant_tags':unsupported,
   'named_entity_references':dict(Counter(re.findall(rb'&([A-Za-z_][A-Za-z0-9_.:-]*);',fragment)))} )
 traverse(root)
 words.sort(key=lambda r:r['byte_start'])
 for r in words:r['named_entity_references']={k.decode('ascii'):v for k,v in r['named_entity_references'].items()}
 return root,meta,words,milestones
