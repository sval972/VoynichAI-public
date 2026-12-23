"""Locate candidate Greek strings in the complete Wellmann XML incl. apparatus."""
from pathlib import Path
import json,re,unicodedata as U
from xml.etree import ElementTree as ET

BASE=Path('results/preparation/herbal_alias_20261203')
SOURCE=Path('literature/raw/HERBAL_ALIAS_20261203/wellmann.xml')
def norm(s):
    s=U.normalize('NFD',s.lower().replace('ϲ','σ').replace('ς','σ').replace('µ','μ'))
    s=''.join(c for c in s if not U.combining(c))
    return ' '.join(re.findall('[α-ω]+',s))

def candidates():
    tree=ET.parse(SOURCE)
    rows=[x.split('|') for x in (BASE/'glossary.txt').read_text('utf8').splitlines()]
    hits=[]
    for book in tree.findall(".//{*}div[@subtype='book']"):
        for chap in book.findall("./{*}div[@subtype='chapter']"):
            for note in chap.iterfind('.//{*}note'):
                t=' '.join(''.join(note.itertext()).split())
                tokens=norm(t).split()
                for i,(alias,_) in enumerate(rows,456):
                    pat=norm(alias)
                    for type_,phrase in [('exact',pat),('inverted',' '.join(reversed(pat.split())))]:
                        if type_=='inverted' and phrase==pat:continue
                        pattern=r'(?<!\S)'+phrase+r'(?!\S)'
                        for m in re.finditer(pattern,' '.join(tokens)):
                            words=' '.join(tokens)[:m.start()].split()
                            hits.append(dict(line=i,mode=type_,xml_parent=[book.get('n'),chap.get('n')],
                               start=t[:95],context=' '.join(tokens[max(0,len(words)-7):len(words)+len(pat.split())+6])))
    return hits
if __name__=='__main__':
    hits=candidates()
    (BASE/'candidate_hits.json').write_text(json.dumps(hits,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    # Verify the numbered heading of every admitted synonym list rather than
    # taking the XML parent chapter, which sometimes contains later chapters.
    records={466:[('3.58','ἄνηθον τὸ ἐσθιόμενον')],
             467:[('3.58','ἄνηθον τὸ ἐσθιόμενον'),('3.139','βούφθαλμον')],
             468:[('1.10','ἄσαρον'),('3.102','βασιλικόν')],
             469:[('2.178','ἀναγαλλὶς ἡ φοινικῆ')],
             482:[('4.144','μυρτάκανθον'),('4.148','ἐλλέβορος λευκός')]}
    rows=[x.split('|') for x in (BASE/'glossary.txt').read_text('utf8').splitlines()]
    whole=norm(' '.join(''.join(ET.parse(SOURCE).getroot().itertext()).split()))
    # Split a few typographically divided Greek words and repeat the complete
    # string scan. Report any extra candidates for manual adjudication.
    joined=norm(re.sub(r'[-‐]\s*\n\s*','', ''.join(ET.parse(SOURCE).getroot().itertext())))
    out=[]
    for i,(a,b) in enumerate(rows,456):
        p=r'(?<!\S)'+norm(a)+r'(?!\S)'
        refs=records.get(i,[])
        for ref,head in refs:
            book,ch=ref.split('.')
            assert any(h['line']==i and h['mode']=='exact' and h['xml_parent'][0]==book and
                       h['start'].startswith(ch+' RV: '+head) for h in hits)
        out.append(dict(GEMF=i,PGM=i-48,alias=a,referent=b,transmitted_synonym_lists=refs,
                        whole_text_hits=len(re.findall(p,whole)),after_joining_hyphenation=len(re.findall(p,joined))))
    (BASE/'inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('glosses',len(out),'exact independently listed aliases',len(records),
          'hyphenation differences',[r['GEMF'] for r in out if r['whole_text_hits']!=r['after_joining_hyphenation']])
