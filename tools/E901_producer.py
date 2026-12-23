"""Recorded metadata only; does not open images or text bodies."""
def evaluate(d, hashes):
    checks={}
    try:
        split,yale,reg,exp,reuse,acq,val,seal=[d[k] for k in
            ('split','yale','registration','exposure','reuse','acquisition','validation','seal')]
        owners=[g for g,v in split.items() if 'f16r' in v['pages']]
        checks['unique_physical_owner']=owners==['f16'] and split['f16']['pages'].count('f16r')==1
        checks['ledger_train']=split['f16']['split']=='train'
        selected=[x for x in reg['selected'] if x['page']=='f16r']
        acquired=[x for x in acq['images'] if x['page']=='f16r']
        canvases=[x for x in yale['canvases'] if x['label']=={'none':['16r']}]
        checks['unique_registration']=len(selected)==1
        checks['unique_acquisition']=len(acquired)==1
        checks['unique_canvas_label']=len(canvases)==1
        if not all(checks.values()):return dict(status='NOT_READY',checks=checks,facts=None)
        s,a,c=selected[0],acquired[0],canvases[0]
        cid='https://collections.library.yale.edu/manifests/oid/2002046/canvas/1006104'
        url='https://collections.library.yale.edu/iiif/2/1006104/full/full/0/default.jpg'
        image='data/images/E124/originals/f16r.jpg'
        checks['recorded_train']=s['split']==a['split']=='train'
        checks['exact_canvas']=s['canvas']['canvas_id']==a['canvas_id']==c['canvas_id']==cid
        checks['exact_label']=s['canvas']['label']==a['label']==c['label']=={'none':['16r']}
        checks['one_registered_image']=len(s['canvas']['images'])==len(c['images'])==1
        checks['exact_url']=s['canvas']['images'][0]['id']==c['images'][0]['id']==a['url']==a['resolved_url']==url
        checks['dimensions']=a['dimensions']==[2658,3758] and all(
            x['width']==2658 and x['height']==3758 for x in (s['canvas'],c,c['images'][0],s['canvas']['images'][0]))
        digest=a['sha256']
        checks['recorded_bytes']=type(a['bytes'])is int and a['bytes']>0 and a['status']==200
        checks['recorded_path']=a['path']==image
        checks['three_recorded_image_digests']=len(digest)==64 and all(x in '0123456789abcdef' for x in digest) and seal['hashes'][image]==reuse['inputs'][image]==digest
        checks['old_manifest_digest']=yale['manifest_sha256']==reg['inputs']['data/raw/metadata/yale_2002046_manifest.json']
        checks['split_and_canvas_metadata_hashes']=all(hashes[p]==reg['inputs'][p] for p in
            ['data/metadata/folio_split.json','data/metadata/yale_canvases.json'])
        paths=['data/metadata/E124_preregistration.json','data/metadata/E124_visual_exposure.json',
            'results/E124/v1/acquisition.json','results/E124/v1/validation.json']
        checks['sealed_metadata_hashes']=seal['status']=='pass' and all(hashes[p]==seal['hashes'][p] for p in paths)
        checks['primed_discovery']=exp['public_discovery_not_pristine_confirmation']is True and 'f16r'in exp['selected_pages'] and exp['all_selected_training']is True and exp['main_holdout_used']is False and exp['botanical_identity_assessed']is False
        checks['old_validation_pass']=val['status'].lower()=='pass' and val['main_holdout_used']is False
        checks['rights_unchanged_unknown']=yale['rights']is reg['rights']is a['rights']is None
        facts=dict(page='f16r',physical_group='f16',split=split['f16']['split'],canvas_id=c['canvas_id'],
            image_path=a['path'],recorded_image_SHA256=digest,recorded_image_bytes=a['bytes'],
            recorded_dimensions=a['dimensions'],rights='UNKNOWN',public_discovery_primed=True,
            current_raw_frame_identity='NOT_RECHECKED',semantic_anchor='NOT_ESTABLISHED')
        return dict(status='RECORDED_METADATA_CONSISTENT_ONLY' if all(checks.values()) else 'NOT_READY',checks=checks,facts=facts)
    except (KeyError,TypeError,ValueError,IndexError,AttributeError) as e:
        return dict(status='NOT_READY',checks=checks,facts=None,error_type=type(e).__name__)
