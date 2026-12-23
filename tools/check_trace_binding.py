"""No live access. Synthetic package to independent endpoint check."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_trace import fixture,K,bad
from trace_admission import package
from trace_locked import bind
assert __debug__
b,r,t=fixture()
_,m=package(b,r,t)
assert bind(b,r,t,m)=={(K,1):[7,0,29,0],(K,2):[7,0,29,0]}
b,r,t=fixture(x0=8,x1=14)
assert bind(b,r,t,m)=={(K,1):[7,8,29,0],(K,2):[14,0,29,0]}
bad(bind,b,r,t,{})
b,r,t=fixture(pixels=0)
assert bind(b,r,t,package(b,r,t)[1])=={}
bad(bind,b,r,t,m)
print('PASS synthetic endpoint binding, invalid projection, no ink and missing site')
