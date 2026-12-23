"""Strict JSON/regex Git-tree metadata interpretation; no reference imports."""
import json,re,hashlib
PREFIX='https://api.github.com/repos/danielgaskell/voynich/git/'

def normalize(raw):
 if type(raw)is not bytes or len(raw)>2**20:raise ValueError('entity cap')
 def pairs(rows):
  d={}
  for k,v in rows:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 def bad(x):raise ValueError('nonfinite')
 x=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=bad)
 def unicode_ok(v):
  if type(v)is str:
   if any(0xd800<=ord(c)<=0xdfff for c in v):raise ValueError('surrogate')
  elif type(v)is list:
   for a in v:unicode_ok(a)
  elif type(v)is dict:
   for k,a in v.items():unicode_ok(k);unicode_ok(a)
 unicode_ok(x)
 def sha(v):return type(v)is str and re.fullmatch('[0-9a-f]{40}',v)is not None
 if type(x)is not dict or set(x)!={'sha','url','tree','truncated'} or not sha(x['sha'])or x['url']!=PREFIX+'trees/'+x['sha']or type(x['truncated'])is not bool or type(x['tree'])is not list or len(x['tree'])>4096:raise ValueError('tree root')
 rows=[];seen={};hashes={};counts={k:0 for k in ['blob','commit','tree']};ordinary=0
 for i,v in enumerate(x['tree']):
  if type(v)is not dict or not {'path','mode','type','sha','url'}<=set(v)<= {'path','mode','type','sha','url','size'}:raise ValueError('node fields')
  path,mode,kind,h,url=(v[k]for k in ['path','mode','type','sha','url'])
  if type(path)is not str or not 1<=len(path)<=1024 or any(ord(c)<32 or ord(c)==127 for c in path)or '\\'in path or any(p in ['','.','..']for p in path.split('/'))or path in seen:raise ValueError('path')
  if type(kind)is not str or type(mode)is not str or(kind,mode)not in [('tree','040000'),('blob','100644'),('blob','100755'),('blob','120000'),('commit','160000')]:raise ValueError('mode/type')
  if not sha(h)or url!=PREFIX+{'tree':'trees','blob':'blobs','commit':'commits'}[kind]+'/'+h:raise ValueError('reported identity/URL')
  if kind=='blob'and 'size'not in v or 'size'in v and(type(v['size'])is not int or v['size']<0):raise ValueError('size')
  seen[path]=kind;hashes[h]=hashes.get(h,0)+1;counts[kind]+=1;ordinary+=int(kind=='blob'and mode in ['100644','100755'])
  rows.append(dict(index=i,field_presence=sorted(v),path=path,mode=mode,type=kind,reported_SHA1=h,size_present='size'in v,reported_size=v.get('size'),reported_URL=url))
 if not x['truncated']:
  for path in seen:
   if '/'in path and seen.get(path.rsplit('/',1)[0])!='tree':raise ValueError('parent tree missing')
 canon=json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
 return dict(root_tree_reported_SHA1=x['sha'],root_reported_URL=x['url'],provider_truncated=x['truncated'],returned_nodes=len(rows),type_counts=counts,ordinary_blob_nodes=ordinary,duplicate_SHA1_references=sum(n-1 for n in hashes.values()),human_nodes=rows[:80],human_omitted_nodes=max(0,len(rows)-80),all_derived_nodes_UTF8_SHA256=hashlib.sha256(canon).hexdigest(),reported_git_ids_not_payload_verified=True,no_file_contents_or_roles_authenticated=True,prediction_pass=not x['truncated'],P1='COMPLETE_VERSIONED_TREE_METADATA_ONLY'if not x['truncated']else'PROVIDER_TRUNCATED_TREE_METADATA_ONLY')

def inspect_packet(path):
 from tools import E977_io as io
 from tools.E977_packet import load
 from tools.E977_headers_A import decide
 p,root=load(path);d=decide(p['response_status'],p['header_pairs'])
 if d!=p['header_decision']:raise ValueError('header decision')
 base={k:p[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type']};base['header_decision']=d
 if p['source_status']!='COMPLETE_ENTITY'or p['response_url']!=p['url']or d['status']!='HEADER_READY':return dict(**base,inventory=None,prediction_pass=None,P1='UNASSESSED_TREE_METADATA_SOURCE')
 n=normalize((root/'entity.bin').read_bytes());return dict(**base,inventory=n,prediction_pass=n['prediction_pass'],P1=n['P1'])
