import copy,gzip,json,hashlib
from tools import E991_io as io
from src.corpus.abbreviation_pairs import public_row

def record(chunks=None,spans=None,ident='owned_0',excluded=False):
 chunks=['p','q']if chunks is None else chunks;spans=[['x','xy']]if spans is None else spans
 r=dict(record_id=ident,source_path='/owned/word',byte_start=10,byte_end=900,page_event_path='/owned/page',line_event_path='/owned/line',physical_label='OWNED',source_flags=[],status='excluded'if excluded else'accepted',reason='owned_exclusion'if excluded else None)
 if excluded:return r
 pairs=[{role:dict(text=value,source_path='/owned/'+role,byte_start=20,byte_end=30)for role,value in zip(['facs','dipl'],pair)}for pair in spans]
 def rebuild(side):return ''.join(chunks[i]+pair[side]for i,pair in enumerate(spans))+chunks[-1]
 a,b=rebuild(0),rebuild(1);r.update(facs=a,dipl=b,outside_chunks=chunks,spans=pairs)
 r['class']='unchanged'if not spans else'marked_unchanged'if a==b else'marked_changed';return r

def rows_for(kind):
 positive=record();negative=record(['','b','',''],[['a','ab'],['bc','c'],['x','y']]);censor=record(['',''],[['a'*1000,'b'*1000]])
 if kind=='negative':return[negative]
 if kind=='censored':return[censor]
 if kind=='mixed':return[negative,record(['',''],[['a'*1000,'b'*1000]],'owned_1')]
 if kind=='nonpass':return[record(['abc'],[],excluded=False)]
 if kind=='all_classes':return[positive,record(['abc'],[],'owned_1'),record(['',''],[['a','a']],'owned_2'),record(ident='owned_3',excluded=True)]
 return[positive]

def encode(rows,crlf=False):return b''.join((json.dumps(r,ensure_ascii=True,sort_keys=True,separators=(',',':'))+('\r\n'if crlf else'\n')).encode()for r in rows)

def problem(folder,kind='positive',records=None):
 io.local(folder).mkdir(parents=True,exist_ok=False);rows=rows_for(kind)if records is None else records
 public=[public_row(r)for r in rows];sources=[]
 for name,items in [('private',rows),('public',public)]:
  path=folder+'/'+name+'.jsonl.gz';raw=gzip.compress(encode(items),mtime=0);io.local(path).open('xb').write(raw);sources.append(dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 classes={k:sum(r.get('class')==k for r in rows)for k in ['unchanged','marked_changed','marked_unchanged']};accepted=sum(classes.values())
 spec=dict(version='E991_EDITORIAL_ALIGNMENT_CONTROL_V1',sources=sources,expected_records=len(rows),expected_accepted=accepted,expected_excluded=len(rows)-accepted,expected_classes=classes,expected_spans=sum(len(r.get('spans',[]))for r in rows),original_XML_bytes=1000,decoded_stream_cap=256*2**20,JSONL_line_cap=2**20,record_cap=100000,DP_cell_cap=1000000,universal_D_cap=4096,ledger_cap=96*2**20,projection_scalar_cap=4096,no_source_text_or_coordinate_human_view_or_request=True)
 if kind=='refusal':spec['sources'][0]['sha256']='0'*64
 return spec

def rewrite(s,index,raw):
 v=s['sources'][index];io.local(v['path']).write_bytes(raw);v.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def inputs(folder,kind='positive'):
 s=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,s);io.write(config,dict(version='E991_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest

def fresh(config,stem,good=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E991.py','--owned',config]+([fault]if fault else[])
 t=io.owned(cmd,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
