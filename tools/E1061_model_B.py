"""Linear-system inversion plus eight-outcome enumeration; no producer imports."""
from fractions import Fraction
def model(p,a1,f1,a2,f2):
 values=[p,a1,f1,a2,f2];half=Fraction(1,2)
 if any(type(x)is not Fraction for x in values)or not 0<p<1:raise ValueError('parameter')
 if any(not half<a<=1 or not 0<=f<half for a,f in [(a1,f1),(a2,f2)]):raise ValueError('orientation/range')
 joint={};sums={(u,v):Fraction()for u in [0,1]for v in [0,1]};acc=[Fraction(),Fraction()]
 for t in [0,1]:
  for r1 in [0,1]:
   for r2 in [0,1]:
    r1yes=a1 if t else f1;r2yes=a2 if t else f2
    mass=(p if t else 1-p)*(r1yes if r1 else 1-r1yes)*(r2yes if r2 else 1-r2yes);joint[t,r1,r2]=mass;sums[r1,r2]+=mass
    if r1==t:acc[0]+=mass
    if r2==t:acc[1]+=mass
 assert sum(joint.values())==1 and all(v>=0 for v in joint.values())
 pairs=[(0,0),(0,1),(1,0),(1,1)]
 return dict(parameters=dict(zip(['p','a1','f1','a2','f2'],map(str,values))),pair_table=[str(sums[k])for k in pairs],accuracy=list(map(str,acc)),truth_positive_posterior=[str(joint[1,*k]/sums[k])if sums[k]else None for k in pairs])
def candidate(i,j):
 assert type(i)==int and type(j)==int and 0<i<100 and 0<j<=200
 p=Fraction(i,100);gap=Fraction(j,200);m=Fraction(1,2);aa=m+(1-p)*gap;ff=m-p*gap;r=dict(i=i,j=j,p=str(p),d1=str(gap))
 if aa<=m or aa>1 or ff<0 or ff>=m:return dict(r,status='R1_RANGE')
 # Cramer's elimination of the two observed equations, not covariance inversion.
 bb=(Fraction(17,50)-m*ff)/(p*(aa-ff));gg=(m*aa-Fraction(17,50))/((1-p)*(aa-ff))
 if bb<=m or bb>1 or gg<0 or gg>=m:return dict(r,status='R2_RANGE')
 return dict(r,status='VALID',model=model(p,aa,ff,bb,gg))
def fixed(spec):
 out=[]
 for w in spec['witnesses']:
  params=[Fraction(w[k])for k in ('p','a1','f1','a2','f2')];out.append(dict(name=w['name'],**model(*params)))
 # Solve 4*c*(1-p)=p at the lower boundary; upper by complement.
 cov=Fraction(17,50)-Fraction(1,4);ratio=4*cov;low=ratio/(1+ratio);high=1/(1+ratio)
 bounds=[('PREVALENCE_LOWER',[low,Fraction(1),Fraction(8,25),Fraction(1),Fraction(8,25)]),('PREVALENCE_UPPER',[high,Fraction(17,25),Fraction(),Fraction(17,25),Fraction()]),('R1_ACCURACY_LOWER',[Fraction(1,2),Fraction(17,25),Fraction(8,25),Fraction(1),Fraction()]),('R1_ACCURACY_UPPER',[Fraction(1,2),Fraction(1),Fraction(),Fraction(17,25),Fraction(8,25)])]
 accuracy_range=[str(Fraction(1,2)+cov*2),'1'];yes=all(w['pair_table']==spec['pair_table']for w in out)and any(w['accuracy']!=out[0]['accuracy']for w in out[1:])and any(w['parameters']['p']!=out[0]['parameters']['p']for w in out[1:])
 return dict(witnesses=out,boundary_witnesses=[dict(name=n,**model(*v))for n,v in bounds],prevalence_interval=list(map(str,[low,high])),individual_accuracy_interval=accuracy_range,observed_agreement=str(Fraction(17,50)*2),observed_kappa=str(2*Fraction(17,25)-1),primary=yes)
