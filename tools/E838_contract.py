import hashlib
URL='https://arxiv.org/pdf/2609.20835v1';CAP=8388608
def plan(x):
 if type(x) is not dict or x!=dict(url=URL,method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True) or type(x.get('max_GETs')) is not int or type(x.get('byte_cap')) is not int or x.get('no_redirect') is not True:raise ValueError('exact pinned one-file plan')
 return True
def entity_ready(r,b):
 if type(r) is not dict or type(b) is not bytes or len(b)>CAP:return False
 s=r.get('stream');enc=r.get('content_encoding','identity')
 return bool(type(r.get('status')) is int and r['status']==200 and r.get('url')==r.get('resolved_url')==URL and r.get('error') is None and r.get('content_type')=='application/pdf' and type(enc) is str and enc.casefold() in ['','identity'] and type(s) is dict and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None))
def failed(reason):return dict(P1='NOT_READY',P2='PRINTED_IDENTITY_UNVERIFIED',P3='DOCUMENT_METHOD_AND_NATIVE_NOT_READY',reason=reason,document_or_method_or_native_admitted=False)
def analyze(r,b):
 if not entity_ready(r,b):return failed('HTTP_OR_TRANSFER_NOT_READY')
 if not b or not b.startswith(b'%PDF-') or not b.rstrip(b' \t\r\n\v\f').endswith(b'%%EOF'):return failed('PDF_ENVELOPE_NOT_READY')
 return dict(P1='NOMINAL_PDF_ENTITY_ONLY',P2='PRINTED_IDENTITY_UNVERIFIED',P3='DOCUMENT_METHOD_AND_NATIVE_NOT_READY',reason='NOMINAL_ENVELOPE_NO_EXTERNAL_SIZE_OR_HASH_OR_IDENTITY_ORACLE',bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),md5=hashlib.md5(b).hexdigest(),document_or_method_or_native_admitted=False,PDF_parsed=False,version_pin_request_not_printed_identity_proof=True)
