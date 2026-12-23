import io,zipfile,csv,base64,hashlib

def defaults(profile):
 d=profile['distribution_directory'];deps=profile['source_requires_dist'];python=profile['source_requires_python'];m='Metadata-Version: 2.1\nName: '+profile['expected_name']+'\nVersion: '+profile['expected_version']+'\n'
 if python is not None:m+='Requires-Python: '+python+'\n'
 if deps is not None:
  for dep in deps:m+='Requires-Dist: '+dep+'\n'
 m+='License: SYNTHETIC CLAIM\nLicense-File: LICENSE\nClassifier: SYNTHETIC\n\nSYNTHETIC_DESCRIPTION_NOT_REVIEWED\n';wheel='Wheel-Version: 1.0\nGenerator: SYNTHETIC\nRoot-Is-Purelib: false\nTag: '+'-'.join(profile['filename_tag_components'])+'\n'
 return {d+'/METADATA':m.encode(),d+'/WHEEL':wheel.encode(),d+'/LICENSE':b'SYNTHETIC_LICENSE_BODY_NOT_REVIEWED\n','synthetic_pkg/__init__.py':b'# SYNTHETIC NEVER EXECUTED\n'}

def make(profile,files=None):
 files=defaults(profile) if files is None else files.copy();d=profile['distribution_directory'];rows=[]
 for name,b in sorted(files.items()):rows.append([name,'sha256='+base64.urlsafe_b64encode(hashlib.sha256(b).digest()).decode().rstrip('='),str(len(b))])
 rows.append([d+'/RECORD','','']);text=io.StringIO(newline='');csv.writer(text).writerows(rows);files[d+'/RECORD']=text.getvalue().encode();sink=io.BytesIO()
 with zipfile.ZipFile(sink,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for name,b in files.items():
   info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=0o100644<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
 return sink.getvalue()
