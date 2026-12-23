import re,struct
from collections import Counter
from tools.E1007_zip_A import inspect_zip
EXPECTED=['uji2.names','ujipenchars2.txt']
def measure(raw):
 if not raw.startswith(b'PK\x03\x04'):raise ValueError('byte0 local ZIP signature required')
 for m in re.finditer(re.escape(b'PK\x05\x06'),raw[max(0,len(raw)-65557):]):
  pos=max(0,len(raw)-65557)+m.start()
  if pos+22<=len(raw) and pos+22+struct.unpack_from('<H',raw,pos+20)[0]==len(raw):
   if struct.unpack_from('<H',raw,pos+10)[0]>4096:raise ValueError('directory entry cap')
 m=inspect_zip(raw);assert m['directory_member_count']<=4096;files=[r for r in m['members']if not r['directory_by_name']]
 conditions=dict(exactly_two_files=len(files)==2,expected_basenames_once=Counter(r['name'].rsplit('/',1)[-1]for r in files)==Counter(EXPECTED),file_metadata_eligible=all(r['reported_uncompressed_bytes']>0 and r['safe_relative_path'] and r['compression_supported'] and not r['directory_by_attr'] and not r['reported_symlink'] and not r['reported_special_file']for r in files),no_duplicate_full_names=m['duplicate_member_name_groups_count']==0)
 selection=dict(directory_records=len(m['members'])-len(files),file_records=len(files),conditions=conditions,primary=all(conditions.values()));return m,selection
