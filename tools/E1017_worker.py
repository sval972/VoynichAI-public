from pathlib import Path
import sys,os,time,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1017_io as io
from tools.E991_ledger_io import Writer
def actual_config():
 s=io.read(io.SPEC);return dict(inputs=s['inputs'],pair_count=52,group_count=26,dimensions=[105,105])
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==actual_config()
 assert c['pair_count']==2*c['group_count'] and 1<=c['group_count']<=26;fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 parse=import_module('tools.E1011_parser_'+role).parse;decode=import_module('tools.E1012_decode_'+role).decode;calculate=import_module('tools.E1017_fixed_'+role).calculate;stem=dest[:-5];assets=stem+'_assets';io.local(assets).mkdir();ledgers={};writers={};private=[];projection=None;status='COMPLETE';error=None
 def start(name,cap):
  path=stem+'_'+name+'.jsonl.gz';w=Writer(io.local(path),cap);writers[name]=w;return w
 def finish(name):
  receipt=stem+'_'+name+'_receipt.json';io.write(receipt,writers[name].receipt());ledgers[name]=dict(path=stem+'_'+name+'.jsonl.gz',receipt=receipt)
 try:
  members=c['inputs'][role]['members'];assert [(e['ordinal'],e['slot']) for e in members]==[(i,s) for i in range(c['pair_count']) for s in [0,1]]
  if owned:assert all(io.local(e['path']).is_relative_to(io.local(io.BASE+'/qualification')) for e in members)
  docs=start('documents',8*2**20);pixels=start('pixels',2**20);trajectories=[];images=[];doc_flags=[];pixel_flags=[];sample_total=0
  for ordinal in range(c['pair_count']):
   image_source,doc_source=members[ordinal*2:ordinal*2+2]
   for e in [image_source,doc_source]:assert type(e['bytes'])is int and io.local(e['path']).stat().st_size==e['bytes']<=65536 and io.sha(e['path'])==e['SHA256']
   parsed=parse(io.local(doc_source['path']).read_bytes());docs.add(dict(ordinal=ordinal,source_SHA256=doc_source['SHA256'],source_bytes=doc_source['bytes'],parse=parsed));doc_flags.append(parsed['grammar']);trajectories.append([line['values'][:2] for line in parsed['lines'] if line['kind']=='ROW'] if parsed['grammar'] is True else None)
   image=decode(io.local(image_source['path']).read_bytes(),tuple(c['dimensions']));pixel_flags.append(image['condition']);row=dict(ordinal=ordinal,source_SHA256=image_source['SHA256'],source_bytes=image_source['bytes'],condition=image['condition'],width=None,height=None,zeros=None,ones=None,plane_bytes=None,plane_SHA256=None);detail=dict(ordinal=ordinal,error=image['error'])
   if image['condition'] is True:
    plane=image['plane'];sample_total+=len(plane)
    if sample_total>2**20:raise io.Unsupported('sample_total_cap')
    for suffix in ['plane','packed','filters']:
     path=assets+'/'+str(ordinal).zfill(3)+'_'+suffix+'.bin';io.local(path).open('xb').write(image[suffix]);detail[suffix]=dict(path=path,bytes=len(image[suffix]),SHA256=io.sha(path))
    row.update(width=image['width'],height=image['height'],zeros=plane.count(0),ones=plane.count(1),plane_bytes=len(plane),plane_SHA256=hashlib.sha256(plane).hexdigest());images.append((image['width'],image['height'],plane))
   else:images.append(None)
   pixels.add(row);private.append(detail)
   for e in [image_source,doc_source]:assert io.sha(e['path'])==e['SHA256']
  finish('documents');finish('pixels');ready=all(v is True for v in doc_flags+pixel_flags);mapping='NOT_ELIGIBLE_FORMAT';mapping_error=None
  projection=dict(primary=None,secondary=None,pairs=c['pair_count'],groups=c['group_count'],pixel_ready=sum(v is True for v in pixel_flags),pixel_failed=sum(v is False for v in pixel_flags),pixel_unknown=sum(v is None for v in pixel_flags),grammar_ready=sum(v is True for v in doc_flags),grammar_failed=sum(v is False for v in doc_flags),grammar_unknown=sum(v is None for v in doc_flags),all_formats_ready=ready,mapping_status=mapping,mapping_error=None,positive_margins=None,nonpositive_margins=None,positive_recorded=None,nonpositive_recorded=None,minimum_margin=None,minimum_recorded=None,score_cells=None)
  if ready:
   try:result=calculate(trajectories,images)
   except io.Unsupported as e:mapping='UNSUPPORTED';mapping_error=str(e)
   else:
    score=start('scores',8*2**20);groups=start('groups',131072)
    for row in result['cells']:score.add(row)
    for row in result['groups']:groups.add(row)
    finish('scores');finish('groups');mapping='READY';projection.update({k:result[k] for k in ['primary','secondary','positive_margins','nonpositive_margins','positive_recorded','nonpositive_recorded','minimum_margin','minimum_recorded']});projection['score_cells']=len(result['cells'])
  projection.update(mapping_status=mapping,mapping_error=mapping_error)
 except (AssertionError,ValueError,OSError,EOFError,KeyError,TypeError,io.Unsupported) as e:
  status='CONTRACT_REFUSAL';projection=None;error=type(e).__name__
 finally:
  for name,w in writers.items():
   if name not in ledgers:io.write(stem+'_'+name+'_partial_receipt.json',dict(logical_scope_complete=False,retained_complete_row_prefix=w.receipt()))
 if fault=='disagreement' and projection is not None:projection['secondary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledgers=ledgers,assets=assets,private_images=private,private_error=error,no_human_source_views=True,fixed_orientation=4,fixed_sample_value=0));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
