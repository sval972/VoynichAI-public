from pathlib import Path
import hashlib
from tools import E988_io as io
def problem(folder,kind='positive'):
 io.local(folder).mkdir(parents=True,exist_ok=False);rows=[]
 a,b,D,count=('abc','adc',1,1)if kind=='positive'else('aaaa','aaa',1,2)if kind=='negative'else('a'*10000,'b'*4096+'a'*5904,4096,2)if kind=='censored'else('','',0,1)
 private=folder+'/private';io.local(private).mkdir()
 for index,text in enumerate([a,b]):
  raw=text.encode('utf8');path=folder+'/owned_'+str(index)+'.bin';io.local(path).open('xb').write(raw)
  rows.append(dict(repository_path='Owned/'+str(index),local_path=path,url='https://owned.invalid/'+str(index),bytes=len(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),sha256=hashlib.sha256(raw).hexdigest()))
 if kind=='refusal':rows[0]['sha256']='0'*64
 return dict(version='E988_ALL_OPTIMAL_LITERAL_MATCH_V1',inputs=rows,expected_scalars=[len(a),len(b)],fixed_distance=D,prior_path_count_cap2=count,costs=dict(match=0,substitution=1,deletion=1,insertion=1),orientation='diplomatic_to_normalized',DP_cell_cap=30000000,primary_fraction=[1,2],private_root=private,projection_scalar_cap=4096,no_source_text_display_new_request_or_native_input=True)
def inputs(folder,kind='positive'):
 p=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,p);io.write(config,dict(version='E988_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest
def fresh(config,stem,good=True,fault=''):
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E988.py','--owned',config]+([fault]if fault else[])
 t=io.owned(command,stem,30);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
