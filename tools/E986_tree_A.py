"""Parent/child DFS Git-tree verification and exact basename inventory."""
from pathlib import Path
import hashlib,re,json
from tools.E844_io import decode
R=Path(__file__).resolve().parents[1]
MODES={'040000':'tree','100644':'blob','100755':'blob','120000':'blob','160000':'commit'}
def verify_tree(obj,expected,api):
 if type(obj)is not dict or set(obj)!={'sha','url','tree','truncated'}or obj['truncated']is not False or obj['sha']!=expected or obj['url']!=api+'/git/trees/'+expected or type(obj['tree'])is not list or len(obj['tree'])>4096:raise ValueError('tree root')
 rows=obj['tree'];by_path={};children={'':[]}
 for row in rows:
  if type(row)is not dict or not {'path','mode','type','sha','url'}<=set(row)or set(row)-{'path','mode','type','sha','url','size'}:raise ValueError('entry schema')
  path=row['path']
  if type(path)is not str or not 1<=len(path)<=2048 or '\0'in path or any(0xD800<=ord(c)<=0xDFFF for c in path)or any(c in ['','.','..']for c in path.split('/'))or path in by_path:raise ValueError('path')
  if row['mode']not in MODES or row['type']!=MODES[row['mode']]or type(row['sha'])is not str or re.fullmatch('[0-9a-f]{40}',row['sha'])is None:raise ValueError('mode/type/id')
  suffix={'blob':'blobs','tree':'trees','commit':'commits'}[row['type']]
  if row['url']!=api+'/git/'+suffix+'/'+row['sha']or 'size'in row and(type(row['size'])is not int or row['size']<0):raise ValueError('entry URL/size')
  by_path[path]=row;parent=path.rpartition('/')[0];children.setdefault(parent,[]).append(row)
  if row['type']=='tree':children.setdefault(path,[])
 for path,row in by_path.items():
  parent=path.rpartition('/')[0]
  if parent and(parent not in by_path or by_path[parent]['type']!='tree'):raise ValueError('parent')
 stack=[('',False)];checked=[]
 while stack:
  folder,ready=stack.pop()
  if not ready:
   stack.append((folder,True))
   for row in children[folder]:
    if row['type']=='tree':stack.append((row['path'],False))
  else:
   ordered=sorted(children[folder],key=lambda row:row['path'].rpartition('/')[2].encode('utf8')+(b'/'if row['type']=='tree'else b''));wire=b''
   for row in ordered:
    mode=format(int(row['mode'],8),'o').encode('ascii');name=row['path'].rpartition('/')[2].encode('utf8');wire+=mode+b' '+name+b'\0'+bytes.fromhex(row['sha'])
   actual=hashlib.sha1(b'tree '+str(len(wire)).encode()+b'\0'+wire).hexdigest();want=expected if not folder else by_path[folder]['sha']
   if actual!=want:raise ValueError('Git tree object mismatch')
   checked.append(folder)
 return rows,len(checked)
