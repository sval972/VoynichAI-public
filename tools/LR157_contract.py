import hashlib
from tools.E781_contract import strict_json
from tools.E844_io import scalar
PIN='ce901ab3c6a913f9e9ef94ce6d27761069f4f01c';NAMES=['README.md','open_clip_config.json'];URLS=['https://huggingface.co/imageomics/bioclip/raw/'+PIN+'/'+n for n in NAMES];CAPS=[65536,16384]
HEADERS={'User-Agent':'VoynichAI bounded pinned model card and configuration research','Accept':'text/plain,application/json','Accept-Encoding':'identity'}
def plan(v):
 expected=dict(URLs=URLS,max_GETs=2,per_entity_caps=CAPS,total_entity_cap=81920,no_redirect_retry_or_substitution=True,second_request_requires_first_document=True)
 if v!=expected or type(v['max_GETs'])is not int or type(v['total_entity_cap'])is not int or any(type(c)is not int for c in v['per_entity_caps']) or v['no_redirect_retry_or_substitution']is not True or v['second_request_requires_first_document']is not True:raise ValueError('exact two document plan')
 return True
def entity_ready(r,b,index):
 if type(index)is not int or index not in [0,1] or type(r)is not dict or type(b)is not bytes or len(b)>CAPS[index]:return False
 if type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[index] or r.get('resolved_url')!=URLS[index] or r.get('content_type') not in ['text/plain','text/markdown','application/json','application/octet-stream'] or r.get('error')is not None:return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def inspect(b,index):
 s=scalar(b.decode('utf8',errors='strict'))
 if s.lstrip('\ufeff \t\r\n').casefold().startswith(('<!doctype html','<html')):raise ValueError('HTML prefix')
 if any(ord(c)<32 and c not in '\n\r\t' or 127<=ord(c)<=159 or ord(c) in [0x202a,0x202b,0x202c,0x202d,0x202e,0x2066,0x2067,0x2068,0x2069] for c in s):raise ValueError('display controls')
 config=scalar(strict_json(b)) if index==1 else None
 if index==1 and type(config)is not dict:raise ValueError('config object')
 return dict(name=NAMES[index],pin=PIN,bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),scalars=len(s),config_object=config)
def analyze(r,b,index):
 if not entity_ready(r,b,index):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:meta=inspect(b,index)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='DOCUMENT_NOT_READY',projection=None)
 return dict(ready=True,reason='PINNED_DOCUMENT_BYTES_ONLY',projection=meta)
