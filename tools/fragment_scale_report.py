"""Check only the sealed invented comparison records. No optimizer or data loader."""
import hashlib
import json
from pathlib import Path
import sys

PINS = (
    'ca0f377266b574de9000c0c25941e09e142de57d7f1abd821180f881b8d0d3f1',
    '3cd4b82a12b7fe1f345a26bc134d38ea46b1e682aeda49b1ffa97e1c356eeb76',
    '423e6de0691366f4de1e6ec0b227a04b29d1c131f11d6a83e11da78d6901f338',
    'dce675b0156ecef11f8d0fdc99006d64c0882c65d1a0ebf7f43909151e7c8b79',
    '26c35a0824e04461ca58676663ab8263c9a8c6431fbcd047b2639fd40d3ba89d',
    'dcdc6348040f679201e2c2e94f6a0e7f8f6f5d7dca16f0b023c07e7bdf9b3656',
    '520a4d2f5c39bd90760112ce9e73a9d5779f63dd9614cbac0662c4f75c7d2f33',
    '32b2e9243398a1c7e50594874b523d8cdf66abac24bfd57172cdc4e1e3c3f0b2')
BASE=Path(__file__).resolve().parents[1]/'results/preparation/fragment_scale'


def bounds(lo,hi,n):
    def fmt(a,b,upper):
        x=(10000*a+(b-1 if upper else 0))//b
        return f'{x//10000}.{x%10000:04d}'
    return (f'{fmt(lo,n,False)}–{fmt(hi,n,True)}',f'{fmt(n,hi,False)}–{fmt(n,lo,True)}')


def build():
    table=['# Invented pricing results by word count, channel and allowance','',
           'Position count N is observed output size. U is the minimum feasible unit count. Price one and optimized columns give raw lower bounds for separate intervals / extra dictionary entries. A negative value is vacuous. Ratios use the strongest bound in each method including words minus c, and the same constructive upper bound H. Decimal intervals round outward. Both allowances equal q. The 25% exclusion uses exact integers.','',
           '|Words|Channel|N|K|q|Price one|Optimized|Lower|H|Simple U/N|Simple N/U|Optimized U/N|Optimized N/U|Excludes 25%|',
           '|---:|---|---:|---:|---:|---|---|---:|---:|---|---|---|---|---|']
    resources=['','## CPU and working set','',
        '|Words|Channel|Distinct forms|Search + tiling s|Checks s|Process s|Peak bytes|',
        '|---:|---|---:|---:|---:|---:|---:|']
    total=solve=verify=peak=0
    results=[]
    for j,h in enumerate(PINS):
        m=(315,1154)[j//4]
        arm=('literal','rare','verbose','repeated')[j%4]
        path=BASE/f'{m}-{arm}.json'
        raw=path.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==h and path.with_suffix('.start').read_bytes()==b'1'
        source=json.loads(raw)
        n=source['N']
        signs=source['n']
        assert source['items']==m and signs==20+int(j%4 in (1,2))
        cases=[(k,e,e) for k in (signs,signs+2) for e in (0,1,(m+99)//100)]
        for r,case in zip(source['rows'],cases,strict=True):
            k,b,c=case
            assert (r['K'],r['b'],r['c'])==case
            p0,p1=r['p1'],r['optimized']
            assert all(x<=y for x,y in zip(p0,p1,strict=True))
            simple=max(m-c,*p0)
            lo=max(m-c,*p1)
            hi=r['feasible']
            assert lo==r['lower'] and 0<simple<=lo<=hi<=n
            passed=5*lo>4*n
            assert passed==r['excludes_quarter']
            if j%4<2 and k==signs:
                results.append((m,arm,c,n,lo,hi,n/lo,passed))
            table.append('|'+'|'.join(map(str,[m,arm,n,k,c,*[' / '.join(map(str,p)) for p in (p0,p1)],
                                        lo,hi,*bounds(simple,hi,n),*bounds(lo,hi,n),'yes' if passed else 'no']))+'|')
        s=source['solver_cpu']
        v=source['verify_cpu']
        cpu=source['resources']['cpu_s']
        mem=source['resources']['peak_bytes']
        total+=cpu
        solve+=s
        verify+=v
        peak=max(peak,mem)
        resources.append(f"|{m}|{arm}|{source['types']}|{s}|{v}|{cpu}|{mem}|")
    assert len(table)==54 and len(results)==12
    print('CPU process, search, audit, peak',total,solve,verify,peak)
    print(*results,sep='\n')
    return '\n'.join(table+resources)+'\n'


if __name__=='__main__':
    assert __debug__
    output=build().encode('utf-8')
    if sys.argv[1:]==['write']:
        with (BASE/'comparison.md').open('xb') as stream:
            stream.write(output)
    else:
        assert (BASE/'comparison.md').read_bytes()==output
