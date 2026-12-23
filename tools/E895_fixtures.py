import copy,os,gzip,hashlib
from tools import E895_io as io
from tools.E893_fixtures import make as origin_make,value as origin_value
from tools.E895_schema import complete,canonical
def make(folder,variant='good'):
 io.local(folder).mkdir();upstream={'primary_failure':'primary_failure','crossworker_scale':'crossworker_scale','nonfinite_payload':'nonfinite_payload','bad_state':'bad_state'}.get(variant,'good');origin=origin_make(folder+'/owned_origin',upstream);origin['reg']['tokenizer_BOS']=49406;origin['reg']['tokenizer_EOS']=49407;origin['reg']['qualification_token_IDs']=[[49406,i+1,49407]+[0]*74 for i in range(4)];original=copy.deepcopy(origin['reg']);del original['tokenizer_BOS'];del original['tokenizer_EOS'];controller=copy.deepcopy(io.read(io.REG));declared=complete(original,controller['declared_additions']);root=folder+'/origin_run';io.local(root).mkdir();sources=[];artifacts={}
 for role in ['producer','reference']:
  value=origin_value(origin,role,folder+'/'+role+'_NOT_REAL_PREFIX',root);doc=dict(mode=role,pid=os.getpid(),parent_pid=os.getppid(),utc=io.now(),value=value);path=folder+'/'+role+'.json';io.write(path,doc);sources.append(dict(label=role,path=path,**io.identity(io.local(path))))
  for r in value['controls']:artifacts[r['PNG_path']]=r['PNG_SHA256']
  for r in value['tensors']+[value['image_embeddings'],value['text_embeddings']]:artifacts[r['path']]=r['SHA256']
 plain=('OWNED_SYNTHETIC_HEADER\n'+''.join('OWNED_A_'+str(i)+' OWNED_B_'+str(i)+'\n'for i in range(48894))).encode('ascii');packed=gzip.compress(plain,mtime=0);bpath=folder+'/OWNED_BPE.gz';io.local(bpath).open('xb').write(packed);config=folder+'/configuration.json';completed=folder+'/completed.json'
 if variant=='bad_schema':declared['tokenizer_BOS']=True
 elif variant=='changed_old_field':declared['primary_margin']=.01
 elif variant not in ['good','primary_failure','crossworker_scale','nonfinite_payload','bad_state','wrong_BPE_identity']:raise ValueError(variant)
 io.write(config,original);io.write(completed,declared);controller.update(sources=sources,artifact_bindings=artifacts,original_configuration_path=config,original_configuration_SHA256=io.sha(config),completed_configuration_path=completed,original_run_root=root,BPE_asset=dict(path=str(io.local(bpath)),bytes=len(packed),SHA256=hashlib.sha256(packed).hexdigest()),BPE_plain_SHA256=hashlib.sha256(plain).hexdigest())
 if variant=='wrong_BPE_identity':controller['BPE_asset']['SHA256']='0'*64
 cm=copy.deepcopy(io.read('data/metadata/E895_configuration_completion.json'));cm.update(original_semantic_SHA256=canonical(original),completed_semantic_SHA256=canonical(declared),completed_SHA256=io.sha(completed));aux=dict(original_run_provenance_bindings={},inventory_metadata_bindings={},ordered_software_read_roots=origin['reg']['ordered_canonical_sites']);return dict(reg=controller,completion=cm,auxiliary=aux,inventory=origin['model']['inventory'],SYNTHETIC_ONLY=True)
