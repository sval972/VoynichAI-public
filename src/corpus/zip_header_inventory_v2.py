"""Bounded ZIP header inspection and deterministic documentation selection.

Never calls ZipFile.open/read/extract; CRCs remain advertised metadata only.
"""
from pathlib import PurePosixPath
import stat,zipfile

def inventory_headers(archive):
    infos=archive.infolist()
    if len(infos)>1000:raise ValueError('Entry count cap')
    seen=set();rows=[];total=0
    for i,info in enumerate(infos):
        name=info.orig_filename;path=PurePosixPath(name);parts=name.rstrip('/').split('/')
        if not name or '\\' in name or '\x00' in name or ':' in name or path.is_absolute() or any(p in ('','..','.') for p in parts):raise ValueError('Noncanonical or unsafe member path')
        if name.casefold() in seen:raise ValueError('Duplicate casefold member path')
        if info.filename!=name:raise ValueError('Original member name was normalized')
        seen.add(name.casefold());total+=info.file_size;mode=(info.external_attr>>16)&0xFFFF;kind=stat.S_IFMT(mode)
        if kind not in (0,stat.S_IFREG,stat.S_IFDIR):raise ValueError('Unsupported member type')
        if bool(kind==stat.S_IFDIR) and not info.is_dir():raise ValueError('Directory kind/name mismatch')
        if info.flag_bits&1:raise ValueError('Encrypted member')
        if info.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):raise ValueError('Unsupported compression')
        if info.file_size>33554432 or total>268435456 or info.file_size>1000*max(1,info.compress_size):raise ValueError('Declared size/ratio cap')
        rows.append(dict(ordinal=i,path=name,uncompressed_size=info.file_size,compressed_size=info.compress_size,crc32=f'{info.CRC:08x}',compression=info.compress_type,flags=info.flag_bits,external_attributes=info.external_attr,local_header_offset=info.header_offset,is_directory=info.is_dir()))
    return rows

def select_documents(rows):
    eligible=[]
    for r in rows:
        p=PurePosixPath(r['path']);stem=p.stem.upper();suffix=p.suffix.lower()
        if not r['is_directory'] and suffix in ('','.md','.txt') and r['uncompressed_size']<=262144:eligible.append((len(p.parts),r['path'],stem,p))
    eligible.sort();chosen=[]
    for role,names,validation in [('ROOT_README',{'README'},False),('LICENSE',{'LICENSE','COPYING'},False),('VALIDATION_DOCUMENT',{'README','CRITERIA','VALIDATION'},True)]:
        choices=[r for r in eligible if r[2] in names and (not validation or any(part.casefold()=='validation' for part in r[3].parts[:-1])) and r[1] not in {s['path'] for s in chosen}]
        if choices:chosen.append(dict(role=role,path=choices[0][1],selection='SHALLOWEST_THEN_LITERAL_PATH'))
    return chosen
