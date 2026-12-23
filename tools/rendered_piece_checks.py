"""Check only pinned chart definitions and inventions. No historical inputs."""
from pathlib import Path
import ast
import hashlib
from itertools import product

ROOT=Path(__file__).resolve().parents[1]


def pinned(name,key):
    b=(ROOT/name).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==key
    return ast.parse(b)


def rhs(tree,name):
    result,=[x.value for x in tree.body if isinstance(x,ast.Assign)
             and isinstance(x.targets[0],ast.Name) and x.targets[0].id==name]
    return result


def charts():
    cross=rhs(pinned('tools/reader_vote_address.py','27bab6e2939e7ccb7198068c85be2319e16fbe77'),'CROSS')
    units,outs=map(ast.literal_eval,cross.args[0].args)
    assert len(set(units))==len(units)==len(outs)==len(set(outs)) and all(outs)
    fsg=rhs(pinned('tools/zodiac_profile_sensitivity.py','1f79ea991d486b386b4663220feb49625ff9b153'),'FSG')
    edges=dict(x.split('/') for x in ast.literal_eval(fsg.generators[0].iter.func.value).split())
    assert len(edges)==len(ast.literal_eval(fsg.generators[0].iter.func.value).split())
    base={s:t for s,t in edges.items() if len(s)==1}
    joined={}
    for s,t in edges.items():
        if s[-1]=='Z':
            assert len(s)==2 and t=='c'+base[s[0]]+'h' and not t.startswith(base[s[0]])
            joined[s]=t
        else:
            assert t==''.join(base[x] for x in s)
    assert set(joined)=={'HZ','PZ','DZ','FZ'} and base['D']=='k'
    assert all('j' not in t for t in list(edges.values())+list(outs))
    assert base['I']+base['L']==base['N'] and 2*base['I']+base['L']==base['M']
    pinned('src/corpus/atomic_units.py','32cd8d4aa5135d44d8f7b793804496e9b2d72246')
    maps=[]
    for suffix,h in [('Eva','7f37853510144fb3e2dc3ee9458d634f41e6d95bc1fbf1c4b8f479a53a021f81'),
                     ('EvaT','c8ff6e19b0273ceaa2f5a8a82584dc3bc9eec08f004864836988969601f9c96c')]:
        b=(ROOT/f'data/raw/E008_sources/STA-{suffix}_def.bit').read_bytes()
        assert hashlib.sha256(b).hexdigest()==h
        rows=[s.split() for s in b.decode('utf-8-sig').splitlines()[4:] if s.strip()]
        plain=[(c,t) for c,t in rows if t.isascii() and t.isalpha() and t.islower()]
        assert len(dict(plain))==len(plain) and dict(plain)['Q1']=='k'
        maps.append(dict(plain))
    a,b=maps
    print('CROSS, FSG, spanning edges, scoped STA sizes, shared, conflicts',
          len(units),len(edges),len(joined),len(a),len(b),len(a.keys()&b.keys()),
          sum(a[x]!=b[x] for x in a.keys()&b.keys()))


def examples():
    # Three latent pieces of variable length. Look for a common output book, ignoring empties.
    runs=0
    for images in product(('', 'a','b','aa','ab'),repeat=3):
        def render(s):
            return ''.join(images[int(i)] for i in s)
        parts=('0','12','220')
        book=set(map(render,parts))-{''}
        for path in product(parts,repeat=3):
            value=render(''.join(path))
            cuts=[render(t) for t in path if render(t)]
            assert len(cuts)<=3 and ''.join(cuts)==value and set(cuts)<=book
            assert ''.join(x[::-1] for x in reversed(cuts))==value[::-1]
            runs+=1
    # All two distinct equal-length observations need at least two entries:
    # powers of one nonempty string having equal lengths must coincide.
    def one_entry(values):
        return any(all(any(t*h==w for h in range(1,4)) for w in values)
                   for j in range(1,4) for t in [values[0][:len(values[0])//j]] if t)
    assert one_entry(['ab','abab']) and not one_entry(['ab','ba'])
    inverse={'a':'X','b':'X'}
    assert len(set(inverse.values()))==1 and not one_entry(list(inverse))
    assert not one_entry(['xx','yz'])
    # Merging two adjacent pieces into a context-specific new spelling can increase rank.
    # Latent A,B,AB become a,b,c. Three distinct single-character words need three entries.
    context={'A':'a','B':'b','AB':'c'}
    assert context['A']+context['B']!=context['AB']
    assert len(set(''.join(context.values())))>len(set(''.join(context.keys())))
    def size_range(digits):
        return len({(place,letter) for s in digits for place,letter in enumerate(s[::-1])})
    assert size_range(map(str,range(1,31)))==13
    assert size_range(f'{i:02d}' for i in range(1,31))==14
    for b in (22,25,26,32):
        assert 40-b==next(e for e in range(60) if b+e>=40)
    print('invented path checks',runs)


if __name__=='__main__':
    assert __debug__
    charts()
    examples()
