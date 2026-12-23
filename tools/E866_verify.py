from tools import E866_io as io,E866_reference as q,E866_contract as p
from tools.LR154_verify import process

def check(out):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert end['all_owned_children_ended'] and end['new_requests_archive_parse_install_model_native']==0 and io.sha(start['source'])==start['source_SHA256'] and io.sha(start['receipt'])==start['receipt_SHA256'];v=q.inspect(io.read(start['receipt']),io.local(start['source']).read_bytes(),start['asset']);producer=io.read(out+'/producer.json');assert producer['value']==v and start['utc']<=producer['utc']<=end['utc'];seen=[];complete=True;native=None;last=producer['utc']
 if v['eligible_for_new_native']:
  complete=False
  if io.local(out+'/native_SHA256_launch.json').exists():
   l,s=process(out+'/native_SHA256',[p.CERTUTIL,'-hashfile',str(io.local(start['source'])),'SHA256'],start['parent_pid'],10,last,end['utc']);seen.append('native_SHA256');last=s['utc']
   if s['returncode']==0 and not s['timeout']:
    try:native=q.parse_native(io.local(s['stdout_raw']['path']).read_bytes())
    except ValueError:pass
    else:complete=True
 complete=complete and end['seconds']<=30;assert complete==end['complete'] and seen==end['children'];result=None;edition=None
 if complete:
  result=q.finish(v,native);r=io.read(out+'/result.json');assert r['value']==result and last<=r['utc']<=end['utc'];edition=r['byte_edition']
  if result['retained_bytes_verified']:assert edition==(out+'/wcwidth-0.2.13-py2.py3-none-any.whl' if io.synthetic(out) else io.RAW+'/wcwidth-0.2.13-py2.py3-none-any.whl') and io.local(edition).read_bytes()==io.local(start['source']).read_bytes() and io.sha(edition)==start['asset']['expected_SHA256']
  else:assert edition is None
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='RETAINED_BYTES_VERIFIED' if complete and result['retained_bytes_verified'] else 'NOT_READY',P2='ORIGINAL_E865_NEGATIVE_UNCHANGED_CONTENTS_UNREVIEWED',P3='NO_REQUEST_ARCHIVE_PARSE_INSTALL_MODEL_NATIVE',projection=v,result=result,byte_edition=edition,all_owned_children_ended=True)
