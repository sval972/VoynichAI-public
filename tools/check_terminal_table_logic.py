"""Static audit of the reviewed E026 Java rule tables. No JVM, generated text or observations."""
from hashlib import sha256
from pathlib import Path
import re


def table(source, name):
    start = re.search(r'\b'+name+r'\s*=\s*\{',source).end()
    return [line.strip() for line in source[start:source.index('};',start)].splitlines()
            if line.strip()]


def shortening(source):
    mapping = {}
    total = 0
    for line in table(source,'substitutionObjects'):
        key = re.match(r'\{\s*\{\s*"([a-z]+)"\s*\}',line)[1]
        options = re.findall(r'new\s+Substitution\s*\(\s*new\s+String\s*\[\]\s*\{([^}]+)\}',line)
        assert key not in mapping and len(options)==len(re.findall(r'new\s+Substitution',line))
        total += len(options)
        best = key
        single = []
        for value in options:
            assert re.fullmatch(r'\s*"[a-z]+"\s*(?:,\s*"[a-z]+"\s*)*',value)
            parts = re.findall(r'"([a-z]+)"',value)
            if len(parts)==1:
                single.extend(parts)
                if len(parts[0])<len(best):
                    best=parts[0]
        assert best==min([key]+single,key=len)
        mapping[key]=best
    assert len(mapping)==54 and total==167
    return mapping


def main():
    path=Path(__file__).resolve().parents[1]/'data/processed/E026/v1/primary/src/de/voynich/text/Glyph.java'
    src=path.read_bytes()
    assert sha256(src).hexdigest()=='130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e'
    text=src.decode('utf8')
    lig={re.fullmatch(r'\{\s*"([a-z]+)"\s*,\s*"true"\s*\},?',line)[1]
         for line in table(text,'ligatureStrings')}
    final=dict(re.fullmatch(r'\{\s*"([a-z]+)"\s*,\s*"([a-z]+)"\s*\},?',line).groups()
               for line in table(text,'finalLineReplacementsStrings'))
    short=shortening(text)
    assert len(final)==10 and final['al']=='am' and 'al' in lig
    # Other one-character tokens can never supply either of the two relevant letters.
    tokens=lig | {'a','l','?'}
    assert all(not x.endswith('a') for x in lig)
    for last in tokens:
        changed=final.get(last,last)
        for tail in {changed,short.get(changed,changed)}:
            assert tail and not tail.endswith('al')
            if tail!='l':
                continue
            assert last=='l'
            for prev in tokens:
                for prefix in {prev,short.get(prev,prev)}:
                    assert prefix
                    if prefix.endswith('a'):
                        assert prev=='a'  # adjacent raw a,l cannot parse as two tokens
    # Do not generalize to every lookup input. A token just before l can shorten to o.
    assert 'qo' in lig and short['qo']=='o' and final.get('l','l')=='l'
    print('PASS: final and shortening tables, two-token obstruction and shortening counterexample')


if __name__=='__main__':
    main()
