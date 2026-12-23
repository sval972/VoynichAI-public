"""Byte-only ranged acquisition integrity; never decode archive contents."""
from pathlib import Path
import hashlib,os

def planned_ranges(total,chunk_size):
    if type(total) is not int or type(chunk_size) is not int or min(total,chunk_size)<=0:raise ValueError('Positive integer sizes required')
    return [(start,min(total-1,start+chunk_size-1)) for start in range(0,total,chunk_size)]

def validate_response(status,headers,start,end,total):
    values={k.lower():v for k,v in headers.items()}
    if status!=206 or values.get('content-range')!=f'bytes {start}-{end}/{total}' or values.get('content-encoding','identity').lower()!='identity':raise ValueError('RANGE_RESPONSE_REFUSED')
    if 'content-length' in values and int(values['content-length'])!=end-start+1:raise ValueError('RANGE_LENGTH_HEADER_REFUSED')

def verify_chunk(path,start,end,expected_sha256=None):
    path=Path(path)
    if path.stat().st_size!=end-start+1:raise ValueError('CHUNK_LENGTH_REFUSED')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    if expected_sha256 is not None and digest!=expected_sha256:raise ValueError('CHUNK_HASH_REFUSED')
    return digest

def assemble(records,target,total,expected_md5):
    target=Path(target)
    if target.exists():raise FileExistsError('Preserve existing assembly')
    position=0
    for r in records:
        if r['start']!=position or r['end']<r['start']:raise ValueError('NONCONTIGUOUS_CHUNK_PLAN')
        position=r['end']+1
    if position!=total:raise ValueError('INCOMPLETE_CHUNK_PLAN')
    md5=hashlib.md5();sha=hashlib.sha256()
    with target.open('xb') as output:
        for r in records:
            verify_chunk(r['raw_path'],r['start'],r['end'],r['sha256'])
            with Path(r['raw_path']).open('rb') as source:
                while True:
                    block=source.read(1048576)
                    if not block:break
                    output.write(block);md5.update(block);sha.update(block)
        output.flush();os.fsync(output.fileno())
    if target.stat().st_size!=total or md5.hexdigest()!=expected_md5:raise ValueError('FULL_SOURCE_SIZE_OR_MD5_REFUSED')
    return dict(bytes=total,md5=md5.hexdigest(),sha256=sha.hexdigest(),no_archive_decoding=True)
