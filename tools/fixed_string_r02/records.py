"""Canonical input and exclusive storage shared by the three processes."""
import hashlib
import json
import os


def need(ok):
    if not ok:
        raise ValueError('integrity refusal')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def filehash(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def pack(x):
    return (json.dumps(x,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(',',':'))+'\n').encode()


def parse(b):
    def unique(items):
        d=dict(items)
        need(len(d)==len(items))
        return d
    return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _: need(False))


def strict(b):
    d=parse(b)
    need(pack(d)==b)
    return d


def clean(p):
    need(p.is_absolute() and '..' not in p.parts)
    for item in [*reversed(p.parents),p]:
        need(not item.is_symlink() and not item.is_junction())
    need(p.resolve()==p)
    return p


def regular(p):
    clean(p)
    need(p.is_file() and not p.is_symlink() and not p.is_junction() and p.stat().st_nlink==1)
    return p


def seal(p,b):
    clean(p)
    with p.open('xb') as f:
        need(f.write(b)==len(b))
        f.flush()
        os.fsync(f.fileno())
    need(filehash(regular(p))==sha(b))
