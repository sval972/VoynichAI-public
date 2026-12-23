from pathlib import Path
import sys,os,subprocess,shutil,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E986_io as io
from tools.E986_qualification_helpers import make_tree,baseline
from tools.E986_tree_A import verify_tree as A
from tools.E986_tree_B import verify_tree as B
root=io.BASE+'/qualification/git_oracle';io.local(root).mkdir(parents=True,exist_ok=False);store=io.local(root+'/store');store.mkdir()
env=dict(os.environ);env.update(GIT_OBJECT_DIRECTORY=str(store),GIT_NO_LAZY_FETCH='1',GIT_NO_REPLACE_OBJECTS='1',PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'));env.pop('GIT_ALTERNATE_OBJECT_DIRECTORIES',None)
git=shutil.which('git');assert git and Path(git).is_file();cases=[]
fixtures=[make_tree([]),make_tree([('a.b','100644',b'owned'),('a/child','100755',b'owned'),('empty','040000',None),('é','120000',b'owned-target'),('e\u0301','100644',b'owned unicode'),('module','160000',b'owned-commit')]),make_tree(baseline())]
for fixture_index,tree in enumerate(fixtures):
 rows=tree['tree'];directories=['']+[r['path']for r in rows if r['type']=='tree']
 for folder in sorted(directories,key=lambda s:-len(s.split('/'))if s else 0):
  direct=[r for r in rows if r['path'].rpartition('/')[0]==folder];payload=b''
  # Deliberately reverse incoming order; Git supplies canonical sorting.
  for r in reversed(direct):payload+=(r['mode']+' '+r['type']+' '+r['sha']+'\t'+r['path'].rpartition('/')[2]).encode('utf8')+b'\0'
  stem=root+'/case_'+str(len(cases)).zfill(3);io.local(stem+'_stdin.bin').open('xb').write(payload);command=[git,'mktree','--missing','-z'];process=subprocess.Popen(command,cwd=R,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE);timed=False
  io.write(stem+'_launch.json',dict(utc=io.now(),child_pid=process.pid,parent_pid=os.getpid(),command=command,stdin_path=stem+'_stdin.bin',stdin_SHA256=io.sha(stem+'_stdin.bin'),Git_object_directory=store.relative_to(R).as_posix(),real_repository_objects_refs_index_not_written=True))
  try:stdout,stderr=process.communicate(payload,timeout=10)
  except subprocess.TimeoutExpired:timed=True;process.kill();stdout,stderr=process.communicate()
  finally:
   if process.poll()is None:process.kill();process.wait()
  for label,data in [('stdout',stdout),('stderr',stderr)]:io.local(stem+'_'+label+'.bin').open('xb').write(data)
  terminal=dict(utc=io.now(),child_pid=process.pid,parent_pid=os.getpid(),returncode=process.returncode,timeout=timed,child_ended=process.poll()is not None,stdout_SHA256=io.sha(stem+'_stdout.bin'),stderr_SHA256=io.sha(stem+'_stderr.bin'));io.write(stem+'_terminal.json',terminal)
  assert terminal['child_ended']and not timed and process.returncode==0
  identifier=stdout.decode('ascii').strip();expected=tree['sha']if folder==''else next(r['sha']for r in rows if r['path']==folder);assert identifier==expected
  cases.append(dict(fixture=fixture_index,directory=folder,Git_tree_SHA1=identifier,terminal=stem+'_terminal.json'))
 assert A(tree,tree['sha'],'https://api.github.com/repos/chirila/Voynich-public')==B(tree,tree['sha'],'https://api.github.com/repos/chirila/Voynich-public')
version=subprocess.run([git,'--version'],cwd=R,env=env,capture_output=True,timeout=10,check=True);io.local(root+'/git_version_stdout.bin').open('xb').write(version.stdout);io.local(root+'/git_version_stderr.bin').open('xb').write(version.stderr)
io.write(io.BASE+'/git_fixture_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,Git_executable=git,selected_Git_executable_SHA256=hashlib.sha256(Path(git).read_bytes()).hexdigest(),Git_version_ASCII=version.stdout.decode('ascii'),owned_object_store=store.relative_to(R).as_posix(),not_full_Git_loaded_image_trace=True,installed_Git_matches_both_tree_serializers=True,actual_cached_tree_not_interpreted=True,no_network_blob_commit_or_source_code_body_read=True,real_repository_refs_index_object_store_not_written=True,all_owned_children_ended=True))
print('Installed Git agrees on owned nested/empty/Unicode/mode/sorting tree fixtures; isolated project-local object store only.')
