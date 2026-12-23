"""Manual ASCII map parser and separately assembled code-identity report."""
import hashlib
from tools import E960_io as store
PATHS=('src/corpus/ivtff.py','src/statistics/baselines.py','tools/run_baselines.py')
EXTRA=('data/metadata/folio_split.json','data/processed/loci.jsonl','experiments/E002_line_position_protocol.md')
def ishex(v,n):return type(v)==str and len(v)==n and all(ch in '0123456789abcdef'for ch in v)
def resolve(raw,prefix='4205e51'):
 if type(raw)!=bytes or len(raw)>1048576 or not ishex(prefix,7):raise ValueError('map input')
 text=raw.decode('ascii')
 if any(ch=='\r'and text[i+1:i+2]!='\n'for i,ch in enumerate(text)):raise ValueError('bare CR')
 lines=text.split('\n')
 if lines[-1]=='':lines.pop()
 clean=[]
 for line in lines:
  if line.endswith('\r'):line=line[:-1]
  if '\r'in line:raise ValueError('CR')
  clean.append(line)
 if not clean or clean[0]!='old_commit,new_commit'or len(clean)>491:raise ValueError('header/rows')
 seenold=[];seennew=[];matching=[]
 for line in clean[1:]:
  if len(line)!=81 or line[40]!=',':raise ValueError('row size')
  old=line[:40];new=line[41:]
  if not ishex(old,40)or not ishex(new,40)or old in seenold or new in seennew:raise ValueError('hex/duplicate')
  seenold.append(old);seennew.append(new)
  if old[:7]==prefix:matching.append({'old_commit':old,'new_commit':new})
 return {'row_count':len(seenold),'prefix_matches':len(matching),'selected':matching[0]if len(matching)==1 else None}
def digest(data):
 h=hashlib.sha256()
 for offset in range(0,len(data),4096):h.update(data[offset:offset+4096])
 return h.hexdigest()
def analyze(frame_path):
 folder=store.local(frame_path).parent;f=store.read(frame_path)
 if type(f)!=dict or sorted(f)!=['aggregate_SHA256','bindings','code_paths','resolution','status','version']or f['version']!='E960_FRAME_V1'or f['code_paths']!=list(PATHS)or type(f['bindings'])!=dict:raise ValueError('frame schema')
 required=['map.csv','origin.json']
 if f['status']=='READY':
  required+=['provenance.json','artifact.json']
  for i in range(3):required.append('current_'+str(i)+'.bin');required.extend('git_'+str(i)+'_'+s for s in ['stdout.bin','stderr.bin','launch.json','terminal.json'])
 if sorted(f['bindings'])!=sorted(required):raise ValueError('allowlisted frame files')
 for name in required:
  if not ishex(f['bindings'][name],64)or(folder/name).stat().st_size>1048576 or digest((folder/name).read_bytes())!=f['bindings'][name]:raise ValueError('bound bytes/cap')
 resolution=resolve((folder/'map.csv').read_bytes())
 if f['resolution']!=resolution:raise ValueError('mapped identity')
 if resolution['selected']is None:
  if f['status']!='MAP_UNASSESSED'or f['aggregate_SHA256']is not None:raise ValueError('conditional')
  return dict(selection_status='UNASSESSED_MAP_IDENTITY',resolution=resolution,artifact_result_hash_link_pass=None,rows=[],prediction_pass=None,current_all_match=None,historical_execution_equivalence='UNVERIFIED',parser_to_processed_cache_lineage='UNVERIFIED',physical_boundary_readiness='NOT_ESTABLISHED')
 if f['status']!='READY'or not ishex(f['aggregate_SHA256'],64):raise ValueError('source status')
 p=store.read((folder/'provenance.json').relative_to(store.R));m=store.read((folder/'artifact.json').relative_to(store.R))
 if type(p)!=dict or sorted(p)!=['created_at','hashes','protocol','python','seed','split']or type(p['created_at'])!=str or type(p['python'])!=str or p['split']!='train'or p['protocol']!=EXTRA[2]or type(p['hashes'])!=dict or sorted(p['hashes'])!=sorted(PATHS+EXTRA):raise ValueError('provenance schema')
 for value in p['hashes'].values():
  if not ishex(value,64):raise ValueError('recorded hash')
 if type(m)!=dict or sorted(m)!=['controls','line_metrics_file','line_metrics_sha256','note','rows','source_result','source_result_sha256','unit_test_log']:raise ValueError('artifact schema')
 for key,value in [('source_result','results/E002_training_baselines.json'),('line_metrics_file','results/E002_training_line_metrics.csv'),('controls','results/E002_controls.json'),('unit_test_log','logs/pipeline_tests.log')]:
  if m[key]!=value:raise ValueError('artifact path')
 if type(m['rows'])!=int or m['rows']<0 or type(m['note'])!=str or not ishex(m['source_result_sha256'],64)or not ishex(m['line_metrics_sha256'],64)or m['source_result_sha256']!=f['aggregate_SHA256']:raise ValueError('artifact fields/link')
 result=[]
 for i,path in enumerate(PATHS):
  old=(folder/('git_'+str(i)+'_stdout.bin')).read_bytes();now=(folder/('current_'+str(i)+'.bin')).read_bytes()
  if len(old)>1048576 or len(now)>1048576:raise ValueError('code cap')
  a=digest(old);b=digest(now);c=p['hashes'][path];result.append({'path':path,'recorded_SHA256':c,'historical_Git_SHA256':a,'current_source_SHA256':b,'historical_matches_recorded':a==c,'current_matches_recorded':b==c,'historical_current_equal':a==b})
 return dict(selection_status='MAPPED_SNAPSHOT_ASSESSABLE',resolution=resolution,artifact_result_hash_link_pass=True,rows=result,prediction_pass=all(v['historical_matches_recorded']for v in result),current_all_match=all(v['current_matches_recorded']for v in result),historical_execution_equivalence='UNVERIFIED',parser_to_processed_cache_lineage='UNVERIFIED',physical_boundary_readiness='NOT_ESTABLISHED')
