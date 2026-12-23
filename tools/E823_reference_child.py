from pathlib import Path
import sys,copy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E823_io as io
from tools.E823_reference import check
source,out,report=sys.argv[1:];o=io.read(source);v=io.read(out);assert check(v,o)
assert len(v['cases'])==4 and not v['cluster_only_function_possible'] and v['constant_scores']==dict(constant_u=2,constant_i=2,any_other_constant=0)
mutations=[]
for name in ['missing-case','changed-vowel','changed-word-case','false-functional','wrong-conflict','wrong-score','boolean-index']:
 x=copy.deepcopy(v)
 if name=='missing-case':x['cases'].pop()
 elif name=='changed-vowel':x['cases'][2]['required_vowel']='u'
 elif name=='changed-word-case':x['cases'][2]['word']='build'
 elif name=='false-functional':x['cluster_only_function_possible']=True
 elif name=='wrong-conflict':x['conflicting_pair']['right_case']=1
 elif name=='wrong-score':x['constant_scores']['constant_u']=4
 else:x['conflicting_pair']['left_case']=False
 assert not check(x,o);mutations.append(name)
io.write(report,dict(utc=io.now(),PASS=True,cases=4,distinct_input_keys=1,required_outputs=['u','i'],fixed_function_possible=False,constant_scores=v['constant_scores'],mutations_rejected=mutations,independent_code_not_independent_paleography=True))
print('Independent finite-relation certificate checked; seven mutations rejected.')
