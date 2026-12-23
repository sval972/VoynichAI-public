"""Independent dyadic secant certificates, no import from the Bernstein proof."""
from functools import lru_cache
from time import process_time
import sys


def bound(m,own,limit,stop):
    # Direct powers at the four corners, incl both alternatives for joint.
    @lru_cache(maxsize=12000)
    def corner(i,n,j,d):
        scale=n*d
        unit=scale**m
        u=((n-i)*d)**m
        v=(scale-i*j)**m
        second=(scale-i*(d-j))**m
        t=j*v+(d-j)*second
        g=t-d*u
        joint=4*g-2*d*(v-u)+(d-j)*(unit-u)
        apart=4*g-d*(unit-u)
        return 4*g if own else max(joint,apart)
    todo=[(0,1,0,1)]
    leaves=maxden=0
    M=m*(m-1)
    while todo:
        i,n,j,d=todo.pop()
        if process_time()>stop or n*d>2**44 or leaves>300000:
            raise TimeoutError((m,own,'unresolved'))
        z=max(corner(a,n,b,d) for a in (i,i+1) for b in (j,j+1))
        den=4*d*(n*d)**m
        # Separate secant errors in p and r. Pure second derivatives
        # bounded below by -M and -(4mp + M p^2/2) respectively.
        ep=2*M*d*d
        er=8*m*(i+1)*n+M*(i+1)**2
        base=16*n*n*d*d
        if 100000*(base*z+(ep+er)*den)<=limit*base*den:
            leaves+=1
            maxden=max(maxden,n*d)
        elif z*100000>limit*den:
            raise ValueError((m,own,i,n,j,d,'violating corner'))
        elif ep>er:
            todo.extend([(2*i,2*n,j,d),(2*i+1,2*n,j,d)])
        else:
            todo.extend([(i,n,2*j,2*d),(i,n,2*j+1,2*d)])
    return leaves,maxden


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit(2)
    start=process_time()
    a,b=map(int,sys.argv[1:])
    assert 20<=a<=b<=60 and b-a<=10
    for m in range(a,b+1):
        v=bound(m,False,24000,start+30)
        s={20:25618,51:25241,60:25203}
        z=bound(m,True,s[m],start+30) if m in s else None
        print(m,v,z,round(process_time()-start,3),flush=True)
