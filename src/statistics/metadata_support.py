"""Metadata-only provenance replay and finite support gates for E007."""
import itertools,re
from collections import defaultdict
FIELDS=('H','C','L','I')
LEVELS={'H':list('12345'),'C':list('12345XZ'),'L':list('AB'),'I':list('ABCHPSTZ')}
AXES=('H','L','I')

def declarations(text,pattern):
    out={}
    for key,value in re.findall(pattern,text):
        if key in out:raise ValueError('Repeated variable declaration')
        out[key]=value
    return out

def tags(text):
    out={}
    for match in re.finditer(r'<[^>]*>',text):
        tag=re.fullmatch(r'<@([A-Z])=(.)>',match.group())
        if tag:
            key,value=tag.groups()
            if key in out:raise ValueError('Repeated text tag in one locus')
            out[key]=value
    return out

def state(field,page,effective,origins):
    if field not in effective:
        code='<unset>' if field in page or field in origins else '<missing>'
        return code,code[1:-1]
    value=effective[field]
    return (value,'known') if value in LEVELS[field] else ('<undocumented:'+value+'>','undocumented')

def replay(rows,raw_lines,folds):
    if any(r['split']!='train' for r in rows):raise ValueError('Training metadata only')
    headers={}
    for number,line in enumerate(raw_lines,1):
        match=re.match(r'^<(f[^.>]+)>(.*)$',line)
        if match:headers[match[1]]=(number,line,declarations(match[2],r'\$([A-Z])=(.)'))
    result=[];changes=[];page=None;seen=set()
    for r in sorted(rows,key=lambda r:r['source_line_start']):
        uid=(r['source_id'],r['locus_id'],r.get('transcriber'))
        if uid in seen:raise ValueError('Duplicate source locus')
        seen.add(uid)
        header_line,header,pv=headers[r['page']]
        if page!=r['page']:
            page=r['page'];effective={k:v for k,v in pv.items() if v!='@'}
            origins={k:('page:'+str(header_line) if v!='@' else 'unset_at_page:'+str(header_line)) for k,v in pv.items()}
        start=r['source_line_start'];end=r['source_line_end']
        original='\n'.join(raw_lines[start-1:end]);assert original==r['raw_source_lines']
        text=''.join(line.removesuffix('/').removeprefix('/') for line in raw_lines[start-1:end])
        body=text[text.index('>')+1:];tt=tags(body)
        for key,value in tt.items():
            if pv.get(key)!='@':raise ValueError('Override without page @')
            before=effective.get(key)
            if value=='@':effective.pop(key,None)
            else:effective[key]=value
            origins[key]='tag:'+str(start)
            changes.append({'source':r['source_id'],'page':page,'folio_group':r['folio_group'],'locus_id':r['locus_id'],'source_line':start,'field':key,'before':before,'after':None if value=='@' else value})
        assert pv==r['page_variables'],('page dictionary',r['source_id'],r['locus_id'])
        assert effective==r['effective_variables'],('effective dictionary',r['source_id'],r['locus_id'])
        record={'source':r['source_id'],'source_sha256':r['source_sha256'],'locus_id':r['locus_id'],'transcriber':r.get('transcriber'),
          'page':page,'folio_group':r['folio_group'],'fold':folds[r['folio_group']],'split':'train','locus_type':r['locus_type'],
          'source_line':start,'page_header_line':header_line,'page_header':header,'page_variables':dict(pv),'effective_variables':dict(effective),
          'origins':{f:origins.get(f,'absent') for f in FIELDS},'codes':{},'states':{}}
        for f in FIELDS:record['codes'][f],record['states'][f]=state(f,pv,effective,origins)
        result.append(record)
    return result,changes

def support(rows):
    if any(r['split']!='train' for r in rows):raise ValueError('Training metadata only')
    groups=sorted({r['folio_group'] for r in rows});byfold={str(i):sorted({r['folio_group'] for r in rows if r['fold']==i}) for i in range(5)}
    return {'loci':len(rows),'pages':len({r['page'] for r in rows}),'folio_groups':len(groups),'groups':groups,'fold_groups':byfold,
      'tokens':sum(r.get('tokens',0) for r in rows),'characters':sum(r.get('characters',0) for r in rows)}

def cube(rows):
    categories={f:sorted(set(LEVELS[f])|{r['codes'][f] for r in rows}) for f in AXES};groups=defaultdict(list)
    for r in rows:groups[tuple(r['codes'][f] for f in AXES)].append(r)
    return [{**dict(zip(AXES,key)),**support(groups[key])} for key in itertools.product(*(categories[f] for f in AXES))]

def compare_support(left,right):
    shared=set(left['groups'])&set(right['groups'])
    sides=[]
    for cell in [left,right]:
        gs=sorted(set(cell['groups'])-shared)
        fc={k:len(set(v)-shared) for k,v in cell['fold_groups'].items()}
        sides.append({'groups':gs,'folio_groups':len(gs),'fold_group_counts':fc,'represented_folds':sum(v>0 for v in fc.values())})
    passed=all(s['folio_groups']>=5 and s['represented_folds']>=3 for s in sides)
    return {'shared_groups_removed':sorted(shared),'left_support':sides[0],'right_support':sides[1],'passes_gate':passed}

def comparisons(cells):
    idx={tuple(c[f] for f in AXES):c for c in cells};out=[]
    for varied in AXES:
        fixed=[f for f in AXES if f!=varied]
        for values in itertools.product(*(LEVELS[f] for f in fixed)):
            held=dict(zip(fixed,values))
            for a,b in itertools.combinations(LEVELS[varied],2):
                ca={**held,varied:a};cb={**held,varied:b}
                left=idx[tuple(ca[f] for f in AXES)];right=idx[tuple(cb[f] for f in AXES)]
                key=varied+':'+a+'-'+b+'|'+','.join(f+'='+held[f] for f in fixed)
                out.append({'comparison_id':key,'varied':varied,'fixed':held,'left':a,'right':b,**compare_support(left,right)})
    assert len(out)==480
    return out