def inventory(rows,anchors,queries):
 if type(anchors)is not list or len(anchors)!=3 or len({a['path']for a in anchors})!=3:raise ValueError('anchors')
 verified=[]
 for anchor in anchors:
  if type(anchor)is not dict or set(anchor)!={'path','Git_blob_SHA1','bytes'}or type(anchor['bytes'])is not int or anchor['bytes']<0:raise ValueError('anchor schema')
  matches=[r for r in rows if r['path']==anchor['path']]
  if len(matches)!=1 or matches[0]['type']!='blob'or matches[0]['mode']not in ['100644','100755']or matches[0]['sha']!=anchor['Git_blob_SHA1']or matches[0].get('size')!=anchor['bytes']:raise ValueError('anchor relation')
  verified.append(dict(**anchor,same_reported_object_and_size=True))
 candidates=[];counts=[]
 for query in queries:
  matches=[]
  for index,row in enumerate(rows):
   if row['path'].split('/')[-1]==query:
    item=dict(query_literal=query,source_entry_index=index,path=row['path'],mode=row['mode'],type=row['type'],Git_SHA1=row['sha'],reported_size=row.get('size'),reported_URL=row['url'],ordinary_blob_eligible=row['type']=='blob'and row['mode']in ['100644','100755'],same_object_ID_as_prior_verified_export=[a['path']for a in anchors[:2]if row['type']=='blob'and row['sha']==a['Git_blob_SHA1']],candidate_payload_not_newly_verified=True);matches.append(item);candidates.append(item)
  counts.append(dict(query_literal=query,all_match_count=len(matches),ordinary_blob_count=sum(r['ordinary_blob_eligible']for r in matches)))
 groups=[]
 for sha in sorted({c['Git_SHA1']for c in candidates if c['type']=='blob'}):groups.append(dict(Git_blob_SHA1=sha,candidate_indices=[i for i,c in enumerate(candidates)if c['type']=='blob'and c['Git_SHA1']==sha],same_object_ID_not_independent_witnesses=True))
 digest=hashlib.sha256(json.dumps(candidates,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
 return dict(anchors=verified,query_counts=counts,candidates=candidates,blob_identity_groups=groups,all_candidate_metadata_SHA256=digest,prediction_pass=all(r['ordinary_blob_count']>0 for r in counts[:2]))
def inspect_problem(p,diagnostic):
 fields={'version','source','expected_source_bytes','root_tree_SHA1','reported_old_commit_SHA1','reported_commit_link_not_freshly_authenticated','repository_API','anchors','query_basenames','primary_input_query_count','human_candidate_prefix','projection_scalar_cap','no_commit_body_blob_or_source_code_follow'}
 if type(p)is not dict or set(p)!=fields or p['version']!='E986_LOCAL_PINNED_TREE_CANDIDATES_V1'or p['repository_API']!='https://api.github.com/repos/chirila/Voynich-public'or p['query_basenames']!=['Casebook_dip','Casebook_norm','Casebook_diplomatic']or p['reported_commit_link_not_freshly_authenticated']is not True or p['no_commit_body_blob_or_source_code_follow']is not True:raise ValueError('spec')
 for key,want in [('primary_input_query_count',2),('human_candidate_prefix',12),('projection_scalar_cap',4096)]:
  if type(p[key])is not int or p[key]!=want:raise ValueError('fixed bound')
 for key in ['root_tree_SHA1','reported_old_commit_SHA1']:
  if type(p[key])is not str or re.fullmatch('[0-9a-f]{40}',p[key])is None:raise ValueError('ID')
 src=p['source']
 if type(src)is not dict or set(src)!={'path','url','sha256'}or type(p['expected_source_bytes'])is not int or not 0<=p['expected_source_bytes']<=2**20 or src['url']!=p['repository_API']+'/git/trees/'+p['root_tree_SHA1']+'?recursive=1':raise ValueError('source')
 path=(R/src['path']).resolve();out=(R/diagnostic).resolve()
 if not path.is_relative_to(R)or not out.is_relative_to(R/'results/E986/v1')or path.stat().st_size!=p['expected_source_bytes']:raise ValueError('source bounds')
 raw=path.read_bytes();h=hashlib.sha256(raw).hexdigest()
 if h!=src['sha256']:raise ValueError('raw identity')
 if type(p['anchors'])is not list or [a.get('path')if type(a)is dict else None for a in p['anchors']]!=['Corpora/Historical_texts/Casebook_diplomatic','Corpora/Historical_texts/Casebook_norm','R code/3_Create_Historical_Corpus.Rmd']:raise ValueError('fixed anchor roles/order')
 rows,checked=verify_tree(decode(raw),p['root_tree_SHA1'],p['repository_API']);result=inventory(rows,p['anchors'],p['query_basenames'])
 with out.open('x',encoding='ascii')as f:json.dump(dict(algorithm='PARENT_GROUP_DFS_POSTORDER',tree_objects_verified=checked,no_blob_or_commit_body_read=True),f,indent=2);f.write('\n')
 if hashlib.sha256(path.read_bytes()).hexdigest()!=h:raise ValueError('source changed')
 return dict(source_bytes=len(raw),source_SHA256=h,root_tree_SHA1=p['root_tree_SHA1'],directory_entry_count=len(rows),Git_tree_objects_verified=checked,inventory=result,prediction_pass=result['prediction_pass'],P1='EXACT_INPUT_BASENAME_CANDIDATES_ONLY'if result['prediction_pass']else'EXACT_INPUT_BASENAME_CANDIDATE_MISSING',prior_commit_link_reported_only=True,blob_sizes_API_assertions_not_tree_authenticated=True,no_blob_payload_or_input_role_or_physical_admission=True)
