from pathlib import Path
import sys,json,copy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E821_io as io
from tools.E821_reference import check
b,out,report=sys.argv[1:];bundle=io.read(b);v=io.read(out);assert check(v,bundle)
unknown=[x for x in v['inverse'] if x['request']['class']=='UNKNOWN'];amb=[x for x in unknown if x['status']=='AMBIGUOUS']
assert len(v['forward'])==12 and len(v['inverse'])==27 and len(amb)==2
assert [x['candidates'] for x in amb]==[['A','E'],['O','u']]
rejections=[]
for row in amb:
 for mutate in ['lost-candidate','false-unique']:
  x=copy.deepcopy(v);n=v['inverse'].index(row)
  if mutate=='lost-candidate':x['inverse'][n]['candidates']=row['candidates'][:1]
  else:x['inverse'][n]['status']='UNIQUE'
  assert not check(x,bundle);rejections.append(dict(location=row['request']['location'],mutation=mutate))
io.write(report,dict(utc=io.now(),PASS=True,forward=12,inverse=27,unknown_class_ambiguous_sites=2,occupied_unknown_sites=sum(x['status']!='NO_SUPPORTED_PLACE' for x in unknown),ambiguous_original_cases=sum(any(x['request']['location']==f['location'] for x in amb) for f in v['forward']),mutations_rejected=rejections,source_semantics_single_observer=True))
print('Separate reference agrees; ambiguity retained.')
