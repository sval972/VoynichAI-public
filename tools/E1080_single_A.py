"""Fixed folio-label selector A; source paths and annotation profile, no image access."""
import json,re,urllib.parse
from tools.E1079_projection_A import inspect as profile
def inspect(raw,s):
    base=profile(raw,s);assert base['primary']is True and base['summary']['version']==3
    obj=json.loads(raw);rows=[];targets=[];all_present=True
    for c in base['canvases']:
        lab=c['label'];strings=[]
        if type(lab)is str:strings=[([],lab)]
        elif type(lab)is dict:strings=[([k,j],v)for k in sorted(lab)for j,v in enumerate(lab[k])]
        matches=[dict(path=p,span=[0,len(t)],literal=t)for p,t in strings if re.fullmatch(s['full_label_pattern'],t,re.I|re.ASCII)]
        row=dict(c,label_matches=matches);rows.append(row);all_present=all_present and c['label_present']
        if matches:targets.append(c['index'])
    rights=obj.get('rights');assert len(json.dumps(rights,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii'))<=2048
    selected=None;status='AMBIGUOUS_LABEL';primary=None
    if not targets:status='NO_COMPLETE_LABEL_MATCH'if all_present else'LABEL_INVENTORY_HAS_MISSING';primary=False if all_present else None
    elif len(targets)==1:
        index=targets[0];canvas=obj['items'][index];metadata=base['canvases'][index]
        def ident(x):assert type(x)is str and 0<len(x)<=2048 and x.isascii();return x
        try:
            pages=canvas.get('items');assert type(pages)is list and len(pages)==1;page=pages[0];assert type(page)is dict and page.get('type')=='AnnotationPage'
            if 'id'in page:ident(page['id'])
            annotations=page.get('items');assert type(annotations)is list and len(annotations)==1;ann=annotations[0];assert type(ann)is dict and ann.get('type')=='Annotation'and ann.get('motivation')=='painting'and ann.get('target')==metadata['id']
            if 'id'in ann:ident(ann['id'])
            body=ann.get('body');assert type(body)is dict and body.get('type')=='Image'and body.get('format')=='image/jpeg';uri=ident(body.get('id'));assert all(ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~:/?[]@!$&'()*+,;=%-"for ch in uri);u=urllib.parse.urlsplit(uri);assert u.scheme=='https'and u.hostname and u.username is None and u.password is None and '#'not in uri
            if u.port is not None:assert 0<=u.port<=65535
            if u.netloc.startswith('['):
                import ipaddress
                ipaddress.ip_address(u.hostname)
            else:assert re.fullmatch(r"[A-Za-z0-9._~!$&'()*+,;=%-]+(?::[0-9]*)?",u.netloc,re.ASCII)
            for key in ['width','height']:
                if key in body:assert type(body[key])is int and 1<=body[key]<=1000000
            selected=dict(canvas=metadata,matching_labels=rows[index]['label_matches'],annotation_page_count=1,annotation_count=1,annotation_page_id=page.get('id'),annotation_page_id_present='id'in page,annotation_id=ann.get('id'),annotation_id_present='id'in ann,annotation_type=ann['type'],motivation=ann['motivation'],target=ann['target'],image_body_id=uri,image_body_type=body['type'],image_body_format=body['format'],image_body_width=body.get('width'),image_body_width_present='width'in body,image_body_height=body.get('height'),image_body_height_present='height'in body)
            status='UNIQUE_LABEL_EXPLICIT_IMAGE_POINTER';primary=True
        except (AssertionError,ValueError,TypeError):status='UNSUPPORTED_PAINTING_PROFILE';primary=None
    summary=dict(target_folio=s['target_folio'],canvas_count=len(rows),all_canvas_labels_present=all_present,matching_canvas_count=len(targets),selected=selected,root_rights=rights,root_rights_present='rights'in obj)
    assert len(json.dumps(summary,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii'))<=s['summary_payload_cap']
    return dict(status=status,primary=primary,summary=summary,canvas_label_ledger=rows)
