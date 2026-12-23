"""Text-only source locator check. No image loading, no answers about a depiction."""
from pathlib import Path
import re,hashlib

ROOT=Path(__file__).resolve().parents[1]/'literature/raw/PlantTrait_20261221'


def text(name,h):
    b=(ROOT/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h
    return b.decode('utf8').splitlines()


def check():
    if not __debug__:
        raise RuntimeError
    b=text('3003.txt','8d99df9a84e10cbbd34e0a8f89658693d5db57661393ef59b3523d7cac81c643')
    r=text('45676-h.htm','43731f9f160481ddcf2bb3964577868d6c0186a358402a42a8905e3f94b9a3ce')
    specs=[
        ('Eupatorium purpureum',7545,4082,177,['terminal','clusters']),
        ('Eupatorium perfoliatum',12930,4094,177,['terminal','cymes']),
        ('Lactuca canadensis',16862,4788,207,['branching','terminal']),
        ('Monarda didyma',18740,3605,156,['solitary','terminal']),
        ('Asarum canadense',18152,1343,57,['solitary','ground'])]
    for name,i,j,p,clues in specs:
        assert name.lower() in b[i-1].lower()
        assert name.lower() in ' '.join(r[j-1:j+1]).lower()
        assert all(k in ' '.join(b[i+1:i+7]).lower() for k in clues)
        previous=[s for s in r[:j-1] if '<img src=' in s][-1]
        assert f'images/p{p:03d}.jpg' in previous
    assert len({s[3] for s in specs})==4
    print('5 exact historical name links, 4 shared or distinct plate addresses, no images')


if __name__=='__main__':
    check()
