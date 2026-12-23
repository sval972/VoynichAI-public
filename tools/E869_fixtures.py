from io import BytesIO
from pathlib import Path
import zipfile,hashlib
from tools.E844_io import local
from tools.E867_archive_reference import archive

def make_profiles(root,file_groups):
 profiles=[]
 for i,files in enumerate(file_groups):
  sink=BytesIO()
  with zipfile.ZipFile(sink,'w',compression=zipfile.ZIP_STORED) as z:
   for name,b in files.items():
    info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=((0o40755<<16)|16) if name.endswith('/') else (0o100644<<16);info.compress_type=zipfile.ZIP_STORED;z.writestr(info,b)
  raw=sink.getvalue();source=root+'/source_'+str(i)+'.whl';local(source).open('xb').write(raw);rows,blobs,layout=archive(raw);profiles.append(dict(index=i,source_path=source,expected_size=len(raw),expected_SHA256=hashlib.sha256(raw).hexdigest(),filename=('a' if i==0 else 'b')+'-1.0-py3-none-any.whl',expected_members=rows,expected_non_directory_files=len(blobs),expected_uncompressed_bytes=sum(map(len,blobs.values()))))
 return profiles

def inputs(root,groups=None):
 groups=[{'a/__init__.py':b'# SYNTHETIC NEVER EXECUTED\n','a-1.0.dist-info/entry_points.txt':b'SYNTHETIC METADATA NEVER EXECUTED\n'},{'b/__init__.py':b'# SYNTHETIC NEVER EXECUTED\n'}] if groups is None else groups;profiles=make_profiles(root,groups);overlay=root+'/overlay';return dict(profiles=profiles,overlay_root=overlay,overlay_site=overlay+'/Lib/site-packages',expected_files=sum(p['expected_non_directory_files'] for p in profiles),expected_payload_bytes=sum(p['expected_uncompressed_bytes'] for p in profiles),combined_payload_cap=16777216)
