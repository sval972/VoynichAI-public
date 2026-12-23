"""Bottom-up directories, explicit Git basename comparator, separate inventory."""
from pathlib import Path
import hashlib,json,functools,itertools
from tools.E844_io import decode
R=Path(__file__).resolve().parents[1]
def hexid(s,n):return type(s)==str and len(s)==n and all(c in '0123456789abcdef'for c in s)
def order(left,right):
 a=left['path'].rsplit('/',1)[-1].encode();b=right['path'].rsplit('/',1)[-1].encode();i=0
 while i<min(len(a),len(b))and a[i]==b[i]:i+=1
 x=a[i]if i<len(a)else 47 if left['type']=='tree'else 0;y=b[i]if i<len(b)else 47 if right['type']=='tree'else 0
 return(x>y)-(x<y)
def verify_tree(value,expected,api):
 if type(value)!=dict or sorted(value)!=['sha','tree','truncated','url']or value['truncated']is not False or value['sha']!=expected or value['url']!=api+'/git/trees/'+expected or type(value['tree'])!=list or len(value['tree'])>4096:raise ValueError('root')
 rows=value['tree'];paths=[];directories=[''];index={};kinds={'040000':('tree','trees'),'100644':('blob','blobs'),'100755':('blob','blobs'),'120000':('blob','blobs'),'160000':('commit','commits')}
 for row in rows:
  if type(row)!=dict or sorted(row)not in [sorted(['path','mode','type','sha','url']),sorted(['path','mode','type','sha','url','size'])]:raise ValueError('row keys')
  name=row['path']
  if type(name)!=str or not 1<=len(name)<=2048 or '\0'in name or any(55296<=ord(c)<=57343 for c in name):raise ValueError('path scalar')
  parts=name.split('/')
  if any(part in ('','.','..')for part in parts):raise ValueError('path component')
  if row['mode']not in kinds or row['type']!=kinds[row['mode']][0]or not hexid(row['sha'],40):raise ValueError('kind/id')
  if row['url']!=api+'/git/'+kinds[row['mode']][1]+'/'+row['sha']or 'size'in row and(type(row['size'])!=int or row['size']<0):raise ValueError('URL or size')
  paths.append(name);index[name]=row
  if row['type']=='tree':directories.append(name)
 ordered_paths=sorted(paths)
 if any(a==b for a,b in zip(ordered_paths,ordered_paths[1:])):raise ValueError('duplicate path')
 for name in paths:
  parent=name.rsplit('/',1)[0]if'/'in name else''
  if parent and(parent not in index or index[parent]['mode']!='040000'):raise ValueError('parent missing/non-directory')
 def parent(row):return row['path'].rsplit('/',1)[0]if'/'in row['path']else''
 groups={p:list(items)for p,items in itertools.groupby(sorted(rows,key=parent),key=parent)};checked=0
 for directory in sorted(directories,key=lambda p:(-len(p.split('/'))if p else 0,p.encode())):
  records=[]
  for row in sorted(groups.get(directory,[]),key=functools.cmp_to_key(order)):
   mode=b'40000'if row['mode']=='040000'else row['mode'].encode('ascii');name=row['path'].rsplit('/',1)[-1].encode('utf8');records.append(mode+b' '+name+b'\x00'+bytes.fromhex(row['sha']))
  body=b''.join(records);identifier=hashlib.sha1(('tree '+str(len(body))).encode('ascii')+b'\x00'+body).hexdigest()
  if identifier!=(expected if directory==''else index[directory]['sha']):raise ValueError('tree hash')
  checked+=1
 return rows,checked
