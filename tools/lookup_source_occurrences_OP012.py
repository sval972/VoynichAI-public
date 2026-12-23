"""Optional snapshot mention lookup; never replaces required OP006/manual review."""
from pathlib import Path
import sys,json,argparse,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP012_io as io

def publication(m,a,index,hashes,guard):
 assert m['status']=='COMPLETE_LITERAL_OCCURRENCE_INDEX'and m['index']==io.INDEX and m['index_SHA256']==hashes['index']and m['audit_SHA256']==hashes['audit']and m['freeze_SHA256']==hashes['freeze']
 assert type(guard['worker_returncode'])is int and guard['worker_returncode']==0 and not guard['storage_events']and guard['stop_reason']is None and guard['script']=='tools/OP012_actual_OP.py'and type(m['creator_pid'])is int and m['creator_pid']==guard['worker_pid']and guard['started_utc']<=m['utc']<=guard['finished_utc']
 assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['input_identity_after']is True and a['all_owned_children_ended']is True and a['complete_ledgers_identical']is True and a['status']==m['status']and index==a['projection'];return True

def current_status(path,expected_hash,expected_bytes):
 p=io.local(path)
 if not p.is_file():return 'MISSING'
 if p.stat().st_size!=expected_bytes:return 'CHANGED_NOT_REFRESHED'
 return 'UNCHANGED'if io.sha(path)==expected_hash else'CHANGED_NOT_REFRESHED'

def query(index,url=None,digest=None):
 from tools.OP012_occurrences_A import url as valid_url,digest as valid_hash
 if url is None and digest is None:raise ValueError('key required')
 if url is not None and not valid_url(url):raise ValueError('literal URL')
 if digest is not None and not valid_hash(digest):raise ValueError('literal SHA256')
 assert index['schema']=='OP012_LITERAL_METADATA_OCCURRENCES_V1';matches=[]
 for r in index['records']:
  if((r['role']in ['LITERAL_URL_FIELD_MENTION','LITERAL_URL_LIST_MENTION']and url is not None and r['value']==url)or(r['role']in ['LITERAL_DIGEST_FIELD_CLAIM','BOUND_RAW_PATH_DIGEST_ASSERTION']and digest is not None and r['value']==digest)):matches.append(r)
 return dict(status='REVIEW_LITERAL_METADATA_MENTIONS'if matches else'UNKNOWN_IN_SNAPSHOT_COVERAGE',query=dict(url=url,SHA256=digest),matches=matches,match_files=len({r['file']for r in matches}),no_URL_digest_or_page_join=True,no_first_use_independence_pristine_or_authorization_established=True,required_OP006_and_manual_review_still_required=True)

def drive(url,digest,output):
 if re.fullmatch(r'results/OP012/lookups/[A-Za-z0-9][A-Za-z0-9_.-]{0,127}[.]json',output)is None:raise ValueError('dedicated exclusive lookup output required')
 m=io.read(io.BASE+'/index_manifest.json');g=io.guard('OP_OP012_actual_v1');io.verify_lookup();a=io.read(io.BASE+'/independent_audit.json');index=io.read(io.INDEX);publication(m,a,index,dict(index=io.sha(io.INDEX),audit=io.sha(io.BASE+'/independent_audit.json'),freeze=io.sha(io.FREEZE)),g);value=query(index,url,digest)
 states=[];snapshot={r['path']:r for r in io.read(io.INVENTORY)['files']}
 for path,h in sorted({(r['file'],r['file_SHA256'])for r in value['matches']}):
  assert path in snapshot and snapshot[path]['SHA256']==h;states.append(dict(path=path,snapshot_SHA256=h,current_status=current_status(path,h,snapshot[path]['bytes'])))
 value['matched_file_current_identity']=states;value['snapshot_index_SHA256']=m['index_SHA256'];io.write(output,value);return dict(status=value['status'],occurrences=len(value['matches']),matched_files=value['match_files'],changed_or_missing_files=sum(x['current_status']!='UNCHANGED'for x in states),saved_full_output=output,no_source_request_or_permission=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--url');p.add_argument('--sha256');p.add_argument('--output',required=True);v=p.parse_args();print(json.dumps(drive(v.url,v.sha256,v.output),sort_keys=True))
