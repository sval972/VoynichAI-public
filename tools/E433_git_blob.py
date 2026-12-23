"""Exact Git blob checks; no text normalization or corpus interpretation."""
import hashlib,re
from pathlib import PurePosixPath
def git_blob(data):
    if type(data) is not bytes:raise TypeError('raw bytes required')
    return hashlib.sha1(b'blob '+str(len(data)).encode('ascii')+b'\0'+data).hexdigest()
def validate(data,size,digest):
    if type(size) is not int or size<0 or not re.fullmatch('[0-9a-f]{40}',digest):raise ValueError('invalid advertised blob metadata')
    if len(data)!=size or git_blob(data)!=digest:raise ValueError('raw length or Git blob digest mismatch')
    return hashlib.sha256(data).hexdigest()
def source_url(commit,path):
    p=PurePosixPath(path)
    if not re.fullmatch('[0-9a-f]{40}',commit) or p.is_absolute() or '..' in p.parts or '\\' in path or not re.fullmatch('[A-Za-z0-9_./-]+',path) or str(p)!=path:raise ValueError('unsafe exact source path')
    return 'https://raw.githubusercontent.com/alessandroplaca-uro/voynich-spatial-data/'+commit+'/'+path
