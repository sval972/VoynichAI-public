"""E055 public Latin. No import of any unrelated project loader."""
import gzip
import json
import hashlib
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BOOKS=('GEN','EXO','LEV')
LETTERS='abcdefgilmnopqrstvxz'
HASHES=('359efbd7f0abd541525807aacb2be608e72c7f7f5fab1ce2f4b38acfd342d72c',
        'ecac4fef9d510f0d82bc6bf4508f1f92f35d77c244ca48e9acdecf8bc4ffd11c',
        '6bef8f37cb47e707225d6ef69c93efd6ff7d2688c83e47176aaace5b051923b5')


def need(condition):
    if not condition:
        raise ValueError("hold")


def pack(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def versions():
    need(sha((ROOT/'tools/margin_disk_feasibility.py').read_bytes())=='984149b0fec5641b29768d11ce68c2f1266eece84f946b1e6f5096f9cc178366')
    need(sha((ROOT/'tools/alberti_held_pairs.py').read_bytes())=='530ec88cd1fe00c65f267a7cb6ff08c446956b7bca4c84dcc4a99f57b2542a07')
    files=[]
    for book,h in zip(BOOKS,HASHES,strict=True):
        p=ROOT/f'results/E055/v1/Latin_{book}_tokens.jsonl.gz'
        need(p.resolve(strict=True)==p and sha(p.read_bytes())==h)
        files.append(p)
    return files


def entries(stream):
    # Decode a single selected token object at a time. Stop mid-row on quota.
    for raw in stream:
        at=re.search(rb'"tokens"\s*:\s*\[',raw).end()
        depth=0
        string=esc=False
        for i in range(at,len(raw)):
            c=raw[i]
            if not depth:
                if c==93:
                    break
                if c in b' \t\r\n,':
                    continue
                need(c==123)
                begin=i
            if string:
                if esc:
                    esc=False
                elif c==92:
                    esc=True
                elif c==34:
                    string=False
            elif c==34:
                string=True
            elif c==123:
                depth+=1
            elif c==125:
                depth-=1
                if depth==0:
                    yield json.loads(raw[begin:i+1])
        else:
            raise ValueError('syntax')


def prefix(stream,count):
    table=str.maketrans({'j':'i','u':'v','k':'c','y':'i','w':'vv','h':''})
    words=[]
    for entry in entries(stream):
        if entry['eligible'] and entry['kind']=='word':
            form=entry['surface'].lower().translate(table)
            if form and all(c in LETTERS for c in form):
                words.append(form)
                if len(words)==count:
                    return words
    raise ValueError('support')


def project():
    files=versions()
    result=[]
    for p in files:
        with gzip.open(p,'rb') as stream:
            result.append(prefix(stream,2016))
    need(files==versions())
    return result


def planted():
    # All twenty ordinary values. Side-specific public hash order just obscures names.
    def alphabet(tag,start):
        return {c:chr(start+i) for i,c in enumerate(sorted(LETTERS,key=lambda x:sha((tag+x).encode())))}
    a,b=alphabet('Dec16-left-',0xE000),alphabet('Dec16-right-',0xE100)
    x,y=chr(0xE080),chr(0xE180)
    left={c:a[c]+(x if i%2 else '') for i,c in enumerate(LETTERS)}
    right={c:y+(b[c] if i else '') for i,c in enumerate(LETTERS)}
    need(len(left)==len(right)==20)
    return left,right


def encode(book,word):
    return ''.join(book[c] for c in word)


def words_for_queries(book):
    return list(dict.fromkeys(book[:1154]))


def score(pred,target):
    need(len(pred)==len(target))
    c=sum(x==y for x,y in zip(pred,target))
    a=pred.count(None)
    return [c,len(target)-c-a,a]


def commit(path,obj):
    data=pack(obj)
    need(len(data)<1024*1024)
    with path.open('xb') as out:
        out.write(data)
    need(path.read_bytes()==data)
    return sha(data)
