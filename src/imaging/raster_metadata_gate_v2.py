"""Exact archive-route and TIFF metadata gates, without loading image pixels."""
from pathlib import PurePosixPath
from PIL import Image
from src.corpus.archive_schema_guard import member_allowed


PREFIXES=('', 'images/', 'digipal_project/', 'digipal_project/images/')


def select_member(headers,iipimage,maximum_member_bytes=536870912):
    if not isinstance(iipimage,str) or not iipimage.startswith('jp2/admin-upload/') or not member_allowed(iipimage,'REGULAR',0):
        raise ValueError('Literal safe IIP relative path required')
    if PurePosixPath(iipimage).as_posix()!=iipimage:raise ValueError('Noncanonical source path refused')
    routes={prefix+iipimage for prefix in PREFIXES}
    routes|={'./'+route for route in list(routes)}
    seen=set();matches=[]
    for row in headers:
        name=row['name'];check=name[2:] if isinstance(name,str) and name.startswith('./') else name
        if not member_allowed(check,row['kind'],row['size'],maximum_member_bytes):raise ValueError('Unsafe or unsupported archive member')
        if check in seen:raise ValueError('Duplicate archive path identity')
        seen.add(check)
        if name in routes:
            if row['kind']!='REGULAR':raise ValueError('Selected route must be a regular file')
            matches.append(row)
    if len(matches)!=1:return dict(status='REFUSED_NO_EXACT_ROUTE' if not matches else 'REFUSED_MULTIPLE_EXACT_ROUTES',matches=matches)
    return dict(status='EXACT_DECLARED_ROUTE_CANDIDATE',member=matches[0],not_basename_or_folio_identity_proof=True)


def inspect_tiff_header(path,expected_width,expected_height):
    if type(expected_width) is not int or type(expected_height) is not int or min(expected_width,expected_height)<1:
        raise ValueError('Positive exact expected dimensions required')
    with Image.open(path) as im:
        if im.format!='TIFF':return dict(status='REFUSED_NOT_TIFF',format=im.format,pixels_loaded=False)
        row=dict(width=im.tag_v2.get(256),height=im.tag_v2.get(257),reported_width=im.width,reported_height=im.height,mode=im.mode,frames=im.n_frames,
            orientation_tag=im.tag_v2.get(274),photometric_tag=im.tag_v2.get(262),
            bits_per_sample=list(im.tag_v2.get(258,())),pixels_loaded=False)
        if row['frames']!=1:status='REFUSED_MULTIFRAME'
        elif (row['width'],row['height'])!=(expected_width,expected_height):status='REFUSED_DIMENSION_MISMATCH'
        elif row['orientation_tag'] not in [None,1]:status='REFUSED_ORIENTATION_TRANSFORM'
        elif row['mode'] not in ['L','RGB']:status='REFUSED_UNQUALIFIED_MODE'
        elif not row['bits_per_sample'] or any(b!=8 for b in row['bits_per_sample']):status='REFUSED_UNQUALIFIED_BITS'
        else:status='METADATA_MATCH_CANDIDATE_FRAME_UNVERIFIED'
        return dict(status=status,**row,missing_orientation_preserved=(row['orientation_tag'] is None),no_scale_rotate_clip_or_folio_inference=True)
