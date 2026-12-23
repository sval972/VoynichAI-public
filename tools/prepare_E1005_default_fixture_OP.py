from pathlib import Path
import sys,os,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E1005_owned_trees import Oracle,inventory
q=io.read(io.BASE+'/git_object_qualification.json');assert q['status']=='PASS'
class OwnedReuse(Oracle):
 def __init__(self):
  self.root=io.local(q['oracle_repo']);self.config=io.local(q['oracle_empty_config']);self.git=q['Git_executable'];self.calls=[];assert self.root.is_dir()and self.config.read_bytes()==b''and hashlib.sha256(Path(self.git).read_bytes()).hexdigest()==q['Git_executable_SHA256']
  self.env={k:os.environ[k]for k in ['PATH','SystemRoot','WINDIR']if k in os.environ};self.env.update(TEMP=str(io.local('tmp')),TMP=str(io.local('tmp')),GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=str(self.config),GIT_DIR=str(self.root),GIT_OBJECT_DIRECTORY=str(self.root/'objects'))
oracle=OwnedReuse();value=inventory(oracle,{'python/images_background.zip':('100644',b'owned not an archive'),'python/strokes_background.zip':('100644',b'owned not stroke data'),'README.md':('100644',b'owned unselected')},seed=1005);io.write(io.BASE+'/qualification/default_tree.json',value);io.write(io.BASE+'/qualification/default_tree_oracle.json',dict(utc=io.now(),Git_calls=oracle.calls,owned_fake_blob_IDs_only=True,filenames_do_not_imply_file_format=True,no_provider_objects_or_network=True));print('E1005 owned complete fixture built by existing project-local Git oracle; no archive formats asserted.')
