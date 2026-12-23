import hashlib
from tools import E1007_io as io
from tools.E1007_packet_A import packet
from tools.E1007_zip_A import inspect_zip
def project(paths,owned_pins=None):
 if type(paths)is not list or len(paths)!=2:raise ValueError('two slots')
 s=io.read(io.SOURCE);pins=s['pins']if owned_pins is None else owned_pins
 if type(pins)is not list or len(pins)!=2:raise ValueError('pins')
 slots=[];rows=[];conditions=[]
 for slot,p in enumerate(paths):
  body,frame=packet(p,slot);identity=None;directory=None;condition=None
  if body is not None:
   pin=pins[slot]
   if type(pin)is not dict or set(pin)!={'bytes','blob_SHA1'}or type(pin['bytes'])is not int or type(pin['blob_SHA1'])is not str:raise ValueError('pin schema')
   h=hashlib.sha1(b'blob '+str(len(body)).encode('ascii')+b'\0'+body).hexdigest();ok=len(body)==pin['bytes']and h==pin['blob_SHA1']
   identity=dict(actual_bytes=len(body),actual_SHA256=hashlib.sha256(body).hexdigest(),computed_Git_blob_SHA1=h,expected_bytes=pin['bytes'],expected_Git_blob_SHA1=pin['blob_SHA1'],matches_reported_pin=ok)
   if ok:
    d=inspect_zip(body);members=d.pop('members');directory=d
    rows.extend(dict(slot=slot,member=x)for x in members);condition=True
   else:condition=False
  slots.append(dict(slot=slot,source_frame=frame,byte_identity=identity,directory=directory));conditions.append(condition)
 result=False if False in conditions else None if None in conditions else True
 return dict(archive_slots=slots,prediction_pass=result,member_payload_decompressions=0,no_member_roles_or_native_admission=True),rows
