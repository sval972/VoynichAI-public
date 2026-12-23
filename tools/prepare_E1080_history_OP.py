"""Source identity and already-seen catalogue locator bindings, no new label or image selection."""
from pathlib import Path
import sys,subprocess,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1074_partial_preservation import check
assert check()
for scope in ['E1078','E1079']:
    for phase in ['closure','reading_return']:
        g=read('logs/storage_resume_2026_10_03/OP_'+scope+'_'+phase+'_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']
acq=read('results/E1079/v1/acquisition.json');entity=acq['entity'];assert acq['body_status']=='COMPLETE'and entity is not None and sha(entity['path'])==entity['sha256']and(R/entity['path']).stat().st_size==entity['retained_bytes']
subprocess.run([sys.executable,'-B','-X','utf8','tools/lookup_source_history.py','--url',read('data/metadata/E1079_input_spec.json')['url'],'--sha256',entity['sha256'],'--output','data/metadata/E1080_cached_manifest_source_history.json'],cwd=R,check=True)
original='results/E1078/v1/raw/return_value.json';text=read(original);assert type(text)is str;data=text.encode('utf8');rows=[]
for key,known in [('FIRST_POEM_SPREAD',"ff. 1v-2r: 'Agrippa'"),('ENGLISH_VERSO_ASSIGNMENT','English (ff. 1v,'),('CHARACTERY_RECTO_ASSIGNMENT','charactery (ff. 2r,')]:
    spans=[];start=0
    while True:
        at=text.find(known,start)
        if at<0:break
        end=at+len(known);spans.append([at,end]);start=end
    b=known.encode('utf8');bspans=[];start=0
    while True:
        at=data.find(b,start)
        if at<0:break
        bspans.append([at,at+len(b)]);start=at+len(b)
    assert len(spans)==len(bspans)==2
    assert [[len(text[:a].encode('utf8')),len(text[:b].encode('utf8'))]for a,b in spans]==bspans
    rows.append(dict(role=key,known_literal_SHA256=hashlib.sha256(known.encode('utf8')).hexdigest(),Unicode_scalar_spans=spans,UTF8_byte_spans=bspans,two_repeated_windows_not_independent=True))
write('data/metadata/E1080_known_catalogue_locator_binding.json',dict(utc=now(),source=original,source_SHA256=sha(original),known_already_seen_locators_only=True,bindings=rows,first_poem_catalogue_label='Agrippa',ENGLISH_target_folio='1v',CHARACTERY_target_folio='2r',physical_folio_or_word_identity_verified=False,raw_source_prose_not_human_replayed=True,new_manifest_label_annotation_or_image_pointer_inspection=False,new_source_requests=0,new_image_views=0))
print('E1080 exact cached metadata URL/SHAhistory and already-seen first-pair catalogue locator bindings preserved; no new labels/pointers/pixels read.')
