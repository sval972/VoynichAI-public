from pathlib import Path
import gzip,hashlib,itertools
from tools.E959_certificate import check,require
from tools.E959_bounds_B import cases,valid
from tools import E959_io as io

def audit(spec,a,b):
 for value in [a,b]:require(io.sha(value['rows_path'])==value['compressed_SHA256'],'gzip hash')
 require(a['questions']==b['questions']and a['logical_SHA256']==b['logical_SHA256']and a['logical_bytes']==b['logical_bytes']and a['status_counts']==b['status_counts']and a['robust_sign_counts']==b['robust_sign_counts'],'summary agreement');count=visits=rawbytes=0;digests=[hashlib.sha256(),hashlib.sha256()];states={};signs={}
 with gzip.open(io.local(a['rows_path']),'rb')as x,gzip.open(io.local(b['rows_path']),'rb')as y:
  for c,left,right in itertools.zip_longest(cases(spec),x,y):
   require(c is not None and left is not None and right is not None,'complete stream');require(len(left)<=16384 and left==right,'row agreement/cap');row=io.decode(left);require(set(row)=={'case_id','input','output'}and type(row['case_id'])is int and row['case_id']==count and row['input']==c,'case binding');valid(row['input']);check(c,row['output']);digests[0].update(left);digests[1].update(right);rawbytes+=len(left);count+=1;visits+=1<<(len(c['scores'])-1);v=row['output'];states[v['status']]=states.get(v['status'],0)+1;k=str(v['robust_sign']);signs[k]=signs.get(k,0)+1
 require(count==a['questions']==b['questions']and rawbytes==a['logical_bytes']and visits==b['reference_mask_visits']and a['reference_mask_visits']is None and digests[0].hexdigest()==digests[1].hexdigest()==a['logical_SHA256']and states==a['status_counts']and signs==a['robust_sign_counts'],'final coverage/hash')
 return dict(questions=count,reference_mask_visits=visits,logical_stream_SHA256=digests[0].hexdigest(),status_counts=states,robust_sign_counts=signs,all_DP_and_enumeration_rows_exactly_agree=True,all_attaining_certificates_verified=True,prediction_pass=count==spec['expected_questions']and visits==spec['expected_reference_mask_visits'],source_free=True,physical_bounds_and_native_hypothesis_NOT_ESTABLISHED=True)
