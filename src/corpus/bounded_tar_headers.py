"""Bounded TAR-container metadata and exact-file byte copy; no image decoding."""
from pathlib import Path
import tarfile,time,hashlib
from src.corpus.archive_schema_guard import member_allowed


def scan_headers(path,max_members=2000,max_total_bytes=17179869184,max_member_bytes=536870912,seconds=180):
    for value in [max_members,max_total_bytes,max_member_bytes]:
        if type(value) is not int or value<1:raise ValueError('Positive exact bounds required')
    started=time.monotonic();rows=[];total=0;seen=set();status='COMPLETE_SAFE_HEADER_INVENTORY';error=None
    try:
        with tarfile.open(path,mode='r|gz') as archive:
            for index,member in enumerate(archive):
                kind='REGULAR' if member.isfile() else 'DIRECTORY' if member.isdir() else 'UNSUPPORTED';row=dict(index=index,name=member.name,kind=kind,size=member.size,type_code_hex=member.type.hex());rows.append(row)
                if len(rows)>max_members:status='REFUSED_MEMBER_COUNT_BOUND';break
                if time.monotonic()-started>seconds:status='CENSORED_HEADER_SCAN_TIME';break
                name=member.name[2:] if member.name.startswith('./') else member.name
                if not member_allowed(name,kind,member.size,max_member_bytes) or any(ord(c)<32 or ord(c)==127 for c in member.name):status='REFUSED_UNSAFE_OR_UNSUPPORTED_MEMBER';break
                if name in seen:status='REFUSED_DUPLICATE_PATH';break
                seen.add(name)
                if kind=='DIRECTORY' and member.size!=0:status='REFUSED_NONEMPTY_DIRECTORY_HEADER';break
                if kind=='REGULAR':total+=member.size
                if total>max_total_bytes:status='REFUSED_DECLARED_TOTAL_BOUND';break
    except (tarfile.TarError,OSError,EOFError,ValueError) as failure:status='REFUSED_ARCHIVE_PARSE';error=dict(type=type(failure).__name__,message=str(failure))
    return dict(status=status,headers=rows,declared_regular_bytes=total,error=error,seconds=time.monotonic()-started,no_member_body_extracted_or_image_decoded=True)


def copy_exact_regular(path,selected,target,seconds=180):
    if selected['kind']!='REGULAR' or selected['size']<1:raise ValueError('Nonempty selected regular file required')
    target=Path(target);root=Path(__file__).resolve().parents[2];assert target.resolve().is_relative_to(root);assert not target.exists();started=time.monotonic()
    with tarfile.open(path,mode='r|gz') as archive:
        for member in archive:
            if time.monotonic()-started>seconds:raise TimeoutError('Exact member scan time bound')
            if member.name!=selected['name']:continue
            if not member.isfile() or member.size!=selected['size']:raise ValueError('Frozen selected member identity/size mismatch')
            digest=hashlib.sha256();count=0
            with archive.extractfile(member) as source,target.open('xb') as out:
                while True:
                    if time.monotonic()-started>seconds:raise TimeoutError('Exact member body time bound; partial retained')
                    block=source.read(1048576)
                    if not block:break
                    count+=len(block)
                    if count>selected['size']:raise ValueError('Selected body exceeds frozen size')
                    out.write(block);digest.update(block)
                out.flush();__import__('os').fsync(out.fileno())
            if count!=selected['size']:raise ValueError('Selected member body incomplete; partial retained')
            return dict(selected_member=selected['name'],bytes=count,sha256=digest.hexdigest(),raw_path=target.as_posix(),no_image_decode=True)
    raise ValueError('Exact selected member absent')
