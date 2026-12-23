"""Fixed metadata/role selection only; no image or transcription values."""
LABEL='85v and 86r (foldout)'
IMAGE='https://collections.library.yale.edu/iiif/2/1006231/full/full/0/default.jpg'
SERVICE='https://collections.library.yale.edu/iiif/2/1006231'
def select(inventory,roles):
    if roles.get('f85_f86',{}).get('split')!='train':raise ValueError('Entire foldout must remain TRAIN')
    found=[c for c in inventory['canvases'] if c.get('label',{}).get('none')==[LABEL]]
    if len(found)!=1:raise ValueError('Institutional label absent/nonunique')
    c=found[0]
    if c.get('index')!=157 or c.get('width')!=7925 or c.get('height')!=7268:raise ValueError('Fixed institutional canvas metadata changed')
    if c.get('canvas_id')!='https://collections.library.yale.edu/manifests/oid/2002046/canvas/1006231':raise ValueError('Canvas identity differs')
    if len(c.get('images',[]))!=1:raise ValueError('Unique fixed image required')
    image=c['images'][0]
    if image.get('id')!=IMAGE or image.get('width')!=7925 or image.get('height')!=7268 or image.get('format')!='image/jpeg':raise ValueError('Image identity/dimensions differ')
    if len(image.get('service',[]))!=1 or image['service'][0].get('@id')!=SERVICE:raise ValueError('Service identity differs')
    return dict(physical_group='f85_f86',role='TRAIN',canvas_index=157,canvas_id=c['canvas_id'],label=LABEL,expected_size=[7925,7268],source_image_url=IMAGE,source_info_url=SERVICE+'/info.json')
