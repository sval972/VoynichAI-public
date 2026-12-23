import xml.etree.ElementTree as ET
import unicodedata,re
def read_metadata(data):
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():raise ValueError('DTD/entity source not permitted')
    root=ET.fromstring(data);ns={'t':'http://www.tei-c.org/ns/1.0'}
    if root.tag!='{http://www.tei-c.org/ns/1.0}TEI':raise ValueError('TEI root required')
    def records(path):return [dict(text=''.join(e.itertext()),attributes=dict(e.attrib)) for e in root.findall(path,ns)]
    fields=dict(identifiers=records('.//t:msIdentifier/t:idno'),institutions=records('.//t:msIdentifier/t:institution'),dates=records('.//t:origin/t:origDate'),scripts=records('.//t:scriptDesc'),languages=records('.//t:textLang'),availability=records('.//t:publicationStmt/t:availability'))
    intervals=[]
    for r in fields['dates']:
        a=r['attributes'];calendar=a.get('calendar','');span=None
        if calendar in ['', '#gregorian','#julian','gregorian','julian','CE']:
            if re.fullmatch(r'\d{4}',a.get('when','')):span=[int(a['when'])]*2
            elif all(re.fullmatch(r'\d{4}',a.get(k,'')) for k in ['notBefore','notAfter']):span=[int(a['notBefore']),int(a['notAfter'])]
            elif all(re.fullmatch(r'\d{4}',a.get(k,'')) for k in ['from','to']):span=[int(a['from']),int(a['to'])]
        intervals.append(span if span is not None and span[0]<=span[1] else None)
    normalize=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c)).casefold()
    script_text=normalize(' '.join(r['text'] for k in ['scripts','languages'] for r in fields[k]));names=[v for v in ['devanagari','nagari','bangla','bengali','gurmukhi','sharada','sarada'] if re.search(r'\b'+v+r'\b',script_text)];date_ready=bool(intervals) and all(v is not None and 1250<=v[0]<=v[1]<=1650 for v in intervals);ready=date_ready and bool(names)
    return dict(fields=fields,normalized_date_intervals=intervals,source_indic_script_names=names,date_ready=date_ready,explicit_script_ready=bool(names),metadata_comparator_ready=ready,script_predicate_view='NFD combining-mark removal and casefold on metadata only',catalog_assertions_not_independent_paleography=True)
