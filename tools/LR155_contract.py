import base64,hashlib,re
from tools.E781_contract import strict_json
from tools.E844_io import scalar
PIN='fe4bd610759e03a4235dd5ff4651e5c6ed37f41a'
URLS=['https://api.github.com/repos/Imageomics/bioclip/'+x+'?ref='+PIN for x in ['readme','license']]
CAP=524288
HEADERS={'User-Agent':'VoynichAI bounded pinned model documentation research','Accept':'application/json','Accept-Encoding':'identity'}

def plan(v):
 expected=dict(URLs=URLS,max_GETs=2,per_entity_cap=CAP,total_entity_cap=2*CAP,no_redirect_retry_or_substitution=True,second_request_requires_first_identity=True)
 if v!=expected or any(type(v[k])is not int for k in ['max_GETs','per_entity_cap','total_entity_cap']) or v['no_redirect_retry_or_substitution'] is not True or v['second_request_requires_first_identity'] is not True:raise ValueError('exact pinned plan')
 return True

def entity_ready(r,b,index):
 if type(index)is not int or index not in [0,1] or type(r)is not dict or type(b)is not bytes or len(b)>CAP:return False
 if type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[index] or r.get('resolved_url')!=URLS[index] or r.get('content_type') not in ['application/json','application/vnd.github+json'] or r.get('error') is not None:return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)

def unpack(b,index):
 v=scalar(strict_json(b));name=v.get('name') if type(v)is dict else None
 if type(name)is not str or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',name) or name in ['.','..']:raise ValueError('safe basename')
 if index==0 and not re.fullmatch('README(?:\\.[A-Za-z0-9_-]+)?',name,re.I):raise ValueError('README identity')
 if v.get('type')!='file' or v.get('path')!=name or v.get('encoding')!='base64' or type(v.get('size'))is not int or not 0<=v['size']<=65536:raise ValueError('file fields')
 oid=v.get('sha')
 if type(oid)is not str or not re.fullmatch('[0-9a-f]{40}',oid):raise ValueError('blob oid')
 if v.get('html_url')!='https://github.com/Imageomics/bioclip/blob/'+PIN+'/'+name or v.get('git_url')!='https://api.github.com/repos/Imageomics/bioclip/git/blobs/'+oid:raise ValueError('pinned links')
 if type(v.get('content'))is not str:raise ValueError('base64 field')
 body=base64.b64decode(v['content'].replace('\r','').replace('\n',''),validate=True)
 if len(body)!=v['size'] or hashlib.sha1(b'blob '+str(len(body)).encode('ascii')+b'\0'+body).hexdigest()!=oid:raise ValueError('size or blob hash')
 scalar(body.decode('utf8',errors='strict'))
 return dict(name=name,bytes=len(body),git_blob_OID=oid,SHA256=hashlib.sha256(body).hexdigest(),pin=PIN),body

def analyze(r,b,index):
 if not entity_ready(r,b,index):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None),None
 try:meta,body=unpack(b,index)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='PINNED_FILE_NOT_READY',projection=None),None
 return dict(ready=True,reason='PINNED_DOCUMENT_BYTES_ONLY',projection=meta),body
