"""Read IIIF metadata without performing requests or interpreting image pixels."""
import re

def label_values(label):
    if label is None:return []
    if isinstance(label,str):return [label]
    if isinstance(label,dict):
        values=[]
        for group in label.values():
            if not isinstance(group,list) or any(not isinstance(v,str) for v in group):raise ValueError('Malformed language map')
            values.extend(group)
        return values
    raise ValueError('Unsupported label')

def parse_manifest(doc):
    if not isinstance(doc,dict):raise ValueError('Manifest object required')
    version=3 if doc.get('type')=='Manifest' else 2 if doc.get('@type') in ('sc:Manifest','Manifest') else None
    if version is None:raise ValueError('Unsupported manifest type')
    if version==2:
        sequences=doc.get('sequences')
        if not isinstance(sequences,list) or len(sequences)!=1 or not isinstance(sequences[0],dict):raise ValueError('One v2 sequence required')
        canvases=sequences[0].get('canvases')
    else:canvases=doc.get('items')
    if not isinstance(canvases,list) or any(not isinstance(c,dict) for c in canvases):raise ValueError('Canvas list required')
    records=[]
    for index,c in enumerate(canvases):
        if c.get('type',c.get('@type')) not in ('Canvas','sc:Canvas'):raise ValueError('Non-canvas item')
        ident=c.get('id',c.get('@id'))
        if not isinstance(ident,str) or not ident:raise ValueError('Canvas ID required')
        images=[];texts=[]
        if version==2:
            annotations=c.get('images',[])
            if not isinstance(annotations,list):raise ValueError('Annotation list required')
            bodies=[a.get('resource') for a in annotations if isinstance(a,dict)]
        else:
            pages=c.get('items',[])
            if not isinstance(pages,list) or any(not isinstance(p,dict) for p in pages):raise ValueError('Annotation pages required')
            bodies=[]
            for page in pages:
                annotations=page.get('items',[])
                if not isinstance(annotations,list):raise ValueError('Annotation list required')
                for a in annotations:
                    if not isinstance(a,dict):raise ValueError('Annotation object required')
                    body=a.get('body');bodies.extend(body if isinstance(body,list) else [body])
        for body in bodies:
            if body is None:continue
            if not isinstance(body,dict):raise ValueError('Annotation body object required')
            kind=body.get('type',body.get('@type'))
            if kind in ('Image','dctypes:Image'):
                images.append({k:body[k] for k in ('id','@id','type','@type','format','width','height','service') if k in body})
            elif kind in ('TextualBody','cnt:ContentAsText'):
                texts.append({k:body[k] for k in ('type','@type','value','chars','language','format') if k in body})
        records.append(dict(index=index,id=ident,label=c.get('label'),labels=label_values(c.get('label')),
                            width=c.get('width'),height=c.get('height'),image_bodies=images,text_bodies=texts))
    matches=[r['index'] for r in records if any(re.fullmatch(r'(?:f(?:ol)?\.?\s*)?106v',v.strip(),flags=re.I) for v in r['labels'])]
    return dict(version=version,manifest_id=doc.get('id',doc.get('@id')),
        manifest_label=doc.get('label'),canvases=records,
        source_statements={k:doc[k] for k in ('rights','license','attribution','requiredStatement','metadata','seeAlso','related','rendering') if k in doc},
        target_folio='106v',target_matches=matches,
        target_status='UNIQUE_METADATA_ONLY' if len(matches)==1 else 'NOTREADY',
        no_pixel_or_caption_truth_inferred=True)
