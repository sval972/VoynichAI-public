"""Prospective exact-byte console primitive; scope wrappers must authorize input."""
from pathlib import Path
import hashlib,re
R=Path(__file__).resolve().parents[1]
def emit(relative,expected_sha256,cap,writer):
    assert type(relative) is str and relative and '\\' not in relative and ':' not in relative and '\0' not in relative
    p=Path(relative);assert not p.is_absolute() and all(x not in ['.','..',''] for x in relative.split('/'))
    path=(R/p).resolve();assert path.is_relative_to(R)
    assert type(expected_sha256) is str and re.fullmatch('[0-9a-f]{64}',expected_sha256)
    assert type(cap) is int and 1<=cap<=65536 and callable(writer)
    assert path.is_file() and path.stat().st_size<=cap
    raw=path.read_bytes();assert len(raw)<=cap and all(x<128 for x in raw) and hashlib.sha256(raw).hexdigest()==expected_sha256
    n=writer(raw);assert type(n) is int and n==len(raw)
    return n
