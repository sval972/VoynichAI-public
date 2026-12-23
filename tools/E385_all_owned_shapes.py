"""Keep every supplied-owner pixel; old single-major extractor remains unchanged."""
def source_ledger(record,cells):
    if record['connectivity']!=8:raise ValueError('Frozen8connectivity required')
    width,height=record['band_size']
    if any(type(v) is not int or v<1 for v in (width,height)):raise ValueError('Positive integer dimensions required')
    labels=[c['id'].removeprefix('key_') for c in cells]
    if len(labels)!=len(set(labels)):raise ValueError('Duplicate supplied identity')
    per=[[] for c in cells];unknown=[];allpixels=set()
    for index,e in enumerate(record['all_global_components']):
        comp=e['component'];pixels=comp['pixels'];area=comp['area'];owner=e['owner']
        if type(area) is not int or area<1 or len(pixels)!=area or len(set(pixels))!=area:raise ValueError('Exact component area/membership required')
        if any(type(p) is not int or not 0<=p<width*height for p in pixels):raise ValueError('Exact bounded pixel membership required')
        if allpixels.intersection(pixels):raise ValueError('Overlapping global components')
        allpixels.update(pixels)
        if owner is not None and (type(owner) is not int or not 0<=owner<len(cells)):raise ValueError('Unknown or bounded owner required')
        item=dict(source_list_index=index,original_component_index=e.get('component_index'),area=area,pixels=list(pixels))
        if owner is None:unknown.append(item)
        else:per[owner].append(item)
    entries=[]
    for label,components in zip(labels,per):
        majors=[c for c in components if c['area']>=12]
        if len(majors)!=1:raise ValueError('One supplied major component required; all smaller ones still retained')
        pixels=sorted(p for c in components for p in c['pixels'])
        entries.append(dict(label=label,components=components,pixels=pixels,major_component_indices=[c['source_list_index'] for c in majors],small_component_indices=[c['source_list_index'] for c in components if c['area']<12],small_pixels=sum(c['area'] for c in components if c['area']<12)))
    return dict(band_size=[width,height],entries=entries,unknown_owner_components=unknown,all_foreground_pixels=sorted(allpixels),all_small_owned_components_retained=True)
def extract_templates(record,cells):
    ledger=source_ledger(record,cells);width,height=ledger['band_size']
    return {e['label']:[(p%width,p//width) for p in e['pixels']] for e in ledger['entries']}
