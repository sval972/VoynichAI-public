from tools.E1007_zip_B import inspect_zip
def measure(raw):
 if raw[:4]!=bytes([80,75,3,4]):raise ValueError('byte0 local ZIP signature required')
 start=max(0,len(raw)-65557)
 for pos in range(len(raw)-22,start-1,-1):
  if raw[pos:pos+4]==b'PK\x05\x06' and pos+22+int.from_bytes(raw[pos+20:pos+22],'little')==len(raw):
   if int.from_bytes(raw[pos+10:pos+12],'little')>4096:raise ValueError('directory entry cap')
 metadata=inspect_zip(raw);assert metadata['directory_member_count']<=4096;basenames=[];eligible=True;directories=0
 for row in metadata['members']:
  if row['directory_by_name']:directories+=1;continue
  name=''
  for c in row['name']:
   if c=='/':name=''
   else:name+=c
  basenames.append(name)
  if row['reported_uncompressed_bytes']<=0 or not row['safe_relative_path'] or not row['compression_supported'] or row['directory_by_attr'] or row['reported_symlink'] or row['reported_special_file']:eligible=False
 basenames.sort();conditions=dict(exactly_two_files=len(basenames)==2,expected_basenames_once=basenames==['uji2.names','ujipenchars2.txt'],file_metadata_eligible=eligible,no_duplicate_full_names=metadata['duplicate_member_name_groups_count']==0)
 primary=True
 for flag in conditions.values():
  if flag is not True:primary=False
 return metadata,dict(directory_records=directories,file_records=len(basenames),conditions=conditions,primary=primary)
