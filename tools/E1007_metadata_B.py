import hashlib,re
from tools import E1007_io as io
from tools.E1007_packet_B import packet
from tools.E1007_zip_B import inspect_zip
def project(paths,owned_pins=None):
 if type(paths)!=list or len(paths)!=2:raise ValueError('source count')
 expected=io.read(io.SOURCE)['pins']if owned_pins is None else owned_pins
 if type(expected)!=list or len(expected)!=2:raise ValueError('pin count')
 output=[];ledger=[];states=[]
 for n in range(2):
  raw,f=packet(paths[n],n);ident=None;table=None;state=None
  if raw is not None:
   pin=expected[n]
   if type(pin)!=dict or sorted(pin)!=['blob_SHA1','bytes']or type(pin['bytes'])!=int or type(pin['blob_SHA1'])!=str:raise ValueError('pin types')
   oid=hashlib.sha1(('blob '+str(len(raw))).encode('ascii')+bytes([0])+raw).hexdigest();match=oid==pin['blob_SHA1']and len(raw)==pin['bytes']
   ident=dict(actual_bytes=len(raw),actual_SHA256=hashlib.sha256(raw).hexdigest(),computed_Git_blob_SHA1=oid,expected_bytes=pin['bytes'],expected_Git_blob_SHA1=pin['blob_SHA1'],matches_reported_pin=match)
   if match:
    parsed=inspect_zip(raw);table={k:v for k,v in parsed.items()if k!='members'}
    for member in parsed['members']:ledger.append(dict(slot=n,member=member))
    state=True
   else:state=False
  output.append(dict(slot=n,source_frame=f,byte_identity=ident,directory=table));states.append(state)
 if any(v is False for v in states):result=False
 elif any(v is None for v in states):result=None
 else:result=True
 return dict(archive_slots=output,prediction_pass=result,member_payload_decompressions=0,no_member_roles_or_native_admission=True),ledger
