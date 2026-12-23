"""Exact marginal/covariance parametrization; independent checker imports nothing here."""
from fractions import Fraction as F
H=F(1,2)
def model(p,a1,f1,a2,f2):
 assert all(type(v)is F for v in [p,a1,f1,a2,f2])and 0<p<1 and H<a1<=1 and H<a2<=1 and 0<=f1<H and 0<=f2<H
 q=[(1-p)*(1-f1)*(1-f2)+p*(1-a1)*(1-a2),(1-p)*(1-f1)*f2+p*(1-a1)*a2,(1-p)*f1*(1-f2)+p*a1*(1-a2),(1-p)*f1*f2+p*a1*a2]
 positive=[p*(1-a1)*(1-a2),p*(1-a1)*a2,p*a1*(1-a2),p*a1*a2]
 assert sum(q)==1 and all(v>=0 for v in q)
 post=[None if v==0 else str(t/v)for t,v in zip(positive,q)]
 return dict(parameters={k:str(v)for k,v in zip(['p','a1','f1','a2','f2'],[p,a1,f1,a2,f2])},pair_table=[str(v)for v in q],accuracy=[str(p*a1+(1-p)*(1-f1)),str(p*a2+(1-p)*(1-f2))],truth_positive_posterior=post)
def candidate(i,j):
 assert type(i)is int and type(j)is int and 1<=i<=99 and 1<=j<=200
 p=F(i,100);d1=F(j,200);a1=H+(1-p)*d1;f1=H-p*d1;row=dict(i=i,j=j,p=str(p),d1=str(d1))
 if not(H<a1<=1 and 0<=f1<H):return dict(row,status='R1_RANGE')
 d2=F(9,100)/(p*(1-p)*d1);a2=H+(1-p)*d2;f2=H-p*d2
 if not(H<a2<=1 and 0<=f2<H):return dict(row,status='R2_RANGE')
 return dict(row,status='VALID',model=model(p,a1,f1,a2,f2))
def fixed(spec):
 witnesses=[dict(name=w['name'],**model(*(F(w[k])for k in ['p','a1','f1','a2','f2'])))for w in spec['witnesses']]
 c=F(17,50)-H*H;lo=4*c/(1+4*c);hi=1-lo
 boundary=[dict(name='PREVALENCE_LOWER',**model(lo,F(1),F(8,25),F(1),F(8,25))),dict(name='PREVALENCE_UPPER',**model(hi,F(17,25),F(0),F(17,25),F(0))),dict(name='R1_ACCURACY_LOWER',**model(H,F(17,25),F(8,25),F(1),F(0))),dict(name='R1_ACCURACY_UPPER',**model(H,F(1),F(0),F(17,25),F(8,25)))]
 return dict(witnesses=witnesses,boundary_witnesses=boundary,prevalence_interval=[str(lo),str(hi)],individual_accuracy_interval=[str(H+2*c),'1'],observed_agreement=str(F(17,25)),observed_kappa=str((F(17,25)-H)/(1-H)),primary=all(w['pair_table']==spec['pair_table']for w in witnesses)and len({tuple(w['accuracy'])for w in witnesses})>1 and len({w['parameters']['p']for w in witnesses})>1)
