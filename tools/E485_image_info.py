def validate_info(info,selection):
    if not isinstance(info,dict):raise ValueError('Info object required')
    service=selection['service']
    if not isinstance(service,dict) or service.get('@context')!='http://iiif.io/api/image/2/context.json':raise ValueError('Exact declared image2service required')
    if info.get('@id')!=service.get('@id') or selection['image_url']!=service.get('@id'):raise ValueError('Service ID mismatch')
    dims=[info.get('width'),info.get('height')]
    if any(type(v) is not int or v<=0 for v in dims) or dims!=selection['image_dimensions']:raise ValueError('Frozen dimensions mismatch')
    w,h=dims
    if w*h>120000000:raise ValueError('Pixel cap')
    objects=[info]
    profile=info.get('profile',[])
    if isinstance(profile,list):objects += [v for v in profile if isinstance(v,dict)]
    for d in objects:
        for name,needed in [('maxWidth',w),('maxHeight',h),('maxArea',w*h)]:
            if name in d and (type(d[name]) is not int or d[name]<needed):raise ValueError('Full source restricted')
    return dict(info_url=service['@id']+'/info.json',image_url=service['@id']+'/full/full/0/default.jpg',dimensions=dims,decoded_pixels=w*h)
