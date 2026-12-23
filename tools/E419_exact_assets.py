"""Exact asset plan and integrity checks; no package/model execution."""
from pathlib import PurePosixPath
from urllib.parse import urlsplit
import hashlib,re

ALLOWED_HOSTS={'zenodo.org','files.pythonhosted.org'}

def validate_url(url):
    u=urlsplit(url)
    if u.scheme!='https' or u.hostname not in ALLOWED_HOSTS or u.username or u.password or u.port not in (None,443):
        raise ValueError('URL outside exact HTTPS host policy')
    return url

def validate_asset(a):
    validate_url(a['url'])
    p=PurePosixPath(a['path'])
    if p.is_absolute() or '\\' in a['path'] or '..' in p.parts or not p.parts or p.name!=a['filename']:
        raise ValueError('Unsafe asset path')
    if p.parts[0] not in ('models','data') or len(p.parts)<3:raise ValueError('Unexpected raw location')
    if type(a['size']) is not int or not 0<a['size']<=30*1024*1024:raise ValueError('Invalid asset size')
    if a['digest_kind'] not in ('md5','sha256'):raise ValueError('Unsupported digest')
    n=32 if a['digest_kind']=='md5' else 64
    if not re.fullmatch('[0-9a-f]{'+str(n)+'}',a['digest']):raise ValueError('Invalid advertised digest')
    return a

def check_bytes(data,a):
    validate_asset(a)
    if len(data)!=a['size']:raise ValueError('Size mismatch')
    if hashlib.new(a['digest_kind'],data).hexdigest()!=a['digest']:raise ValueError('Digest mismatch')
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),md5=hashlib.md5(data).hexdigest())
