"""Separate delivery and PDF identity predicates, no producer import."""
from hashlib import md5,sha256
EXPECTED='https://zenodo.org/api/records/23113674/files/Voynich_Structural_Decipherment_Without_Lexical_Recovery_v1.0.pdf/content'
SIZE=163508;MD5='c7d56f0d87122337ac38495b83253d81'
def plan(v):
 if not isinstance(v,dict) or v!={'url':EXPECTED,'method':'GET','max_GETs':1,'byte_cap':2097152,'no_redirect':True} or type(v.get('max_GETs')) is not int or type(v.get('byte_cap')) is not int or v.get('no_redirect') is not True:raise ValueError('fixed delivery plan')
 return True
def entity_ready(v,body):
 if not isinstance(v,dict) or not isinstance(body,bytes) or len(body)>2097152:return False
 if type(v.get('status')) is not int or v['status']!=200 or v.get('url')!=EXPECTED or v.get('resolved_url')!=EXPECTED or v.get('content_type')!='application/pdf' or v.get('error') is not None:return False
 coding=v.get('content_encoding','identity');s=v.get('stream')
 if not isinstance(coding,str) or coding.lower() not in ('','identity') or not isinstance(s,dict):return False
 return s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is None or s.get('declared_length_matches') is True)
def failure(reason):return {'P1':'NOT_READY','P2':'NOT_READY','P3':'DOCUMENT_METHOD_AND_NATIVE_NOT_READY','reason':reason,'document_or_method_or_native_admitted':False}
def analyze(r,b):
 if not entity_ready(r,b):return failure('HTTP_OR_TRANSFER_NOT_READY')
 valid=len(b)==SIZE and md5(b).hexdigest()==MD5 and b[:5]==b'%PDF-' and b.rstrip(bytes([32,9,13,10,11,12]))[-5:]==b'%%EOF'
 if not valid:return failure('PDF_SIZE_CHECKSUM_OR_ENVELOPE_NOT_READY')
 return {'P1':'CHECKSUM_MATCHED_PDF_ENTITY_ONLY','P2':'NOMINAL_PDF_ENVELOPE_ONLY','P3':'DOCUMENT_METHOD_AND_NATIVE_NOT_READY','reason':'SUPPLIED_METADATA_AND_ENVELOPE_AGREEMENT_ONLY','bytes':len(b),'sha256':sha256(b).hexdigest(),'md5':md5(b).hexdigest(),'document_or_method_or_native_admitted':False,'PDF_parsed':False,'provider_MD5_not_collision_resistance_or_authorship':True}
