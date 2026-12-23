"""No arguments, invented lists only. Bytecode off, standard library."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from free_hull_invented import certificate, collision
from free_hull_verify import accepts, automaton, survives, uniquely_decodable, verify
from free_hull_limits import check, start
from fixed_string_bound.producer import inspect


def evaluate(s):
    proof = certificate(s)
    return proof, verify(s, proof)


def transport(s, code):
    def apply(w):
        return tuple(z for x in w for z in code[x])
    assert uniquely_decodable(set(code.values())) and len(set(code.values())) == len(code)
    original, _ = evaluate(s)
    cipher, _ = evaluate(tuple(map(apply, s)))
    assert sorted(map(apply, original['basis'])) == cipher['basis']
    assert cipher['paths'] == [tuple(map(apply, path)) for path in original['paths']]


def trials():
    assert uniquely_decodable({'a','ab','bb'})
    assert evaluate(('a','ab'))[0]['basis'] == ['a','ab']
    assert not uniquely_decodable({'a','b','ab'})
    assert evaluate(('a','b','ab'))[0]['basis'] == ['a','b']
    assert evaluate(('aa','aaa'))[0]['basis'] == ['a']
    assert evaluate(('aaaa','aaaaaa'))[0]['basis'] == ['aa']
    assert evaluate(('a','ab','baaa'))[0]['basis'] == ['a','b']
    assert max(map(len, collision({'a','ab','baaa'}))) >= 4
    s = ('ab','ba','aba')
    p, supp = evaluate(s)
    assert p['basis'] == ['a','b'] and len(p['trace']) == 2
    assert inspect(s)['state'] == 'unresolved'
    assert inspect(('a','ab','bb'))['state'] == 'literal'
    # A spurious join across two words removes the forced first cut.
    assert evaluate(('a','b'))[0]['basis'] == ['a','b']
    assert evaluate(('ab',))[0]['basis'] == ['ab']
    assert evaluate(('aa','aaa'))[0]['basis'] == ['a']
    assert evaluate(('aaaaa',))[0]['basis'] == ['aaaaa']
    # Technical cuts can also create spurious singletons.
    assert evaluate(('ab','ab'))[0]['basis'] == ['ab']
    assert evaluate(('a','b','a','b'))[0]['basis'] == ['a','b']
    # Duplicate support, and a sufficient-only support failing despite another proof.
    assert survives(supp, s + s)
    q, support = evaluate(('aa','aaa','aaaa','aaaaa'))
    assert not survives(support, ('aaaa','aaaaa'))
    assert evaluate(('aaaa','aaaaa'))[0]['basis'] == ['a']
    for bad in [dict(p, basis=['a']), dict(p, trace=p['trace'][:1]),
                dict(p, trace=[(('ab',), ('ba',))]), dict(p, paths=p['paths'][::-1]),
                dict(p, basis=['a','b','ab']), dict(p, paths=p['paths'][:1])]:
        try:
            verify(s,bad)
        except ValueError:
            continue
        raise AssertionError('corruption')
    # Incomplete hull, loss of a separator, complete hull, non-injective counterexample.
    for words in [('ab',), ('a','b'), s, ('aba','aba')]:
        transport(words, {'a':(7,8), 'b':(8,)})
        transport(words, {'a':(7,), 'b':(7,8)})
    assert evaluate(('a','b'))[0]['basis'] == ['a','b']
    assert evaluate(('xx','xxx'))[0]['basis'] == ['x']


def exhaustive():
    strings = [''.join(z) for k in range(1,4) for z in product('ab', repeat=k)]
    sets = [tuple(w for i,w in enumerate(strings) if mask >> i & 1)
            for mask in range(1,1 << len(strings))]
    ud, cover = set(), {}
    for book in sets:
        ok = uniquely_decodable(book)
        bad = collision(book)
        assert ok == (bad is None)
        if bad:
            a,b = bad
            assert a != b and set(a+b) <= set(book) and ''.join(a)==''.join(b)
        else:
            ud.add(book)
        if ok or len(book)<=2:
            model = automaton(book)
            cover[book] = {w for w in strings if accepts(model,w)}
    assert len(ud)==1033
    counts = Counter()
    checked = regained = 0
    for s in sets:
        if len(s)>3 and any(len(w)>2 for w in s):
            continue
        p, support = evaluate(s)
        basis = set(p['basis'])
        letters = set(''.join(s))
        literal = basis == letters
        substrings = {x for x in strings if any(x in w for w in s)}
        # Includes ALL usable UD books. Every used string must occur in a word.
        eligible = [b for b in ud if set(b)<=substrings and set(s)<=cover[b]]
        assert eligible and all(basis <= cover[b] for b in eligible)
        assert literal == all(letters <= set(b) for b in eligible)
        # Any nonliteral fitting at B=n must lack at least one singleton.
        budget_literal = all(letters <= set(b) for b in cover
                             if len(b)<=len(letters) and set(s)<=cover[b])
        assert not literal or budget_literal
        state = inspect(s)['state']
        assert state=='unresolved' or (state=='literal')==budget_literal
        counts[state, literal] += 1
        for i in range(len(s)):
            sub = s[:i]+s[i+1:]
            if sub and survives(support, sub):
                assert set(evaluate(sub)[0]['basis']) == set(''.join(sub))
                checked += 1
        for code in ({'a':(0,1),'b':(1,)}, {'a':(0,),'b':(0,1)}):
            transport(s, code)
            regained += 1
    return dict(codebooks=len(sets), ud=len(ud), samples=sum(counts.values()),
                rows=sorted([k,v,n] for (k,v),n in counts.items()),
                transport=regained, surviving_support_checks=checked)


def timing():
    rows = []
    for size in (149,315,502,1154):
        rng = random.Random(8111+size)
        samples = [tuple(rng.randrange(1,26) for _ in range(rng.randrange(2,11))) for i in range(size)]
        for variant in ('short','runs','dense'):
            if variant == 'runs':
                words = [sum(samples[i:i+5], ()) for i in range(0,size,5)]
            elif variant == 'dense':
                words = [tuple(x%4 for x in w) for w in samples]
            else:
                words = samples
            t = time.process_time()
            p = certificate(words)
            split = time.process_time()
            verify(words,p)
            done = time.process_time()
            rows.append([size, variant, len(words), len(p['trace']), len(p['basis']),
                         round(split-t,4),round(done-split,4), check()['peak_bytes']])
    return rows


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and len(sys.argv)==1
    stop = start()
    trials()
    print(json.dumps(dict(tiny=exhaustive(),timing=timing(),metrics=check()),sort_keys=True))
    stop.set()
