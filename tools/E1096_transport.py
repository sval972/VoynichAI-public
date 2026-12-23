"""Registered one-GET metadata transport; unchanged OP004/OP005 retention primitives."""
import re,time,urllib.request,urllib.error,http.client
from src.corpus.http_entity_retention import EntityRead1,exception_graph
from src.corpus.retained_transfer import retain_stream

class NoFollow(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None

def headers_ok(pairs,spec):
    d={}
    for k,v in pairs:
        if type(k)is not str or type(v)is not str:return False,None
        d.setdefault(k.lower(),[]).append(v)
    for key in ['content-type','content-length','content-encoding','transfer-encoding']:
        if len(d.get(key,[]))>1:return False,None
    if 'content-type'not in d:return False,None
    # Intentionally bounded MIME profile, not a general MIME repair/parser.
    value=d['content-type'][0]
    match=re.fullmatch(r'[ \t]*(text/html)[ \t]*(?:;[ \t]*charset[ \t]*=[ \t]*(?:"([A-Za-z0-9._-]{1,64})"|([A-Za-z0-9._-]{1,64}))[ \t]*)?',value,re.I|re.ASCII)
    if not match or match[1].lower()not in spec['accepted_MIME']:return False,None
    if 'content-encoding'in d and d['content-encoding'][0].strip().lower()!='identity':return False,None
    if 'transfer-encoding'in d:
        if 'content-length'in d or d['transfer-encoding'][0].strip().lower()!='chunked':return False,None
    length=None
    if 'content-length'in d:
        v=d['content-length'][0].strip()
        if not re.fullmatch('[0-9]{1,20}',v,re.ASCII):return False,None
        length=int(v)
        if length>spec['body_cap']:return False,None
    return True,length

def pre_http_graph(error):
    """Private diagnostics also traverse urllib.reason; never append fragments to payload."""
    queue=[error];ids={id(error):0};nodes=[]
    for current in queue:
        links={}
        for name in ['__cause__','__context__','reason']:
            other=getattr(current,name,None)
            if isinstance(other,BaseException):
                if id(other)not in ids:ids[id(other)]=len(queue);queue.append(other)
                links[name]=ids[id(other)]
            else:links[name]=None
        nodes.append(dict(index=ids[id(current)],module=type(current).__module__,type=type(current).__name__,message=str(current),errno=getattr(current,'errno',None),winerror=getattr(current,'winerror',None),reason_repr=repr(getattr(current,'reason',None)),links=links))
    return dict(root=0,nodes=nodes)

class DeadlineReader:
    def __init__(self,reader,seconds,clock=time.monotonic):
        self.reader=reader;self.seconds=seconds;self.clock=clock;self.start=clock();self.calls=0;self.bytes=0;self.late=False
    def read(self,n):
        if self.clock()-self.start>=self.seconds:raise TimeoutError('Registered body budget reached before next read')
        self.calls+=1
        block=self.reader.read(n)
        if isinstance(block,bytes):self.bytes+=len(block)
        if self.clock()-self.start>=self.seconds:self.late=True
        # A returned late chunk must reach retain_stream before a later refusal.
        return block

def retain_response(response,destination,spec,length,clock=time.monotonic):
    reader=EntityRead1(response)
    timed=DeadlineReader(reader,spec['total_body_budget_seconds'],clock)
    result=retain_stream(timed,destination,spec['body_cap']+1,spec['chunk_size'],length)
    result.update(read_api='HTTPResponse.read1',explicit_read_calls=timed.calls,observed_returned_bytes=timed.bytes,body_elapsed_seconds=clock()-timed.start,late_returned_chunk_or_EOF=timed.late,normalized_incomplete_reads=reader.normalized_incomplete_reads,error_graphs=reader.graphs,unclassified_error_fragments_appended_to_entity=False,strict_wire_framing_validation_claimed=False)
    if result['retained_bytes']>spec['body_cap']:status='OVER_CAP'
    elif timed.late or result['body_elapsed_seconds']>=spec['total_body_budget_seconds']:status='DEADLINE'
    elif result['complete']and not reader.graphs:status='COMPLETE'
    else:status='RETAINED_NOT_ADMITTED'
    result['body_status']=status
    return result

def acquire(spec,destination,opener=None,clock=time.monotonic):
    # Caller creates/validates all exclusive project paths BEFORE this single open.
    opener=opener or urllib.request.build_opener(NoFollow())
    req=urllib.request.Request(spec['url'],headers={'Accept':spec['Accept'],'Accept-Encoding':spec['Accept_Encoding'],'User-Agent':spec['User_Agent']},method='GET')
    meta=dict(logical_open_calls=1,explicit_read_calls=0,requested_url=spec['url'],reported_url=None,status=None,header_pairs=[],body_status='NOT_READ',entity=None,private_transport_graph=None,wire_and_backend_operations='NOT_TRACED')
    response=None
    try:
        try:response=opener.open(req,timeout=spec['socket_seconds'])
        except urllib.error.HTTPError as error:response=error
    except Exception as error:
        meta.update(body_status='TRANSPORT_ERROR',private_transport_graph=pre_http_graph(error));return meta
    try:
        meta.update(status=response.code,reported_url=response.geturl(),header_pairs=list(response.headers.items()))
        ok,length=headers_ok(meta['header_pairs'],spec)
        if meta['status']!=200 or meta['reported_url']!=spec['url']or not ok:
            meta['body_status']='HEADER_OR_STATUS_REFUSAL';return meta
        # Refuse unknown response class before a body file/read; disk errors propagate.
        try:EntityRead1(response)
        except TypeError:
            meta['body_status']='UNQUALIFIED_READER_REFUSAL';return meta
        result=retain_response(response,destination,spec,length,clock)
        meta.update(body_status=result['body_status'],explicit_read_calls=result['explicit_read_calls'],entity=result)
        return meta
    finally:response.close()
