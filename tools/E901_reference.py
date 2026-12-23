"""Separate implementation, no producer imports or image/body access."""
def evaluate(records, digests):
    gates={}
    try:
        ledger=records['split']; registrations=records['registration']; catalog=records['yale']
        receipt=records['acquisition']; exposure=records['exposure']; prior=records['reuse']
        preserved=records['seal']; verification=records['validation']
        owning=[]
        occurrences=0
        for group,row in ledger.items():
            for page in row['pages']:
                if page=='f16r':owning.append(group);occurrences+=1
        gates['physical_ownership']=occurrences==1 and owning==['f16']
        gates['current_role']=ledger['f16']['split']=='train'
        sr=list(filter(lambda row:row.get('page')=='f16r',registrations['selected']))
        ar=list(filter(lambda row:row.get('page')=='f16r',receipt['images']))
        cr=[]
        for row in catalog['canvases']:
            if row.get('label')==dict(none=['16r']):cr.append(row)
        gates['unique_records']=(len(sr),len(ar),len(cr))==(1,1,1)
        if not all(gates.values()):return {'status':'NOT_READY','checks':gates,'facts':None}
        rr=sr[0]; aa=ar[0]; cc=cr[0]
        gates['saved_roles']=[rr['split'],aa['split']]==['train','train']
        frame='https://collections.library.yale.edu/manifests/oid/2002046/canvas/1006104'
        gates['frame_equality']=set([rr['canvas']['canvas_id'],aa['canvas_id'],cc['canvas_id']])=={frame}
        gates['labels']=all(z==dict(none=['16r']) for z in [rr['canvas']['label'],aa['label'],cc['label']])
        gates['single_image_rows']=len(rr['canvas']['images'])==1 and len(cc['images'])==1
        image_rows=rr['canvas']['images']+cc['images']
        endpoint='https://collections.library.yale.edu/iiif/2/1006104/full/full/0/default.jpg'
        endpoints=[aa['url'],aa['resolved_url']]+[x['id'] for x in image_rows]
        gates['endpoint_equality']=all(u==endpoint for u in endpoints)
        dimensions=[(x['width'],x['height']) for x in image_rows+[rr['canvas'],cc]]
        gates['frame_dimensions']=aa['dimensions']==[2658,3758] and dimensions==[(2658,3758)]*4
        gates['received_metadata']=isinstance(aa['bytes'],int) and not isinstance(aa['bytes'],bool) and aa['bytes']>0 and aa['status']==200
        path='data/images/E124/originals/f16r.jpg'; code=aa['sha256']
        gates['path_identity']=aa['path']==path
        gates['image_hash_record_equality']=isinstance(code,str) and len(code)==64 and set(code)<=set('0123456789abcdef') and preserved['hashes'][path]==code and prior['inputs'][path]==code
        gates['manifest_hash_record']=catalog['manifest_sha256']==registrations['inputs']['data/raw/metadata/yale_2002046_manifest.json']
        gates['old_input_hashes']=True
        for p in ['data/metadata/folio_split.json','data/metadata/yale_canvases.json']:
            if digests[p]!=registrations['inputs'][p]:gates['old_input_hashes']=False
        gates['old_seal_metadata']=preserved['status']=='pass'
        for p in ['results/E124/v1/acquisition.json','results/E124/v1/validation.json',
                  'data/metadata/E124_visual_exposure.json','data/metadata/E124_preregistration.json']:
            if digests[p]!=preserved['hashes'][p]:gates['old_seal_metadata']=False
        gates['exposure_disclosed']=(exposure['public_discovery_not_pristine_confirmation'] is True and
            exposure['main_holdout_used'] is False and exposure['botanical_identity_assessed'] is False and
            exposure['all_selected_training'] is True and 'f16r' in exposure['selected_pages'])
        gates['historic_verification']=verification['status'].casefold()=='pass' and verification['main_holdout_used'] is False
        gates['rights_unresolved']=all(x is None for x in [catalog['rights'],registrations['rights'],aa['rights']])
        facts={'page':'f16r','physical_group':'f16','split':ledger['f16']['split'],
            'canvas_id':cc['canvas_id'],'image_path':aa['path'],'recorded_image_SHA256':code,
            'recorded_image_bytes':aa['bytes'],'recorded_dimensions':aa['dimensions'],
            'rights':'UNKNOWN','public_discovery_primed':True,
            'current_raw_frame_identity':'NOT_RECHECKED','semantic_anchor':'NOT_ESTABLISHED'}
        return {'status':'RECORDED_METADATA_CONSISTENT_ONLY' if all(gates.values()) else 'NOT_READY','checks':gates,'facts':facts}
    except (KeyError,TypeError,ValueError,IndexError,AttributeError) as error:
        return {'status':'NOT_READY','checks':gates,'facts':None,'error_type':type(error).__name__}
