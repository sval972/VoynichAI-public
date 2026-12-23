from pathlib import Path
from datetime import datetime,timezone
import sys,struct,zlib,re,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.check_qualified_source_independently import check
O=Path('results/E160/v1');r=load('data/metadata/E160_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_bounded_members','tests.test_qualified_source','tests.test_zip_ranges','tests.test_polygon_geometry','tests.test_line_ctc_control','tests.test_alto_markup','tests.test_source_pair_identity'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 73 tests' in x.stderr
cohort=load('results/E159/v1/selected_cohort.json');fit=[z for z in cohort if z['role']=='FIT'];expected=[(f'fit{i:02d}_{kind}',z['source'][entry]) for i,z in enumerate(fit,1) for kind,entry in [('xml','XML_entry'),('image','JPEG_entry')]]
a=load(O/'acquisition.json');ex=load('data/metadata/E160_exposure.json');records=load(O/'acquired_sources.json') if (O/'acquired_sources.json').exists() else [];s=load(O/'summary.json');attempts=a['attempts'];members=a['members'];assert len(attempts)<=16 and a['reserved_request_bytes']==sum(t['byte_cap'] for t in attempts)<=16000000 and a['body_bytes']==sum(t.get('body',{}).get('bytes',0) for t in attempts)<=16000000 and a['normal_TLS'];assert r['frozen_utc']<ex['started_utc']<=a['started_utc']<a['finished_utc'];assert ex['scope']=='E159FITonly' and ex['frozen_cohort_sha256']==sha('results/E159/v1/selected_cohort.json') and not ex['CAL_FINAL_author_test_native_exposed'] and not ex['source_labels_edited'] and not ex['policy_gates_upgraded']
for t in attempts:
 start,end=t['range'];assert t['byte_cap']==end-start+1<=10000000
 for k in ('body','headers'):
  if k in t:assert sha(t[k]['path'])==t[k]['sha256'] and Path(t[k]['path']).stat().st_size==t[k]['bytes']
checks=[]
for number,m in enumerate(members):
 stem,e=expected[number];assert m['stem']==stem and m['entry']==e and m['bytes']==e['bytes'] and sha(m['path'])==m['sha256'];t,u=attempts[2*number:2*number+2];assert t['stem']==stem+'_header' and u['stem']==stem+'_payload' and t['range']==[e['offset'],e['offset']+29]
 parts=[]
 for v in (t,u):
  assert v['exit_code']==0 and v['response'].startswith('206 ') and v['body']['bytes']==v['byte_cap'];hh=Path(v['headers']['path']).read_text();cr=re.findall(r'(?im)^content-range:\s*bytes ([0-9]+)-([0-9]+)/([0-9]+)',hh);assert tuple(map(int,cr[-1]))==(*v['range'],546198414);assert v['response_header_blocks']==len(re.findall(r'(?im)^HTTP/\S+\s+\d{3}',hh));parts.append(Path(v['body']['path']).read_bytes())
 h=struct.unpack('<4s5H3I2H',parts[0]);assert h[0]==b'PK\x03\x04' and (h[2],h[3],h[6],h[7],h[8])==(e['flags'],e['method'],e['crc32'],e['compressed_bytes'],e['bytes']);n,extra=h[-2:];payload=parts[1];assert payload[:n].decode('utf-8' if e['flags']&2048 else 'cp437')==e['path'];assert u['range']==[e['offset']+30,e['offset']+30+n+extra+e['compressed_bytes']-1];compressed=payload[n+extra:];assert len(compressed)==e['compressed_bytes']
 if e['method']==8:
  z=zlib.decompressobj(-15);decoded=z.decompress(compressed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail
 else:assert e['method']==0;decoded=compressed
 assert decoded==Path(m['path']).read_bytes() and len(decoded)==e['bytes'] and zlib.crc32(decoded)==e['crc32'];checks.append({'stem':stem,'bytes':len(decoded)})
qualified=[]
for i,rec in enumerate(records,1):
 z=fit[i-1];assert rec['source_id']==f'fit{i:02d}' and rec['documentary_key']==z['exact_documentary_key'] and rec['role']=='FIT' and not rec['pixels_visually_reviewed'];assert rec['XML']==members[2*(i-1)] and rec['JPEG']==members[2*(i-1)+1]
 p=O/rec['source_id']
 if (p/'summary.json').exists():
  frame=load(p/'source_frame.json');assert frame['frame_ready'] and frame['header']['filename_for_join']==Path(z['source']['JPEG_entry']['path']).name and frame['header']['unit_for_comparison']=='pixel';q=check(rec['XML']['path'],rec['JPEG']['path'],p);qualified.append(q);print(dict(source=rec['source_id'],independent=q),flush=True)
full=a['status']=='complete' and len(members)==8 and len(qualified)==4 and s['failure'] is None;assert s['full_acquisition_and_qualification']==full;ss=load(O/'source_summaries.json') if (O/'source_summaries.json').exists() else [];assert s['ready_rows_total']==sum(q['ready_features'] for q in qualified) and s['ready_rows_per_source']=={q['source_id']:q['ready_rows'] for q in ss} and s['ready_reference_characters']==sum(q['ready_reference_characters'] for q in ss);assert s['primary_data_gate_pass']==(full and all(q['ready_features']>=10 for q in qualified));assert not s['new_native_data'] and not s['CAL_FINAL_author_test_exposed'] and not s['model_fitted'] and not s['source_truth_or_rights_certified'];assert ex['sources']==records
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=73,original_members_independently_verified=checks,qualified_sources_independently_verified=qualified,prior_unique_hash_checks=len(prior),CAL_FINAL_author_test_native_exposed=False,model_refitted=False));print(load(O/'validation.json'))
