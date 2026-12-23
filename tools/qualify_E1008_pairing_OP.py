from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1008_io as io
from tools.E1008_metadata_A import project as A
from tools.E1008_metadata_B import project as B
from tools.E1008_owned_inputs import rows,member,bind
root=io.BASE+'/qualification/pairing';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def check(name,records=None,primary=True,secondary=False,expected_pairs=None):
 ds,counts=bind(root+'/'+name,records);a,ar=A(ds['A'],counts);b,br=B(ds['B'],counts);assert a==b and ar==br and a['prediction_pass']is primary and a['secondary_prediction_pass']is secondary,name
 if expected_pairs is not None:assert a['one_to_one_pairs']==expected_pairs
 cases.append(name);return a,ar
check('positive',expected_pairs=1);check('empty',[],False,False,0)
r=rows();r.pop();check('missing',r,False,False,0)
r=rows();r.insert(1,dict(slot=0,member=member(r[0]['member']['name'],1)));check('duplicate',r,False,False,0)
keys=[('Alphabet%02d'%n,'character01','sample%02d'%i)for n in range(30)for i in range(20)];check('declared30x20',rows(keys),True,True,600)
check('unequal_groups',rows(keys+[('Alphabet00','character02','sample00')]),True,False,601)
check('Unicode_distinct',rows([('é','character01','s'),('e\u0301','character01','s')]),True,False,2)
r=rows([('é','character01','s')]);r[1]['member']=member('strokes_background/e\u0301/character01/s.txt',0);check('Unicode_no_normalization',r,False,False,0)
r=rows();r[0]['member']=member('Images_background/OwnedAlphabet/character01/sample01.png',0);check('root_case_not_repaired',r,False,False,0)
for name,source,kwargs in [('wrong_extension','images_background/OwnedAlphabet/character01/sample01.PNG',{}),('wrong_depth','images_background/OwnedAlphabet/sample01.png',{}),('empty_stem','images_background/OwnedAlphabet/character01/.png',{}),('unsafe','images_background/../character01/sample01.png',{}),('symlink','images_background/OwnedAlphabet/character01/sample01.png',dict(mode=0o120777)),('special','images_background/OwnedAlphabet/character01/sample01.png',dict(mode=0o010644)),('method','images_background/OwnedAlphabet/character01/sample01.png',dict(method=99)),('Unicode_extra','images_background/OwnedAlphabet/character01/sample01.png',dict(unicode_extra=True))]:
 r=rows();r[0]['member']=member(source,0,**kwargs);check(name,r,False,False,0)
r=rows();r.insert(1,dict(slot=0,member=member('images_background/OwnedAlphabet/',1,mode=0o040755)));r.insert(2,dict(slot=0,member=member('images_background/NOTICE',2)));a,_=check('auxiliary_retained',r,True,False,1);assert a['classification_counts_by_slot'][0]==dict(candidate=1,directory=1,other=1)
paths=['tools/E1008_input_A.py','tools/E1008_input_B.py','tools/E1008_pairing_A.py','tools/E1008_pairing_B.py','tools/E1008_metadata_A.py','tools/E1008_metadata_B.py','tools/E1008_owned_inputs.py','tools/qualify_E1008_pairing_OP.py']
io.write(io.BASE+'/pairing_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,source_names_and_roles_not_read=True,bindings={p:io.sha(p)for p in paths}));print('E1008 independent cached frame/classification/pair/group checks PASS',len(cases))
