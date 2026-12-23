"""Absorbing-state uniform-run model; no corpus/source access."""
from decimal import Decimal as D,localcontext
from fractions import Fraction
def valid(m,r,n):
 if any(type(x) is not int for x in [m,r,n]) or not 2<=m<=1000 or not 2<=r<=64 or not 0<=n<=50000:raise ValueError('declared finite model domain')
def event_fraction(m,r,n):
 valid(m,r,n)
 if n>200:raise ValueError('exact integer qualification bound')
 if not n:return Fraction(0)
 states=[m]+[0]*(r-2)
 for _ in range(2,n+1):states=[(m-1)*sum(states)]+states[:-1]
 return Fraction(m**n-sum(states),m**n)
def event_point(m,r,n,precision=100):
 valid(m,r,n)
 with localcontext() as ctx:
  ctx.prec=precision
  if not n:return D(0),D(1),D(0)
  same=D(1)/D(m);different=D(m-1)/D(m);state=[D(1)]+[D(0)]*(r-2);hit=D(0)
  for _ in range(2,n+1):
   hit+=same*state[-1];state=[different*sum(state)]+[same*x for x in state[:-1]]
  safe=sum(state);residual=abs(hit+safe-D(1))
  return +hit,+safe,+residual
def cell(m,r,n):
 valid(m,r,n)
 with localcontext() as ctx:
  ctx.prec=100;hit,safe,residual=event_point(m,r,n);p=D(1)/(D(m)**(r-1));specific=D(1)/(D(m)**r);windows=max(n-r+1,0);expected=D(windows)*p
  guard_precision=120+(r-1)*len(str(m))
  with localcontext() as work:
   work.prec=guard_precision;wp=D(1)/(D(m)**(r-1));we=D(windows)*wp;wa=D(1)-(D(1)-wp)**windows;wpo=D(1)-(-we).exp()
  approx=+wa;poisson=+wpo
  assert D(0)<=hit<=D(1) and residual<=D('1e-90')
  return dict(m=m,r=r,n=n,windows=windows,event_scope='ANY_LETTER_CONTIGUOUS_RUN_AT_LEAST_R_UNIFORM_IID',precision=100,guard_precision=guard_precision,event_probability=str(hit),safe_probability=str(safe),mass_balance_absolute_error=str(residual),single_window_any_letter_probability=str(p),single_window_specified_letter_probability=str(specific),expected_window_count=str(expected),approximation_probability=str(approx),poisson_probability=str(poisson),no_native_or_language_inference=True)
def rounding_interval(printed):
 with localcontext() as ctx:
  ctx.prec=110;v=D(printed);half=D(5).scaleb(v.as_tuple().exponent-1)
  return v-half,v+half
