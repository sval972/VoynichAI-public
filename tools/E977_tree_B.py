"""Independent manual tree/path/type validation; no producer imports."""
import json,hashlib
API='https://api.github.com/repos/danielgaskell/voynich/git/'

def normalize(raw):
 if type(raw)!=bytes or len(raw)>1048576:raise ValueError('cap')
 def object_pairs(items):
  result={}
  for key,value in items:
   if key in result:raise ValueError('duplicate')
   result[key]=value
  return result
 def nonfinite(value):raise ValueError('nonfinite')
 data=json.loads(raw.decode('utf8'),object_pairs_hook=object_pairs,parse_constant=nonfinite)
 stack=[data]
 while stack:
  item=stack.pop()
  if type(item)==str:
   for char in item:
    if 55296<=ord(char)<=57343:raise ValueError('Unicode')
  elif type(item)==list:stack.extend(item)
  elif type(item)==dict:stack.extend(item.keys());stack.extend(item.values())
 def identifier(value):
  if type(value)!=str or len(value)!=40:return False
  for c in value:
   if c not in '0123456789abcdef':return False
  return True
 if type(data)!=dict or sorted(data)!=['sha','tree','truncated','url']or not identifier(data['sha'])or type(data['url'])!=str or data['url']!=API+'trees/'+data['sha']or type(data['tree'])!=list or len(data['tree'])>4096 or type(data['truncated'])!=bool:raise ValueError('root')
 nodes=[];paths=[];kinds=[];ids=[];counts={'blob':0,'commit':0,'tree':0};ordinary=0
 for pos,node in enumerate(data['tree']):
  if type(node)!=dict or sorted(node)not in [['mode','path','sha','type','url'],['mode','path','sha','size','type','url']]:raise ValueError('fields')
  path=node['path'];kind=node['type'];mode=node['mode'];ident=node['sha']
  if type(path)!=str or len(path)<1 or len(path)>1024 or path in paths:raise ValueError('path identity')
  component=''
  for c in path+'/':
   if ord(c)<32 or ord(c)==127 or c=='\\':raise ValueError('path character')
   if c=='/':
    if component in ('','.','..'):raise ValueError('path component')
    component=''
   else:component+=c
  if type(kind)!=str or type(mode)!=str:raise ValueError('type')
  allowed={'tree':['040000'],'blob':['100644','100755','120000'],'commit':['160000']}
  if kind not in allowed or mode not in allowed[kind]:raise ValueError('mode')
  plural='trees'if kind=='tree'else'blobs'if kind=='blob'else'commits'
  if not identifier(ident)or type(node['url'])!=str or node['url']!=API+plural+'/'+ident:raise ValueError('identity URL')
  present='size'in node
  if not present and kind=='blob':raise ValueError('blob size')
  if present and(type(node['size'])!=int or node['size']<0):raise ValueError('size')
  paths.append(path);kinds.append(kind);ids.append(ident);counts[kind]+=1
  if kind=='blob'and mode in ('100644','100755'):ordinary+=1
  nodes.append(dict(index=pos,field_presence=sorted(node),path=path,mode=mode,type=kind,reported_SHA1=ident,size_present=present,reported_size=node['size']if present else None,reported_URL=node['url']))
 if not data['truncated']:
  lookup=dict(zip(paths,kinds))
  for path in paths:
   slash=-1
   for i,c in enumerate(path):
    if c=='/':slash=i
   if slash>=0 and lookup.get(path[:slash])!='tree':raise ValueError('parent')
 duplicates=0;unique=set()
 for ident in ids:
  if ident in unique:duplicates+=1
  unique.add(ident)
 serialized=json.dumps(nodes,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8');ready=data['truncated']is False
 return dict(root_tree_reported_SHA1=data['sha'],root_reported_URL=data['url'],provider_truncated=data['truncated'],returned_nodes=len(nodes),type_counts=counts,ordinary_blob_nodes=ordinary,duplicate_SHA1_references=duplicates,human_nodes=nodes[0:80],human_omitted_nodes=len(nodes)-80 if len(nodes)>80 else 0,all_derived_nodes_UTF8_SHA256=hashlib.sha256(serialized).hexdigest(),reported_git_ids_not_payload_verified=True,no_file_contents_or_roles_authenticated=True,prediction_pass=ready,P1='COMPLETE_VERSIONED_TREE_METADATA_ONLY'if ready else'PROVIDER_TRUNCATED_TREE_METADATA_ONLY')

def inspect_packet(path):
 from tools import E977_io as io
 from tools.E977_packet import load
 from tools.E977_headers_B import decide
 packet,folder=load(path);header=decide(packet['response_status'],packet['header_pairs'])
 if header!=packet['header_decision']:raise ValueError('header disagreement')
 details={name:packet[name]for name in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type']};details['header_decision']=header
 if packet['source_status']!='COMPLETE_ENTITY'or header['status']!='HEADER_READY'or packet['response_url']!=packet['url']:return dict(**details,inventory=None,prediction_pass=None,P1='UNASSESSED_TREE_METADATA_SOURCE')
 tree=normalize((folder/'entity.bin').read_bytes());return dict(**details,inventory=tree,prediction_pass=tree['prediction_pass'],P1=tree['P1'])
