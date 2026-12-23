"""Exact documentary outline/metric identity; never a physical-script alias."""
from fractions import Fraction

def rat(number,divisor=1):
    q=Fraction(str(number))/Fraction(str(divisor))
    return [q.numerator,q.denominator]

def canonical(recording,units_per_em,advance,left_side_bearing,pdf_width):
    if type(units_per_em) is not int or units_per_em<=0:raise ValueError('Positive integer em units required')
    result=[]
    for name,args in recording:
        if name not in ['moveTo','lineTo','qCurveTo','curveTo','closePath','endPath']:raise ValueError('Unresolved component or unsupported drawing operation')
        points=[]
        for point in args:
            if point is None:points.append(None)
            else:
                if len(point)!=2:raise ValueError('Coordinate pair required')
                points.append([rat(v,units_per_em) for v in point])
        result.append([name,points])
    return dict(commands=result,advance=rat(advance,units_per_em),left_side_bearing=rat(left_side_bearing,units_per_em),pdf_width=rat(pdf_width),nonempty=any(name in ['moveTo','lineTo','qCurveTo','curveTo'] for name,_ in recording))

def simple_winansi_mapping(encoded_hex,selector,cmaps):
    raw=bytes.fromhex(encoded_hex)
    if len(raw)!=1:return dict(status='UNKNOWN_ENCODED_WIDTH',glyph_id=None)
    char=selector.get(raw[0]);tables=[c for c in cmaps if c['platform_id']==3 and c['encoding_id']==1]
    if char is None or len(char)!=1 or not tables:return dict(status='UNKNOWN_SELECTOR_OR_WINDOWS_UNICODE_CMAP',glyph_id=None)
    gids=[c['mapping'].get(ord(char)) for c in tables]
    if any(g is None or g==0 for g in gids) or len(set(gids))!=1:return dict(status='UNKNOWN_MISSING_OR_CONFLICTING_GLYPH',glyph_id=None,candidate_glyph_ids=gids,selector_unicode=ord(char))
    return dict(status='QUALIFIED',glyph_id=gids[0],candidate_glyph_ids=gids,selector_unicode=ord(char))

def cid_mapping(encoded_hex,num_glyphs,cid_to_gid='Identity'):
    raw=bytes.fromhex(encoded_hex)
    if len(raw)!=2:return dict(status='UNKNOWN_ENCODED_WIDTH',glyph_id=None)
    cid=int.from_bytes(raw,'big')
    if cid_to_gid=='Identity':gid=cid
    elif isinstance(cid_to_gid,bytes) and len(cid_to_gid)>=2*cid+2:gid=int.from_bytes(cid_to_gid[2*cid:2*cid+2],'big')
    else:return dict(status='UNKNOWN_CID_TO_GID',glyph_id=None,cid=cid)
    if gid==0 or not 0<=gid<num_glyphs:return dict(status='UNKNOWN_GID_RANGE_OR_NOTDEF',glyph_id=None,cid=cid)
    return dict(status='QUALIFIED',glyph_id=gid,cid=cid)

def cid_width(cid,widths,default):
    i=0;matches=[]
    while i<len(widths):
        first=int(widths[i]);second=widths[i+1];i+=2
        if isinstance(second,list):
            if first<=cid<first+len(second):matches.append(second[cid-first])
        else:
            last=int(second);w=widths[i];i+=1
            if first<=cid<=last:matches.append(w)
    if not matches:return default
    if len({tuple(rat(v)) for v in matches})!=1:raise ValueError('Conflicting PDFwidth definitions')
    return matches[0]

def classify(a,b):
    if a['mapping']['status']!='QUALIFIED' or b['mapping']['status']!='QUALIFIED' or a['canonical'] is None or b['canonical'] is None:return 'UNQUALIFIED_UNIT_MAPPING_OR_PROGRAM'
    x=a['canonical'];y=b['canonical']
    if not x['nonempty'] or not y['nonempty']:return 'EMPTY_OUTLINE_RETAINED'
    if x['commands']!=y['commands']:return 'OUTLINE_MISMATCH'
    if x['advance']!=y['advance'] or x['left_side_bearing']!=y['left_side_bearing']:return 'METRICS_MISMATCH'
    if x['pdf_width']!=y['pdf_width']:return 'PDF_WIDTH_MISMATCH'
    return 'QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS'
