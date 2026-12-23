from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old=read('data/metadata/E1004_code_freeze.json');bindings={}
names=['E1004_io.py','E1004_request.py','E1004_source_controller.py','E1004_driver.py','E1004_worker.py','authorize_E1004_call.py','issue_E1004_launch_permit.py','prepare_E1004_reading.py','record_E1004_reading.py','check_E1004_release_lint_OP.py','check_E1004_completion_lint_OP.py']
for name in names:
 source='tools/'+name;assert sha(source)==old['bindings'][source];text=(R/source).read_text().replace('E1004','E1005')
 if name=='E1004_request.py':text=text.replace('commit-metadata endpoint','tree-metadata endpoint').replace('pinned-commit source attempt','pinned-tree source attempt')
 ast.parse(text);(R/'tools'/name.replace('E1004','E1005')).open('x',encoding='utf8',newline='\n').write(text);bindings[source]=sha(source)
for role in ['A','B']:
 source='tools/E1004_packet_'+role+'.py';assert sha(source)==old['bindings'][source];text=(R/source).read_text().replace('E1004','E1005');ast.parse(text);(R/'tools'/('E1005_packet_'+role+'.py')).open('x',encoding='utf8',newline='\n').write(text);bindings[source]=sha(source)
 source='tools/E977_tree_'+role+'.py';text=(R/source).read_text().split('def inspect_packet(',1)[0].replace('https://api.github.com/repos/danielgaskell/voynich/git/','https://api.github.com/repos/brendenlake/omniglot/git/')
 if role=='A':text=text.replace('human_nodes=rows[:80],','all_nodes=rows,human_nodes=rows[:80],',1)
 else:text=text.replace('human_nodes=nodes[0:80],','all_nodes=nodes,human_nodes=nodes[0:80],',1)
 ast.parse(text);(R/'tools'/('E1005_tree_frame_'+role+'.py')).open('x',encoding='utf8',newline='\n').write(text);bindings[source]=sha(source)
def function(text,name):return next(n for n in ast.parse(text).body if getattr(n,'name',None)==name)
for name in ['NoRedirect','acquire_one']:
 a=(R/'tools/E1004_request.py').read_text();b=(R/'tools/E1005_request.py').read_text().replace('E1005','E1004');assert ast.dump(function(a,name))==ast.dump(function(b,name))
for role in ['A','B']:
 a=(R/('tools/E1004_packet_'+role+'.py')).read_text();b=(R/('tools/E1005_packet_'+role+'.py')).read_text().replace('E1005','E1004');assert ast.dump(function(a,'packet'))==ast.dump(function(b,'packet'))
 a=function((R/('tools/E977_tree_'+role+'.py')).read_text(),'normalize');b=function((R/('tools/E1005_tree_frame_'+role+'.py')).read_text(),'normalize');assert [ast.dump(n)for n in a.body[:-1]]==[ast.dump(n)for n in b.body[:-1]]
write('data/metadata/E1005_framework_preparation.json',dict(utc=now(),before_actual_request=True,old_component_bindings=bindings,bounded_request_and_packet_AST_namespace_only=True,tree_frame_validation_AST_before_return_unchanged=True,tree_frame_return_adds_full_private_nodes_not_human_view=True,old_process_primitive_reuse_not_independent_source=True));print('E1005 fixed single-slot source/packet context prepared; existing independent tree-frame validation retained.')
