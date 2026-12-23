from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old=read('data/metadata/E1003_code_freeze.json');names=['E1003_io.py','E1003_request.py','E1003_source_controller.py','E1003_driver.py','E1003_worker.py','authorize_E1003_call.py','issue_E1003_launch_permit.py','prepare_E1003_reading.py','record_E1003_reading.py'];bindings={};changes={}
for name in names:
 source='tools/'+name;assert sha(source)==old['bindings'][source];text=(R/source).read_text().replace('E1003','E1004');edits=[]
 if name=='E1003_io.py':text=text.replace("len(done['packets'])==2","len(done['packets'])==1",1).replace('two_predetermined_slots_ended','one_predetermined_slot_ended');edits.append('source receipt count and singleton completion field')
 if name=='E1003_request.py':text=text.replace('for slot in range(2):','for slot in range(1):',1).replace('two_predetermined_slots_ended','one_predetermined_slot_ended').replace('two exact metadata source attempts','one exact pinned-commit source attempt');edits.append('single source slot and singleton completion field')
 if name=='E1003_worker.py':text=text.replace('for i in range(2)]','for i in range(1)]',1);edits.append('actual singleton packet config')
 if name=='authorize_E1003_call.py':text=text.replace('two_predetermined_slots_only','one_predetermined_slot_only').replace('exclusive two-slot','exclusive one-slot');edits.append('singleton intent label')
 ast.parse(text);target='tools/'+name.replace('E1003','E1004');(R/target).open('x',encoding='utf8',newline='\n').write(text);bindings[source]=sha(source);changes[target]=edits or['namespace only']
for role,marker in [('A','def short('),('B','def text(')]:
 source='tools/E1003_metadata_'+role+'.py';assert sha(source)==old['bindings'][source];text=(R/source).read_text().split(marker,1)[0].replace('E1003','E1004');ast.parse(text);target='tools/E1004_packet_'+role+'.py';(R/target).open('x',encoding='utf8',newline='\n').write(text);bindings[source]=sha(source);changes[target]=['existing independent packet loader with namespace only; repository/ref interpreters excluded']
def node(text,name):return next(n for n in ast.parse(text).body if getattr(n,'name',None)==name)
old_request=(R/'tools/E1003_request.py').read_text();new_request=(R/'tools/E1004_request.py').read_text().replace('E1004','E1003')
for name in ['NoRedirect','acquire_one']:assert ast.dump(node(old_request,name))==ast.dump(node(new_request,name))
for role in ['A','B']:
 old_text=(R/('tools/E1003_metadata_'+role+'.py')).read_text();new_text=(R/('tools/E1004_packet_'+role+'.py')).read_text().replace('E1004','E1003');assert ast.dump(node(old_text,'packet'))==ast.dump(node(new_text,'packet'))
write('data/metadata/E1004_framework_preparation.json',dict(utc=now(),before_actual_request=True,old_frozen_component_bindings=bindings,new_context_changes=changes,NoRedirect_and_bounded_acquire_one_AST_unchanged_after_namespace=True,independent_packet_loader_AST_unchanged_after_namespace=True,old_qualification_reused_not_independent_source_claim=True))
print('E1004 singleton context prepared from frozen components; unchanged bounded request/packet AST verified.')
