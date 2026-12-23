"""CSV-based mapping and byte-identity checker, no reference imports."""
import csv,io,re,hashlib
from pathlib import Path
from tools import E960_io as store
CODE=['src/corpus/ivtff.py','src/statistics/baselines.py','tools/run_baselines.py']
OTHER=['data/metadata/folio_split.json','data/processed/loci.jsonl','experiments/E002_line_position_protocol.md']
def hexform(s,n):return type(s)is str and re.fullmatch('[0-9a-f]{'+str(n)+'}',s)is not None
def resolve(raw,prefix='4205e51'):
 if type(raw)is not bytes or len(raw)>2**20 or type(prefix)is not str or not hexform(prefix,7):raise ValueError('map/prefix')
 text=raw.decode('ascii','strict')
 if any(c in text for c in ['"','\t','\v','\f'])or '\r'in text.replace('\r\n',''):raise ValueError('map characters')
 rows=list(csv.reader(io.StringIO(text,newline=''),strict=True))
 if not rows or rows[0]!=['old_commit','new_commit']or not 0<=len(rows)-1<=490:raise ValueError('map header/cap')
 old=set();new=set();matches=[]
 for row in rows[1:]:
  if len(row)!=2 or not all(hexform(x,40)for x in row)or row[0]in old or row[1]in new:raise ValueError('map row/duplicate')
  old.add(row[0]);new.add(row[1])
  if row[0].startswith(prefix):matches.append(dict(old_commit=row[0],new_commit=row[1]))
 return dict(row_count=len(rows)-1,prefix_matches=len(matches),selected=matches[0]if len(matches)==1 else None)

def analyze(frame_path):
 root=store.local(frame_path).parent;f=store.read(frame_path);keys={'version','status','resolution','aggregate_SHA256','code_paths','bindings'}
 if type(f)is not dict or set(f)!=keys or f['version']!='E960_FRAME_V1'or f['code_paths']!=CODE or type(f['bindings'])is not dict:raise ValueError('frame')
 ready={'map.csv','origin.json','provenance.json','artifact.json'}|{f'current_{i}.bin'for i in range(3)}|{f'git_{i}_{s}'for i in range(3)for s in ['stdout.bin','stderr.bin','launch.json','terminal.json']};conditional={'map.csv','origin.json'}
 if set(f['bindings'])!=(ready if f['status']=='READY'else conditional):raise ValueError('frame files')
 for name,h in f['bindings'].items():
  if not hexform(h,64)or(root/name).stat().st_size>2**20 or hashlib.sha256((root/name).read_bytes()).hexdigest()!=h:raise ValueError('frame hash/cap')
 resolution=resolve((root/'map.csv').read_bytes())
 if f['resolution']!=resolution:raise ValueError('resolution binding')
 if resolution['selected']is None:
  if f['status']!='MAP_UNASSESSED'or f['aggregate_SHA256']is not None:raise ValueError('conditional map')
  return dict(selection_status='UNASSESSED_MAP_IDENTITY',resolution=resolution,artifact_result_hash_link_pass=None,rows=[],prediction_pass=None,current_all_match=None,historical_execution_equivalence='UNVERIFIED',parser_to_processed_cache_lineage='UNVERIFIED',physical_boundary_readiness='NOT_ESTABLISHED')
 if f['status']!='READY'or not hexform(f['aggregate_SHA256'],64):raise ValueError('ready source')
 p=store.read((root/'provenance.json').relative_to(store.R));m=store.read((root/'artifact.json').relative_to(store.R))
 if type(p)is not dict or set(p)!={'created_at','python','split','seed','protocol','hashes'}or type(p['created_at'])is not str or type(p['python'])is not str or p['split']!='train'or p['protocol']!=OTHER[2]or type(p['hashes'])is not dict or set(p['hashes'])!=set(CODE+OTHER)or not all(hexform(v,64)for v in p['hashes'].values()):raise ValueError('provenance')
 fields={'source_result','source_result_sha256','line_metrics_file','line_metrics_sha256','rows','controls','unit_test_log','note'}
 if type(m)is not dict or set(m)!=fields or m['source_result']!='results/E002_training_baselines.json'or m['line_metrics_file']!='results/E002_training_line_metrics.csv'or m['controls']!='results/E002_controls.json'or m['unit_test_log']!='logs/pipeline_tests.log'or type(m['rows'])is not int or m['rows']<0 or type(m['note'])is not str or not hexform(m['source_result_sha256'],64)or not hexform(m['line_metrics_sha256'],64):raise ValueError('artifact metadata')
 if m['source_result_sha256']!=f['aggregate_SHA256']:raise ValueError('artifact aggregate hash link')
 rows=[]
 for i,path in enumerate(CODE):
  historical=(root/f'git_{i}_stdout.bin').read_bytes();current=(root/f'current_{i}.bin').read_bytes()
  if len(historical)>2**20 or len(current)>2**20:raise ValueError('code cap')
  h=hashlib.sha256(historical).hexdigest();c=hashlib.sha256(current).hexdigest();r=p['hashes'][path];rows.append(dict(path=path,recorded_SHA256=r,historical_Git_SHA256=h,current_source_SHA256=c,historical_matches_recorded=h==r,current_matches_recorded=c==r,historical_current_equal=h==c))
 return dict(selection_status='MAPPED_SNAPSHOT_ASSESSABLE',resolution=resolution,artifact_result_hash_link_pass=True,rows=rows,prediction_pass=all(r['historical_matches_recorded']for r in rows),current_all_match=all(r['current_matches_recorded']for r in rows),historical_execution_equivalence='UNVERIFIED',parser_to_processed_cache_lineage='UNVERIFIED',physical_boundary_readiness='NOT_ESTABLISHED')
