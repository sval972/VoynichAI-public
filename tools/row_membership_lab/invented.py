"""Independent invented serializer and finite controls. No real data or file interface."""
from hashlib import sha256
import json
from proof import Commitment, check

CONSTANTS = {'Toy': ('d'*64, 'Fiction', '2.0')}


def address(i):
    return 'Toy', 'card.'+str(i), 'card', 'bundle', 'train'


def row(i, who='A'):
    return {'source_id': 'Toy', 'source_sha256': 'd'*64, 'alphabet': 'Fiction',
            'format_version': '2.0', 'page': 'card', 'folio_group': 'bundle',
            'split': 'train', 'locus_number': int(i), 'locus_id': 'card.'+str(i),
            'locator': '*', 'locus_type': 'ZZ', 'transcriber': who,
            'imaginary': ['é', '", "locus_id": "card.7", ', '\n\r\t', {'n': i}],
            'padding': 'x'*880}


def proposed(i):
    return 'Toy', 'card.'+str(i), 'A', json.dumps(row(i))


def raw(data):
    return json.dumps(data, ensure_ascii=False).encode()


def tests():
    allowed = (address(7), address(70))
    selected = (proposed(70), proposed(7))
    a, b = map(lambda i: raw(row(i)), (7, 70))
    extra = raw(row('007')) + b'\n' + raw(dict(row(7), source_id='toy')) + b'\n\xff\n'
    tape = a + b'\n' + extra + b + b'\n'
    def bind(buf):
        return Commitment(sha256(buf).digest(), buf.count(b'\n'))
    def ok(buf, rows=selected):
        return check(bind(buf), allowed, CONSTANTS, rows, (buf,))
    old = bind(tape)
    for data in (tape, tape.replace(b'\n', b'\r\n')):
        pin = bind(data)
        assert ok(data)
        assert check(pin, allowed, CONSTANTS, selected, (bytes([x]) for x in data))
        for n in (2, 7, 257, 1024):
            assert check(pin, allowed, CONSTANTS, selected,
                         (data[i:i+n] for i in range(0,len(data),n)))
    assert not check(old, allowed, CONSTANTS, selected, (tape.replace(b'\n',b'\r\n'),))
    assert not check(Commitment(old.digest, old.count+1), allowed, CONSTANTS, selected, (tape,))
    assert not check(old, allowed+allowed[:1], CONSTANTS, selected, (tape,))
    for bad in (tape[:-1], tape+b'\r', tape+b'\n', tape+b'x\ry\n',
                tape.replace(b'\n', b'\r\n', 1), tape+raw(row(7,'B'))+b'\n',
                tape+a+b'\n', tape.replace(a, raw(row(7,'B'))),
                tape.replace(b, json.dumps(row(70)).encode()), tape.replace(a, a+b' '),
                tape.replace(a, a.replace(b'"card.7", ',b'"card.7",',1))):
        assert not ok(bad)
    key = selected[-1][:3]
    text = selected[-1][-1]
    for invalid in (text+' ', raw(row(7)).decode(), text.replace('"n": 7','"n": 7, "n": 7'),
                    json.dumps(dict(row(7), locus_number=True)),
                    json.dumps(dict(row(7), transcriber='B'))):
        assert not ok(tape, (selected[0], (*key,invalid)))
    assert not ok(tape, selected[:1]) and not ok(tape, selected+selected[:1])
    assert not ok(tape, (selected[0], ('Toy','card.7','B',text)))
    # Even with matching candidate and archive the approved constants must prevail.
    forged = dict(row(7), source_sha256='c'*64)
    assert not ok(tape.replace(a,raw(forged)), (selected[0], (*key,json.dumps(forged))))
    injected = tape + raw(dict(reversed(list(row(7,'B').items())))) + b'\n'
    assert not check(old, allowed, CONSTANTS, selected, (injected,))
    assert ok(injected)  # replacing the pin admits an out-of-builder duplicate
    assert not check(old, allowed, CONSTANTS, selected, (tape+raw(row(75))+b'\n',))
    assert not check(old, allowed, CONSTANTS, selected, (tape.replace(b'\xff',b'\xfe'),))
    def fault():
        yield tape
        raise OSError('synthetic fault')
    assert check(old, allowed, CONSTANTS, selected, fault()) is False
    seen = []
    def late():
        yield a+b'\n'+a+b'\n'
        yield tape
        seen.append(True)
    assert not check(old, allowed, CONSTANTS, selected, late()) and seen == [True]


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit(1)
    tests()
    print('PASS')
