"""Self-contained synthetic test. No real pins or file inputs."""
import hashlib
import json
import sys
from pathlib import Path

import importlib.util

spec = importlib.util.spec_from_file_location('toy_buffer', Path(__file__).with_name('buffer_proof.py'))
toy_buffer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(toy_buffer)
verify = toy_buffer.verify


def test_invented():
    def make(s='Toy', num='7', who='A', value='é , "}\n\r'):
        return dict(source_id=s, source_sha256='b'*64, alphabet='toy', format_version='0',
                    page='mock', folio_group='test', split='fake', locus_number=int(num),
                    locus_id='mock.'+num, locator='?', locus_type='XX',
                    transcriber=who, payload=value)

    def encode(r):
        return json.dumps(r, ensure_ascii=False).encode()

    def pin(blob, end=b'\n'):
        return hashlib.sha256(blob).digest(), len(blob), blob.count(b'\n'), end

    a, b = make(), make(num='70')
    heads = tuple(dict(list(r.items())[:9]) for r in (a, b))
    # Simulate the distinct escaped serialization of the selected representation.
    selected = {('Toy', r['locus_id']): json.loads(json.dumps(r)) for r in (a, b)}
    A, B = encode(a), encode(b)
    others = [encode(make('toy')), encode(make(num='007')), b'\xff\x80']
    for end in (b'\n', b'\r\n'):
        tape = end.join([B, *others, A, b''])
        trusted = pin(tape, end)
        for i in range(len(tape)+1):
            assert verify((tape[:i], b'', tape[i:]), trusted, heads, selected)
        assert verify((bytes([v]) for v in tape), trusted, heads, selected)
        for damaged in (tape[:-1], tape.replace(B, A), tape+end, tape.replace(b'\xff', b'\xfe'),
                        tape.replace(A, encode(dict(reversed(list(a.items()))))), b'x'+tape):
            assert not verify((damaged,), trusted, heads, selected)
        h, n, k, e = trusted
        for bad in ((h,n-1,k,e), (h,n,k+1,e), (h,n,k,b'\r\n' if end==b'\n' else b'\n')):
            assert not verify((tape,), bad, heads, selected)

    def with_pin(blob):
        return verify((blob,), pin(blob), heads, selected)

    normal = A+b'\n'+B+b'\n'
    for extra in (A, encode(make(who='B', value='different')), encode(make(value='other'))):
        assert not with_pin(normal+extra+b'\n')
    for damaged in (normal+b'\n', normal[:-1], normal+b'\r', normal+b'x\ry\n',
                    normal.replace(b'\n',b'\r\n',1), normal.replace(A,A+b' '),
                    normal.replace(A,A[:-1]), normal.replace(A,encode(make(who='B'))),
                    normal.replace(A,A.replace(b'"mock.7"', b'"mock.8"')),
                    normal.replace(A,A.replace(b'"mock.7", ', b'"mock.7",'))):
        assert not with_pin(damaged)
    assert not verify((normal,),pin(normal),heads+heads[:1],selected)
    assert not verify((normal,),pin(normal),heads,dict(reversed(list(zip(selected,[b,a])))))
    assert not verify((normal,),pin(normal),heads,{})
    assert not verify((None,),pin(normal),heads,selected)
    def fault():
        yield normal
        raise ValueError('synthetic fault')
    assert verify(fault(),pin(normal),heads,selected) is False
    # A substituted trust anchor permits a non-builder duplicate with reordered fields.
    rogue = normal + encode(dict(reversed(list(make(who='B').items())))) + b'\n'
    assert not verify((rogue,),pin(normal),heads,selected)
    assert with_pin(rogue)


if __name__ == '__main__':
    try:
        if not __debug__:
            raise RuntimeError
        test_invented()
    except Exception:
        print('FAIL')
        sys.exit(1)
    print('PASS')
