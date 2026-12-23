"""Exposed Edinburgh opening, diplomatic London reading and fixed Krohn controls."""
import hashlib
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE = Path('tmp/dee597')
VIT = Path('literature/raw/ENTRY_AND_COLUMN_20261201/vitruvius.xml')
A, B = 'abcdefghiklm', 'nopqrstuwxyz'
# Bottom lines of the twelve double rows, Edinburgh 60r (Ambix, fig. 5).
ROWS = ('opqrstuwxyzn','pqrstuwxyzno','qrstuwxyznop','rstuwxyznopq',
        'stuwxyznopqr','tuwxyznopqrs','uwxyznopqrst','wxyznopqrstu',
        'xyznopqrstuw','yznopqrstuwx','znopqrstuwxy','nopqrstuwxyz')
OPENING = 'in ouo diaphano hermetice clauso ex mercurii partibus nouem'


def norm(text):
    text=unicodedata.normalize('NFKC',text).lower().replace('æ','ae').replace('v','u').replace('j','i')
    return ''.join(re.findall('[a-z]',text))


def compatible(cipher, offered):
    assert len(cipher)==len(offered) and set(offered)<=set(A+B)
    sides = [{c for c,p in zip(cipher,offered) if p in half} for half in (A,B)]
    return not sides[0].intersection(sides[1]) and max(map(len,sides))<=12


def main():
    assert all(set(row)==set(B) for row in ROWS)
    assert all({row[i] for row in ROWS}==set(B) for i in range(12))
    assert not compatible([91,91],'an') and compatible([91,91],'ab')
    assert not compatible(list(range(13)),'a'*13)
    front=(SOURCE/'paper3.txt').read_text('utf8').split('3.1 Transcription of the Ciphertext\nHermeticae Philosophiae medulla.\n')[1]
    back=(SOURCE/'paper4.txt').read_text('utf8').split('3.2 Transcription of the Table')[0]
    faces=(front+back).split('Page 2')
    opaque={s:i for i,s in enumerate(sorted(A+B,key=lambda c:hashlib.sha256(('half-study|'+c).encode()).digest()))}
    segments=[[opaque[c] for c in norm(part)] for face in faces for part in re.split(r'\[[^]]*\]',face) if norm(part)]
    assert [len(s) for s in segments]==[171,96,131,8,119,397,173]
    chapter=ET.parse(VIT)
    def control_words(book):
        para=book.find(".//{*}div[@subtype='chapter'][@n='1']//{*}p")
        return [norm(w) for w in ''.join(para.itertext()).split() if norm(w)]
    books={b.get('n'):control_words(b) for b in chapter.findall(".//{*}div[@subtype='book']")}
    translation=str.maketrans(A+B,A[1:]+A[:1]+B[1:]+B[:1])
    result={}
    for words in (3,5,9):
        phrase=norm(''.join(OPENING.split()[:words]))
        n=len(phrase)
        offers={'document':phrase,'same_pattern_wrong':phrase.translate(translation),
                'wrong_word_uno_for_ouo':phrase.replace('inouo','inuno',1)}
        # Earliest whole-word span of the exact requested length in chapter 1, section 1.
        unavailable=[]
        for book,items in books.items():
            spans=(''.join(items[i:j]) for i in range(len(items)) for j in range(i+1,min(len(items)+1,i+n+1)))
            s=next((s for s in spans if len(s)==n),None)
            if s: offers['vitruvius_'+book]=s
            else: unavailable.append(book)
        summaries={}
        for label,p in offers.items():
            accepted=[(j,k) for j,seg in enumerate(segments) for k in range(len(seg)-n+1) if compatible(seg[k:k+n],p)]
            summaries[label]=dict(aligned=(0,0) in accepted,plus_one_two_three=[(0,k) in accepted for k in (1,2,3)],
                                  any_offset=len(accepted),phrase_sha256=hashlib.sha256(p.encode()).hexdigest())
        result[n]=dict(offers=summaries,missing_book_controls=unavailable,
                       offsets=sum(max(0,len(seg)-n+1) for seg in segments))
    out=Path('results/preparation/dee_half_alignment.json')
    out.write_text(json.dumps(result,indent=2)+'\n')
    for n,v in result.items():
        rival=[r for k,r in v['offers'].items() if k.startswith('vitruvius')]
        print(n,v['offsets'],v['offers']['document'],len(rival),sum(r['aligned'] for r in rival),sum(bool(r['any_offset']) for r in rival))


if __name__=='__main__':
    main()
