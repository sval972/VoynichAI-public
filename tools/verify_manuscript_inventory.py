from pathlib import Path
from datetime import datetime,timezone
import sys,csv,io,struct,subprocess
from collections import Counter,defaultdict
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E158/v1');r=load('data/metadata/E158_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_manuscript_inventory','tests.test_source_pair_identity','tests.test_zip_ranges'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 30 tests' in x.stderr
raw=Path('data/raw/E083_sources/biblia_catalogue.txt').read_bytes();values=list(csv.reader(io.StringIO(raw.decode('utf-8')),delimiter='\t',quoting=csv.QUOTE_NONE,strict=True));header=values[0];expected_fields=[dict(zip(header,z)) for z in values[1:] if z];cat=load(O/'catalogue_parse.json');records=load(O/'associations.json');assert len(expected_fields)==len(records)==len(cat['rows']);assert cat['headers']==header;by_filename=Counter(f['filename'] for f in expected_fields)
inv=load('results/E083/v1/biblia_inventory.json');entries=inv['entries'];tail=Path('data/raw/E083_sources/biblia_zip_tail.bin').read_bytes();origin=inv['total_bytes']-len(tail);pos=inv['directory_offset']-origin;directory=[]
while tail[pos:pos+4]==b'PK\x01\x02':
 s=struct.unpack_from('<4s6H3I5H2I',tail,pos);n,extra,comment=s[10:13];name=tail[pos+46:pos+46+n].decode('utf-8' if s[3]&2048 else 'cp437');directory.append(dict(path=name,flags=s[3],method=s[4],crc32=s[7],compressed_bytes=s[8],bytes=s[9],offset=s[16]));pos+=46+n+extra+comment
assert directory==entries;xmls=defaultdict(list);jpgs=defaultdict(list)
for e in entries:
 name=Path(e['path']).name
 if e['path'].endswith('.xml'):xmls[name].append(e)
 elif e['path'].endswith('.jpg'):jpgs[name].append(e)
exposed={(z['catalogue_row']['fields']['library'],z['catalogue_row']['fields']['Shelfmark']) for z in load('results/E151/v1/source_identities.json')};grouped=defaultdict(list);complete=0;unique=0
for f,z,row in zip(expected_fields,records,cat['rows']):
 assert z['catalogue_row']==row and row['fields']==f and raw[row['byte_start']:row['byte_end']].decode('utf-8')==row['raw_row_utf8'];assert z['filename']==f['filename'];name=f['filename'];x=xmls[name];j=jpgs[name[:-4]+'.jpg'] if name.endswith('.xml') else [];pair=by_filename[name]==1 and len(x)==len(j)==1 and name.endswith('.xml');key=(f['library'],f['Shelfmark']) if f['library'] and f['Shelfmark'] else None;assert z['XML_matches']==x and z['JPEG_matches']==j and z['unique_pair_ready']==pair and z['identity_complete']==(key is not None) and z['documentary_key']==(list(key) if key else None) and z['author_role']==f['test/train'] and z['previous_group_exposure']==(key in exposed if key else False);complete+=key is not None;unique+=pair
 if key:grouped[key].append((f,z))
groups=load(O/'documentary_groups.json');candidates=[];assert [tuple(z['documentary_key']) for z in groups]==sorted(grouped)
for g in groups:
 key=tuple(g['documentary_key']);items=grouped[key];roles=sorted({f['test/train'] for f,z in items});pairs=sorted([z for f,z in items if z['unique_pair_ready']],key=lambda z:z['filename']);eligible=roles==['train'] and key not in exposed and bool(pairs);assert g['author_roles']==roles and g['rows']==len(items) and g['unique_pair_rows']==len(pairs) and g['planning_eligible']==eligible and g['catalogue_line_numbers']==[z['catalogue_row']['line_number'] for f,z in items] and not g['independent_scribe_certified']
 if eligible:
  chosen=pairs[0];candidates.append((key,chosen['filename'],chosen))
candidates.sort(key=lambda z:(*z[0],z[1]));stored=load(O/'all_candidates.json');roster=load(O/'planning_roster.json');assert len(stored)==len(candidates) and len(roster)==min(4,len(candidates))
for c,(key,name,z) in zip(stored,candidates):assert tuple(c['documentary_key'])==key and c['filename']==name and c['XML_entry']==z['XML_matches'][0] and c['JPEG_entry']==z['JPEG_matches'][0] and c['catalogue_row']==z['catalogue_row']
for c,(key,name,z) in zip(roster,candidates[:4]):
 assert tuple(c['documentary_key'])==key and c['filename']==name and c['author_role']=='train' and key not in exposed and not c['new_pixels_or_text_acquired'];entry=c['JPEG_entry'];recipe=c.get('image_recipe')
 if c['image_recipe_ready']:
  assert recipe['entry']==entry and recipe['header_range']==[entry['offset'],entry['offset']+29] and recipe['archive_total_bytes']==546198414 and recipe['source_crc32']==entry['crc32'] and recipe['source_image_bytes']==entry['bytes'] and recipe['expected_local_name_bytes']==len(entry['path'].encode('utf-8' if entry['flags']&2048 else 'cp437')) and recipe['max_payload_bytes']==entry['compressed_bytes']+recipe['expected_local_name_bytes']+65535 and recipe['max_payload_bytes']<10000000 and not recipe['full_archive_download_permitted']
 assert c['annotation_range_planning']['entry']==c['XML_entry'] and c['annotation_range_planning']['no_request_made']
s=load(O/'summary.json');assert s['catalogue_rows']==len(records) and s['complete_identity_rows']==complete and s['incomplete_identity_rows']==len(records)-complete and s['unique_pair_rows']==unique and s['documentary_groups']==len(groups) and s['cross_author_role_groups']==sum(len(g['author_roles'])>1 for g in groups) and s['eligible_additional_author_train_groups']==len(candidates) and s['primary_structural_data_gate_pass']==(len(candidates)>=4);assert s['author_role_row_counts']==dict(Counter(f['test/train'] for f in expected_fields)) and s['library_row_counts']==dict(Counter(f['library'] for f in expected_fields)) and s['script_label_row_counts']==dict(Counter(f['script_type'] for f in expected_fields)) and s['date_missing_rows']==sum(not f['Date'] for f in expected_fields) and s['selected_candidate_images_total_bytes']==sum(c['JPEG_entry']['bytes'] for c in roster) and s['selected_candidate_XML_total_bytes']==sum(c['XML_entry']['bytes'] for c in roster) and s['selected_image_recipe_ready']==sum(c['image_recipe_ready'] for c in roster) and not s['future_role_assignment_frozen'] and not s['independent_scribe_or_rights_certified'];assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=30,catalogue_rows_independently_parsed=len(records),central_directory_entries_reconstructed=len(directory),documentary_groups_checked=len(groups),candidate_groups_checked=len(candidates),selected_roster=len(roster),raw_row_byte_spans_checked=len(records),prior_unique_hash_checks=len(prior),new_source_downloads=0,new_CONTENT_or_pixels=False,new_native_data=False));print(load(O/'validation.json'))
