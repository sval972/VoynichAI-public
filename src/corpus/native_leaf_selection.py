"""Exact retained canvas selection for a single predeclared TRAIN page."""
from urllib.parse import urlsplit
def select_leaf(candidate,inventory,split):
    if candidate['role'] not in ('Lf','Lp') or not candidate['paired_single']:raise ValueError('Not the frozen candidate class')
    group=candidate['folio_group'];page=candidate['page']
    if split[group]['split']!='train' or page not in split[group]['pages']:raise ValueError('Protected or misowned page')
    matches=[c for c in inventory['canvases'] if any(page[1:]==value for values in c['label'].values() for value in values)]
    if len(matches)!=1:raise ValueError('Exact unique canvas required')
    c=matches[0]
    if len(c['images'])!=1:raise ValueError('Unique declared image required')
    image=c['images'][0];uri=image['id'];url=urlsplit(uri)
    if url.scheme!='https' or url.netloc!='collections.library.yale.edu' or not url.path.endswith('/full/full/0/default.jpg') or url.query or url.fragment:raise ValueError('Declared source route outside scope')
    if image['format']!='image/jpeg' or image['type']!='Image':raise ValueError('Declared format outside scope')
    size=[image['width'],image['height']]
    if size!=[c['width'],c['height']] or any(not isinstance(v,int) or isinstance(v,bool) or v<=0 for v in size):raise ValueError('Dimensions ambiguous')
    return dict(candidate=candidate,canvas_index=c['index'],canvas_id=c['canvas_id'],label=c['label'],image_uri=uri,expected_dimensions=size,image_metadata=image,required_statement=inventory.get('requiredStatement'),rights=inventory.get('rights'),source_page_only=True)
