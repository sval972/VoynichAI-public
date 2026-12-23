from pathlib import Path
import sys,copy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E825_io as io
from tools.E825_reference import check,tree
source,out,report=sys.argv[1:];b=io.read(source);v=io.read(out);assert check(v,b) and tree(v['source_graph']) and tree(v['root_star_alternative'])
assert (v['assignment_count'],v['valid_tree_count'],v['invalid_graph_count'],v['source_matching_count'])==(27,16,11,1) and len(v['parent_mismatches'])==2
mutations=[]
for name in ['reparent-m','wrong-slot','missing-edge','changed-label','wrong-local-carrier','false-tree-count','false-erasure-claim','false-star-match']:
 x=copy.deepcopy(v)
 if name=='reparent-m':x['source_graph']['edges'][1]['parent']=0
 elif name=='wrong-slot':x['source_graph']['edges'][0]['slot']='A'
 elif name=='missing-edge':x['source_graph']['edges'].pop()
 elif name=='changed-label':x['source_graph']['nodes'][1]['source_label']='R'
 elif name=='wrong-local-carrier':x['source_graph']['nodes'][1]['is_local_carrier']=False
 elif name=='false-tree-count':x['valid_tree_count']=27
 elif name=='false-erasure-claim':x['parent_erasure_equal']=False
 else:x['parent_mismatches']=[]
 assert not check(x,b);mutations.append(name)
io.write(report,dict(utc=io.now(),PASS=True,assignments=27,valid_trees=16,invalid_graphs=11,matching_supplied_chain=1,root_star_parent_mismatches=2,erased_parent_order_equal=True,mutations_rejected=mutations,one_supplied_source_graph_not_general_decoder=True));print('Separate graph certificate agrees; eight mutations rejected.')
