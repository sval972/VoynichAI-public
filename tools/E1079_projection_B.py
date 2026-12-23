"""IIIF metadata witness B: explicit paths and manual ASCII marker scan; no A import."""
import json,math

def inspect(raw,s):
    if type(raw)!=bytes or len(raw)>s['body_cap']:raise ValueError('Byte bound')
    def unique(items):
        names=[k for k,v in items]
        if len(names)!=len(set(names)):raise ValueError('Duplicate key')
        return dict(items)
    def nonfinite(value):raise ValueError('Nonfinite')
    obj=json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=nonfinite)
    stack=[obj]
    while stack:
        x=stack.pop()
        if type(x)==dict:stack.extend(x.keys());stack.extend(x.values())
        elif type(x)==list:stack.extend(x)
        elif type(x)==str:
            if any(55296<=ord(c)<=57343 for c in x):raise ValueError('Surrogate')
        elif type(x)==float and not math.isfinite(x):raise ValueError('Overflow')
    if type(obj)!=dict:raise ValueError('Root')
    def pack(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')
    ctx=obj.get('@context');cs=ctx if type(ctx)==list else[ctx]
    if not 1<=len(cs)<=8 or any(type(x)!=str for x in cs)or len(pack(ctx))>1024:raise ValueError('Context')
    found=[]
    for v in (2,3):
        if any(x=='http://iiif.io/api/presentation/'+str(v)+'/context.json'or x=='https://iiif.io/api/presentation/'+str(v)+'/context.json'for x in cs):found.append(v)
    if len(found)!=1:raise ValueError('Version')
    v=found[0]
    for x in cs:
        if 'iiif.io/api/presentation/'in x and x not in ('http://iiif.io/api/presentation/'+str(v)+'/context.json','https://iiif.io/api/presentation/'+str(v)+'/context.json'):raise ValueError('Contradiction')
    idkey='@id'if v==2 else'id';typekey='@type'if v==2 else'type'
    def identifier(x):
        if type(x)!=str or not 1<=len(x)<=2048 or any(ord(c)>127 for c in x):raise ValueError('Identifier')
        return x
    def labels(item):
        if 'label'not in item:return None,[]
        x=item['label']
        if len(pack(x))>2048:raise ValueError('Label bound')
        rows=[]
        if type(x)==str:return x,[( [],x)]
        if v==3:
            if type(x)!=dict:raise ValueError('Language map')
            for k in sorted(x.keys()):
                if type(x[k])!=list:raise ValueError('Language values')
                for j,t in enumerate(x[k]):
                    if type(t)!=str:raise ValueError('Language string')
                    rows.append(([k,j],t))
        else:
            entries=x if type(x)==list else[x]
            for j,e in enumerate(entries):
                if type(e)!=dict or '@value'not in e or type(e['@value'])!=str or any(k not in ('@value','@language')for k in e)or('@language'in e and type(e['@language'])!=str):raise ValueError('V2 label')
                rows.append((([j]if type(x)==list else[])+['@value'],e['@value']))
        return x,rows
    if obj.get(typekey)!=('sc:Manifest'if v==2 else'Manifest'):raise ValueError('Manifest type')
    root=identifier(obj.get(idkey));lab,rows=labels(obj);matches=[]
    # Match Python regex's nonoverlapping ASCII grammar without regex/casefold.
    alnum='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';digits='0123456789';space=' \t\r\n'
    for path,t in rows:
        low=''.join(chr(ord(c)+32)if 'A'<=c<='Z'else c for c in t);i=0
        while i<len(t):
            if (i==0 or t[i-1]not in alnum)and low[i:i+3]=='add':
                j=i+3
                while j<len(t)and t[j]in space:j+=1
                if low[j:j+2]=='ms':
                    j+=2
                    while j<len(t)and t[j]in space:j+=1
                    end=j+5
                    if low[j:end]=='10037'and(end==len(t)or t[end]not in alnum):
                        matches.append(dict(path=path,span=[i,end],literal=t[i:end]));i=end;continue
            i+=1
    marker=bool(matches)if 'label'in obj else None
    if v==2:
        sequences=obj.get('sequences')
        if type(sequences)!=list or len(sequences)!=1 or type(sequences[0])!=dict:raise ValueError('Sequence')
        pages=sequences[0].get('canvases')
    else:pages=obj.get('items')
    if type(pages)!=list or not 1<=len(pages)<=s['canvas_cap']:raise ValueError('Inventory')
    entries=[];seen=[]
    for index,page in enumerate(pages):
        if type(page)!=dict or page.get(typekey)!=('sc:Canvas'if v==2 else'Canvas'):raise ValueError('Canvas type')
        cid=identifier(page.get(idkey))
        if cid in seen:raise ValueError('Repeated ID')
        seen.append(cid);label,_=labels(page);dims={}
        for k in ('width','height'):
            if k in page and(type(page[k])!=int or not 1<=page[k]<=10**6):raise ValueError('Dimension')
            dims[k]=page.get(k);dims[k+'_present']=k in page
        entries.append(dict(index=index,id=cid,label=label,label_present='label'in page,**dims))
    summary=dict(version=v,raw_context=ctx,raw_root_label=lab,root_label_present='label'in obj,raw_root_id=root,root_id_equals_requested=root==s['url'],shelfmark_marker=marker,marker_matches=matches,canvas_count=len(entries),dimensions_complete=all(e['width_present']and e['height_present']for e in entries),rights_field_presence={k:k in obj for k in ('rights','license','attribution','requiredStatement')})
    if len(pack(summary))>s['summary_payload_cap']:raise ValueError('Summary bound')
    return dict(status='SUPPORTED_MANIFEST_METADATA',primary=(marker if root==s['url']else False),summary=summary,canvases=entries)