def inventory(rows,anchors,queries):
 if type(anchors)!=list or len(anchors)!=3:raise ValueError('anchor list')
 seen=[];verified=[]
 for a in anchors:
  if type(a)!=dict or sorted(a)!=['Git_blob_SHA1','bytes','path']or type(a['bytes'])!=int or a['bytes']<0 or a['path']in seen:raise ValueError('anchor schema')
  seen.append(a['path']);matches=[r for r in rows if r['path']==a['path']]
  if len(matches)!=1:raise ValueError('anchor multiplicity')
  r=matches[0]
  if r['type']!='blob'or r['mode']not in ('100644','100755')or r['sha']!=a['Git_blob_SHA1']or r.get('size')!=a['bytes']:raise ValueError('anchor object')
  verified.append({'path':a['path'],'Git_blob_SHA1':a['Git_blob_SHA1'],'bytes':a['bytes'],'same_reported_object_and_size':True})
 output=[];counts=[]
 for query in queries:
  count=eligible=0
  for i,r in enumerate(rows):
   if r['path'].rsplit('/',1)[-1]!=query:continue
   ordinary=r['type']=='blob'and r['mode']in ('100644','100755');count+=1;eligible+=int(ordinary)
   prior=[]
   for a in anchors[:2]:
    if r['type']=='blob'and r['sha']==a['Git_blob_SHA1']:prior.append(a['path'])
   output.append({'query_literal':query,'source_entry_index':i,'path':r['path'],'mode':r['mode'],'type':r['type'],'Git_SHA1':r['sha'],'reported_size':r.get('size'),'reported_URL':r['url'],'ordinary_blob_eligible':ordinary,'same_object_ID_as_prior_verified_export':prior,'candidate_payload_not_newly_verified':True})
  counts.append({'query_literal':query,'all_match_count':count,'ordinary_blob_count':eligible})
 ids=[]
 for r in output:
  if r['type']=='blob'and r['Git_SHA1']not in ids:ids.append(r['Git_SHA1'])
 groups=[{'Git_blob_SHA1':sha,'candidate_indices':[i for i,r in enumerate(output)if r['type']=='blob'and r['Git_SHA1']==sha],'same_object_ID_not_independent_witnesses':True}for sha in sorted(ids)]
 digest=hashlib.sha256(json.dumps(output,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest();positive=counts[0]['ordinary_blob_count']>0 and counts[1]['ordinary_blob_count']>0
 return {'anchors':verified,'query_counts':counts,'candidates':output,'blob_identity_groups':groups,'all_candidate_metadata_SHA256':digest,'prediction_pass':positive}
def inspect_problem(p,diagnostic):
 fields=['version','source','expected_source_bytes','root_tree_SHA1','reported_old_commit_SHA1','reported_commit_link_not_freshly_authenticated','repository_API','anchors','query_basenames','primary_input_query_count','human_candidate_prefix','projection_scalar_cap','no_commit_body_blob_or_source_code_follow']
 if type(p)!=dict or sorted(p)!=sorted(fields)or p['version']!='E986_LOCAL_PINNED_TREE_CANDIDATES_V1'or p['repository_API']!='https://api.github.com/repos/chirila/Voynich-public'or p['query_basenames']!=['Casebook_dip','Casebook_norm','Casebook_diplomatic']or p['reported_commit_link_not_freshly_authenticated']is not True or p['no_commit_body_blob_or_source_code_follow']is not True:raise ValueError('spec')
 if any(type(p[k])!=int or p[k]!=v for k,v in [('primary_input_query_count',2),('human_candidate_prefix',12),('projection_scalar_cap',4096)])or not hexid(p['root_tree_SHA1'],40)or not hexid(p['reported_old_commit_SHA1'],40):raise ValueError('limits or IDs')
 s=p['source']
 if type(s)!=dict or sorted(s)!=['path','sha256','url']or type(p['expected_source_bytes'])!=int or p['expected_source_bytes']not in range(1048577)or s['url']!=p['repository_API']+'/git/trees/'+p['root_tree_SHA1']+'?recursive=1':raise ValueError('source')
 file=R.joinpath(s['path']).resolve();out=R.joinpath(diagnostic).resolve()
 if R not in file.parents or not out.is_relative_to(R/'results/E986/v1')or file.stat().st_size!=p['expected_source_bytes']:raise ValueError('path/size')
 raw=file.read_bytes();h=hashlib.sha256(raw).hexdigest()
 if h!=s['sha256']:raise ValueError('source hash')
 expected_paths=['Corpora/Historical_texts/Casebook_diplomatic','Corpora/Historical_texts/Casebook_norm','R code/3_Create_Historical_Corpus.Rmd']
 if type(p['anchors'])!=list or [a.get('path')if type(a)==dict else None for a in p['anchors']]!=expected_paths:raise ValueError('anchor roles')
 rows,n=verify_tree(decode(raw),p['root_tree_SHA1'],p['repository_API']);data=inventory(rows,p['anchors'],p['query_basenames'])
 with out.open('x',encoding='ascii')as f:json.dump({'algorithm':'BOTTOM_UP_WITH_EXPLICIT_GIT_BASENAME_COMPARATOR','tree_objects_verified':n,'no_blob_or_commit_body_read':True},f,indent=2);f.write('\n')
 if hashlib.sha256(file.read_bytes()).hexdigest()!=h:raise ValueError('source mutation')
 return {'source_bytes':len(raw),'source_SHA256':h,'root_tree_SHA1':p['root_tree_SHA1'],'directory_entry_count':len(rows),'Git_tree_objects_verified':n,'inventory':data,'prediction_pass':data['prediction_pass'],'P1':'EXACT_INPUT_BASENAME_CANDIDATES_ONLY'if data['prediction_pass']else'EXACT_INPUT_BASENAME_CANDIDATE_MISSING','prior_commit_link_reported_only':True,'blob_sizes_API_assertions_not_tree_authenticated':True,'no_blob_payload_or_input_role_or_physical_admission':True}
