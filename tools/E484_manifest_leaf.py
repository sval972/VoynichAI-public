def select_leaf(manifest,label):
    if not isinstance(manifest,dict) or not isinstance(label,str):raise ValueError('Typed manifest and exact label required')
    if manifest.get('type')=='Manifest':
        version=3;canvases=manifest.get('items',[])
        def canvas_label(c):
            d=c.get('label',{})
            if not isinstance(d,dict):return None
            vals=[s for v in d.values() if isinstance(v,list) for s in v]
            return vals[0] if len(vals)==1 and isinstance(vals[0],str) else None
    elif manifest.get('@type')=='sc:Manifest':
        version=2;seq=manifest.get('sequences',[])
        if len(seq)!=1:raise ValueError('Single sequence required')
        canvases=seq[0].get('canvases',[])
        def canvas_label(c):return c.get('label')
    else:raise ValueError('Unsupported manifest type')
    if not isinstance(canvases,list):raise ValueError('Canvas list required')
    matches=[(i,c) for i,c in enumerate(canvases) if canvas_label(c)==label]
    if len(matches)!=1:raise ValueError('Exact unique label required')
    i,c=matches[0]
    if version==2:
        annotations=c.get('images',[])
        if len(annotations)!=1:raise ValueError('One image annotation required')
        body=annotations[0].get('resource');urlkey='@id';typekey='@type';imagetype='dctypes:Image'
    else:
        pages=c.get('items',[])
        if len(pages)!=1 or len(pages[0].get('items',[]))!=1:raise ValueError('One painting annotation required')
        annotation=pages[0]['items'][0]
        if annotation.get('motivation')!='painting':raise ValueError('Painting required')
        body=annotation.get('body');urlkey='id';typekey='type';imagetype='Image'
    if not isinstance(body,dict) or body.get(typekey)!=imagetype:raise ValueError('Single image body required')
    from urllib.parse import urlsplit
    url=body.get(urlkey);u=urlsplit(url) if isinstance(url,str) else None
    if u is None or u.scheme!='https' or not u.hostname or u.username or u.password or u.fragment:raise ValueError('Direct HTTPS image route required')
    for obj in [c,body]:
        if any(type(obj.get(k)) is not int or obj[k]<=0 for k in ['width','height']):raise ValueError('Positive integer dimensions required')
    return dict(version=version,canvas_count=len(canvases),canvas_ordinal=i,canvas_id=c.get(urlkey),label=label,image_url=url,canvas_dimensions=[c['width'],c['height']],image_dimensions=[body['width'],body['height']],format=body.get('format'),service=body.get('service'),license=manifest.get('license',manifest.get('rights')),attribution=manifest.get('attribution',manifest.get('requiredStatement')))
