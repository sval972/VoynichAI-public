"""Independent envelope and delivery checks; no external checksum oracle."""
from hashlib import md5,sha256
EXPECTED='https://arxiv.org/pdf/2609.20835v1'
def plan(v):
 if not isinstance(v,dict) or v!={'url':EXPECTED,'method':'GET','max_GETs':1,'byte_cap':8388608,'no_redirect':True} or type(v.get('max_GETs')) is not int or type(v.get('byte_cap')) is not int or v.get('no_redirect') is not True:raise ValueError('fixed version delivery plan')
 return True
def entity_ready(v,body):
 if not isinstance(v,dict) or not isinstance(body,bytes) or len(body)>8388608:return False
 if type(v.get('status')) is not int or v['status']!=200 or v.get('url')!=EXPECTED or v.get('resolved_url')!=EXPECTED or v.get('content_type')!='application/pdf' or v.get('error') is not None:return False
 coding=v.get('content_encoding','identity');s=v.get('stream')
 if not isinstance(coding,str) or coding.lower() not in ('','identity') or not isinstance(s,dict):return False
 return s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is None or s.get('declared_length_matches') is True)
def failure(reason):return {'P1':'NOT_READY','P2':'PRINTED_IDENTITY_UNVERIFIED','P3':'DOCUMENT_METHOD_AND_NATIVE_NOT_READY','reason':reason,'document_or_method_or_native_admitted':False}
def analyze(r,b):
 if not entity_ready(r,b):return failure('HTTP_OR_TRANSFER_NOT_READY')
 if len(b)==0 or b[:5]!=b'%PDF-' or b.rstrip(bytes([32,9,13,10,11,12]))[-5:]!=b'%%EOF':return failure('PDF_ENVELOPE_NOT_READY')
 return {'P1':'NOMINAL_PDF_ENTITY_ONLY','P2':'PRINTED_IDENTITY_UNVERIFIED','P3':'DOCUMENT_METHOD_AND_NATIVE_NOT_READY','reason':'NOMINAL_ENVELOPE_NO_EXTERNAL_SIZE_OR_HASH_OR_IDENTITY_ORACLE','bytes':len(b),'sha256':sha256(b).hexdigest(),'md5':md5(b).hexdigest(),'document_or_method_or_native_admitted':False,'PDF_parsed':False,'version_pin_request_not_printed_identity_proof':True}
