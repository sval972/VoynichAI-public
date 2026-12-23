from pathlib import Path
import sys,copy,hashlib
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1017_io as io
from tools.E1017_fixed_A import calculate as A
from tools.E1017_fixed_B import calculate as B
from tools.E1013_model_A import calculate as OLD
from tools.E1013_owned_fixtures import positive
def main():
 q=io.BASE+'/qualification/fixed_v1';io.local(q).mkdir(parents=True,exist_ok=False);ts,ims=positive();ts=[[[x,[-y[0],y[1]]] for x,y in points] for points in ts];a=A(ts,ims);assert a==B(ts,ims) and a['primary'] is True and a['secondary'] is True;old=OLD(ts,ims);table={(r['trajectory'],r['image']):r for r in old['cells'] if r['orientation']==4 and r['value']==0}
 for row in a['cells']:
  ref=table[row['trajectory'],row['image']]
  for k in ['n','hits','k','area','bbox','mapped','score']:assert row[k]==ref[k]
 checks=['fixed4_0_equals_old_frozen_cells','positive']
 wide_ts=[ts[i%8] for i in range(52)];wide_im=[ims[i%8] for i in range(52)];wide=A(wide_ts,wide_im);assert wide==B(wide_ts,wide_im) and wide['primary'] is True and wide['secondary'] is True and len(wide['cells'])==104 and len(wide['groups'])==26;checks.append('full52all26')
 wrong=ims[:];wrong[0],wrong[1]=wrong[1],wrong[0];w=A(ts,wrong);assert w==B(ts,wrong) and w['primary'] is False and F(*w['groups'][0]['margin'])<0;checks.append('swapped_negative')
 tied=ims[:];tied[1]=tied[0];t=A(ts,tied);assert t==B(ts,tied) and t['primary'] is False and t['groups'][0]['margin']==[0,1];checks.append('tie_not_strict_success')
 transformed=[[[[3*x[0]-7*x[1],x[1]],[5*y[0]+11*y[1],y[1]]] for x,y in points] for points in ts];assert A(transformed,ims)==a==B(transformed,ims);checks.append('negative_translation_scale')
 doubled=[[point for point in pts for _ in range(2)] for pts in ts];d=A(doubled,ims);assert d==B(doubled,ims) and d['groups']==a['groups'] and all(row['n']==16 for row in d['cells']);checks.append('duplicate_rows_preserved_count')
 grid=[[[i,4],[j,4]] for j in range(-4,5) for i in range(-4,5)];im=(5,5,bytes(0 if (x+y)%2==0 else 1 for y in range(5) for x in range(5)));r=A([grid]*2,[im]*2);assert r==B([grid]*2,[im]*2)
 for cell in r['cells']:
  expected=[]
  for x,y in grid:
   zx=2*(F(*x)+1);zy=2*(1-F(*y));expected.append([min(range(5),key=lambda p:(abs(p-zx),-p)),min(range(5),key=lambda p:(abs(p-zy),-p))])
  assert cell['mapped']==expected and cell['hits']==sum(im[2][y*5+x]==0 for x,y in expected)
 checks.append('81point_half_tie_nearest_center_oracle')
 for name,pts,images in [('zero_axis',[[[[0,1],[0,1]],[[0,1],[1,1]]]]*2,[im]*2),('empty_zero',[grid]*2,[(5,5,b'\1'*25)]*2),('full_zero',[grid]*2,[(5,5,b'\0'*25)]*2),('point_bound',[grid*51]*2,[im]*2)]:
  for reader in [A,B]:
   try:reader(pts,images);raise RuntimeError('unsupported accepted:'+name)
   except io.Unsupported:pass
  checks.append(name)
 paths=['tools/E1017_io.py','tools/E1017_fixed_A.py','tools/E1017_fixed_B.py','tools/qualify_E1017_fixed.py','tools/E1013_model_A.py','tools/E1013_model_B.py','tools/E1013_owned_fixtures.py'];io.write('data/metadata/E1017_fixed_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,owned_full52_result_SHA256=hashlib.sha256(io.canonical(wide)).hexdigest(),actual_new52_interpretations=0,bindings={p:io.sha(p) for p in paths}));print('E1017 owned exact fixed4/0/old-model/oracle/full52controls PASS; real52formats unexamined.')
if __name__=='__main__':main()
