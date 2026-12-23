"""Additive project-local streaming receipt; never retries or masks write failures."""
from pathlib import Path
from hashlib import sha256
from http.client import IncompleteRead

ROOT=Path(__file__).resolve().parents[2]

def retain_stream(stream,destination,byte_cap,chunk_size=65536,expected_length=None):
    if type(byte_cap) is not int or byte_cap<=0 or type(chunk_size) is not int or chunk_size<=0:
        raise ValueError('Positive integer cap/chunk required')
    if expected_length is not None and (type(expected_length) is not int or expected_length<0):
        raise ValueError('Nonnegative declared length or None required')
    path=Path(destination).resolve()
    if not path.is_relative_to(ROOT):raise ValueError('Destination outside project')
    total=0;digest=sha256();reason=None;exception=None;eof=False
    with path.open('xb') as output:
        def append(block):
            nonlocal total
            if not block:return
            count=output.write(block)
            if count!=len(block):raise OSError('Short file write')
            output.flush();digest.update(block);total+=len(block)
        while True:
            if total==byte_cap:reason='byte_cap_unverified_end';break
            try:
                block=stream.read(min(chunk_size,byte_cap-total))
            except IncompleteRead as error:
                partial=error.partial
                if not isinstance(partial,bytes):
                    reason='invalid_exception_partial_type'
                    exception=dict(type=type(error).__name__,message=str(error),partial_supplied_bytes=None,
                                   partial_written_bytes=0,partial_unretained_bytes=None)
                else:
                    kept=partial[:byte_cap-total];append(kept)
                    exception=dict(type=type(error).__name__,message=str(error),partial_supplied_bytes=len(partial),
                                   partial_written_bytes=len(kept),partial_unretained_bytes=len(partial)-len(kept))
                    reason='incomplete_read'
                break
            except Exception as error:
                reason='read_error';exception=dict(type=type(error).__name__,message=str(error));break
            if not isinstance(block,bytes):reason='invalid_read_type';break
            if len(block)>byte_cap-total:
                kept=block[:byte_cap-total];append(kept)
                reason='read_exceeded_requested_cap'
                exception=dict(type='ReadProtocolError',partial_supplied_bytes=len(block),partial_written_bytes=len(kept),partial_unretained_bytes=len(block)-len(kept));break
            if not block:eof=True;reason='eof';break
            append(block)
    match=None if expected_length is None else total==expected_length
    if reason=='eof' and match is False:reason='length_mismatch'
    return dict(path=path.relative_to(ROOT).as_posix(),retained_bytes=total,sha256=digest.hexdigest(),
                complete=reason=='eof',termination=reason,eof_seen=eof,
                byte_cap=byte_cap,chunk_size=chunk_size,expected_length=expected_length,
                declared_length_matches=match,exception=exception,automatic_retry=False)
