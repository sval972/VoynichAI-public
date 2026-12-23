"""Audit E2375 exact opportunities by a transposed table enumeration and orbit sizes."""
from collections import Counter
from math import factorial, prod


def table_opportunity(left, right, oracle):
    left,right = tuple(sorted(left)),tuple(sorted(right))
    repeat = sorted((v for v in right if v>1),reverse=True)
    singles = right.count(1)
    n = sum(left)
    if n != sum(right) or not 0<n<=16:
        raise ValueError("Unexpected audit dimensions")
    den = factorial(n)//prod(factorial(v) for v in right)
    tails = [oracle.tail(left,right,k) for k in (0,1)]
    # Columns represent opening labels, grouped by their original frequency.
    total_labelings = prod(factorial(v) for v in Counter(left).values())
    fixed_openings = prod(factorial(v) for v in left)
    hist,joint = Counter(),0
    def check_table(cols):
        nonlocal joint
        available = [cap-sum(cells) for cap,cells in cols]
        multiplicity = total_labelings//prod(factorial(v) for v in Counter(cols).values())
        singleton_choices = factorial(singles)//prod(factorial(v) for v in available)
        orders = fixed_openings//prod(factorial(v) for _,cells in cols for v in cells)
        ways = multiplicity*singleton_choices*orders
        x,y = [],[]
        mixed = []
        fresh = len(repeat)
        for j,((cap,cells),unfilled) in enumerate(zip(cols,available,strict=True)):
            frequencies = [v for v in cells if v]+[1]*unfilled
            if len(frequencies)>1:
                mixed.append((cap,frequencies))
            for k,c in enumerate(cells):
                x.extend([j]*c)
                y.extend([k]*c)
            for _ in range(unfilled):
                x.append(j)
                y.append(fresh)
                fresh += 1
        m = oracle.assignment(x,y)
        hist[str(m)] += ways
        if m<n-1 or n-len(left)<5:
            return
        if not mixed and 40*tails[0]<=den:
            joint += ways
        elif len(mixed)==1 and 40*tails[1]<=den:
            cap,freq = mixed[0]
            joint += ways*sum(v for v in freq if v==cap-1)//cap
    def enumerate_rows(cols,row):
        if row==len(repeat):
            check_table(cols)
            return
        def fill(j,remaining,assigned):
            if j==len(cols):
                if not remaining:
                    following = tuple(sorted((cap,h+(v,)) for (cap,h),v in zip(cols,assigned)))
                    enumerate_rows(following,row+1)
                return
            cap,h=cols[j]
            lower = assigned[-1] if j and cols[j]==cols[j-1] else 0
            for v in range(lower,min(cap-sum(h),remaining)+1):
                fill(j+1,remaining-v,assigned+[v])
        fill(0,repeat[row],[])
    enumerate_rows(tuple((n,()) for n in left),0)
    if sum(hist.values())!=den:
        raise ArithmeticError("Audit orbit sizes do not sum to the multinomial")
    return dict(histogram=dict(hist),denominator=den,joint=joint,ceiling=max(map(int,hist)))
