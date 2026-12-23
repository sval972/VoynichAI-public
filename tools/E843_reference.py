"""First-hit recurrence and exact-rational series bounds; no producer imports."""
from decimal import Decimal as D,localcontext,ROUND_FLOOR,ROUND_CEILING
from fractions import Fraction as F
from math import comb,factorial
def domain(m,r,n):
 if type(m)!=int or type(r)!=int or type(n)!=int or m<2 or m>1000 or r<2 or r>64 or n<0 or n>50000:raise ValueError('model domain')
def integer_event(m,r,n):
 domain(m,r,n)
 if n>200:raise ValueError('finite integer reference bound')
 if n<r:return F(0)
 bad=[0]*r+[m]
 for i in range(r+1,n+1):bad.append(m*bad[-1]+(m-1)*(m**(i-r)-bad[i-r]))
 return F(bad[n],m**n)
def fraction_bounds(q):
 with localcontext() as ctx:
  ctx.prec=90;ctx.rounding=ROUND_FLOOR;lo=D(q.numerator)/D(q.denominator)
  ctx.rounding=ROUND_CEILING;hi=D(q.numerator)/D(q.denominator)
 return {'lower':str(lo),'upper':str(hi)}
def event_bounds(m,r,n):
 domain(m,r,n)
 if n<r:return {'lower':'0','upper':'0'}
 start=fraction_bounds(F(1,m**(r-1)));coefficient=fraction_bounds(F(m-1,m**r));lo=[D(0)]*r+[D(start['lower'])];hi=[D(0)]*r+[D(start['upper'])]
 for i in range(r+1,n+1):
  with localcontext() as ctx:
   ctx.prec=90;ctx.rounding=ROUND_FLOOR;low=lo[i-1]+D(coefficient['lower'])*(D(1)-hi[i-r])
   ctx.rounding=ROUND_CEILING;high=hi[i-1]+D(coefficient['upper'])*(D(1)-lo[i-r])
  lo.append(max(D(0),low));hi.append(min(D(1),high));assert lo[-1]<=hi[-1]
 return {'lower':str(lo[n]),'upper':str(hi[n])}
def approximation_bounds(m,r,n):
 domain(m,r,n);w=max(n-r+1,0);q=F(1,m**(r-1))
 if w<=17:return fraction_bounds(1-(1-q)**w)
 if w*q>F(1,2):raise ValueError('alternating binomial domain not qualified')
 total=F(0);low=None
 for j in range(1,18):
  total+=(-1)**(j+1)*comb(w,j)*q**j
  if j==16:low=total
 return {'lower':fraction_bounds(low)['lower'],'upper':fraction_bounds(total)['upper']}
def poisson_bounds(expected):
 if not 0<=expected<=F(1,2):raise ValueError('Poisson comparator series domain')
 total=F(0);low=None
 for j in range(1,18):
  total+=(-1)**(j+1)*expected**j/F(factorial(j))
  if j==16:low=total
 return {'lower':fraction_bounds(low)['lower'],'upper':fraction_bounds(total)['upper']}
def cell_bounds(m,r,n):
 domain(m,r,n);w=max(n-r+1,0);p=F(1,m**(r-1));expected=w*p
 return {'m':m,'r':r,'n':n,'windows':w,'reference_precision':90,'event_probability':event_bounds(m,r,n),'single_window_any_letter_probability':fraction_bounds(p),'single_window_specified_letter_probability':fraction_bounds(F(1,m**r)),'expected_window_count':fraction_bounds(expected),'approximation_probability':approximation_bounds(m,r,n),'poisson_probability':poisson_bounds(expected),'no_native_or_language_inference':True}
def rounding_interval(printed):
 with localcontext() as ctx:
  ctx.prec=110;number=D(printed);unit=D((0,(1,),number.as_tuple().exponent));return number-unit/2,number+unit/2
