"""Fixed folio-label selector B; manual label/HTTPS scan, no A import."""
import json
from tools.E1079_projection_B import inspect as profile
def inspect(raw,s):
    baseline=profile(raw,s)
    if baseline['primary']is not True or baseline['summary']['version']!=3:raise ValueError('Bound profile')
    doc=json.loads(raw.decode('utf8'));inventory=[];indices=[];complete=True
    def match(t):
        x=''.join(chr(ord(c)+32)if 'A'<=c<='Z'else c for c in t);pos=0
        if x.startswith('f'):
            pos=1
            if pos<len(x)and x[pos]=='.':pos+=1
            while pos<len(x)and x[pos]in ' \t':pos+=1
        while pos<len(x)and x[pos]=='0':pos+=1
        number=s['number']
        if x[pos:pos+len(number)]!=number:return False
        pos+=len(number)
        while pos<len(x)and x[pos]in ' \t':pos+=1
        return x[pos:]==s['side']
    for item in baseline['canvases']:
        original=item['label'];texts=[]
        if type(original)==str:texts.append(([],original))
        elif type(original)==dict:
            for lang in sorted(original):
                for number,text in enumerate(original[lang]):texts.append(([lang,number],text))
        decisions=[]
        for path,text in texts:
            if match(text):decisions.append(dict(path=path,span=[0,len(text)],literal=text))
        inventory.append(dict(item,label_matches=decisions))
        if decisions:indices.append(item['index'])
        if not item['label_present']:complete=False
    rights=doc.get('rights')
    if len(json.dumps(rights,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii'))>2048:raise ValueError('Rights bound')
    state='AMBIGUOUS_LABEL';answer=None;selected=None
    if len(indices)==0:state='NO_COMPLETE_LABEL_MATCH'if complete else'LABEL_INVENTORY_HAS_MISSING';answer=False if complete else None
    if len(indices)==1:
        index=indices[0];original=doc['items'][index];c=baseline['canvases'][index]
        def validid(x):return type(x)==str and 1<=len(x)<=2048 and all(ord(ch)<128 for ch in x)
        def https(x):
            if not validid(x):return False
            if any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~:/?[]@!$&'()*+,;=%-"for ch in x):return False
            # urllib permits scheme case and normalizes it; validate same literal
            # URI components without constructing or following a URL.
            scheme,sep,tail=x.partition('://')
            if scheme.lower()!='https'or not sep or '#'in tail:return False
            authority=tail.split('/',1)[0].split('?',1)[0]
            if not authority or '@'in authority:return False
            # Bracketed hosts/ports require strict lexical validity as urlsplit.
            if authority.startswith('['):
                close=authority.find(']')
                if close<2:return False
                import ipaddress
                try:ipaddress.ip_address(authority[1:close])
                except ValueError:return False
                tailport=authority[close+1:]
                if tailport and not tailport.startswith(':'):return False
                port=tailport[1:]if tailport else''
            else:
                if '['in authority or ']'in authority or authority.count(':')>1:return False
                host,colon,port=authority.partition(':')
                if not host or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~!$&'()*+,;=%-"for ch in host):return False
            if port and(not port.isascii()or not port.isdigit()or int(port)>65535):return False
            return True
        try:
            pp=original.get('items')
            if type(pp)!=list or len(pp)!=1 or type(pp[0])!=dict or pp[0].get('type')!='AnnotationPage':raise ValueError('Page')
            page=pp[0]
            if 'id'in page and not validid(page['id']):raise ValueError('Page ID')
            aa=page.get('items')
            if type(aa)!=list or len(aa)!=1 or type(aa[0])!=dict:raise ValueError('Annotation count')
            ann=aa[0]
            if ann.get('type')!='Annotation'or ann.get('motivation')!='painting'or type(ann.get('target'))!=str or ann['target']!=c['id']:raise ValueError('Painting')
            if 'id'in ann and not validid(ann['id']):raise ValueError('Annotation ID')
            b=ann.get('body')
            if type(b)!=dict or b.get('type')!='Image'or b.get('format')!='image/jpeg'or not https(b.get('id')):raise ValueError('Image')
            for key in ('width','height'):
                if key in b and(type(b[key])!=int or not 1<=b[key]<=1000000):raise ValueError('Dimension')
            selected=dict(canvas=c,matching_labels=inventory[index]['label_matches'],annotation_page_count=len(pp),annotation_count=len(aa),annotation_page_id=page.get('id'),annotation_page_id_present='id'in page,annotation_id=ann.get('id'),annotation_id_present='id'in ann,annotation_type=ann['type'],motivation=ann['motivation'],target=ann['target'],image_body_id=b['id'],image_body_type=b['type'],image_body_format=b['format'],image_body_width=b.get('width'),image_body_width_present='width'in b,image_body_height=b.get('height'),image_body_height_present='height'in b)
            state='UNIQUE_LABEL_EXPLICIT_IMAGE_POINTER';answer=True
        except (ValueError,TypeError):state='UNSUPPORTED_PAINTING_PROFILE';answer=None
    summary=dict(target_folio=s['target_folio'],canvas_count=len(inventory),all_canvas_labels_present=complete,matching_canvas_count=len(indices),selected=selected,root_rights=rights,root_rights_present='rights'in doc)
    if len(json.dumps(summary,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii'))>s['summary_payload_cap']:raise ValueError('Projection bound')
    return dict(status=state,primary=answer,summary=summary,canvas_label_ledger=inventory)
