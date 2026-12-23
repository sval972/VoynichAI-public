from pathlib import Path
from datetime import datetime,timezone
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

def main():
    for f in ['LR094_preregistration','LR094_code_freeze','LR094_output_freeze','LR094_audit_code_freeze']:
        verify_bindings(load('data/metadata/'+f+'.json')['bindings'])
    raw=Path('data/raw/external_metadata/LR094');out=Path('results/LR094/v1')
    receipt=load(raw/'receipt.json');assert receipt==load(out/'run_receipt.json')
    assert receipt['get_attempts']==1 and receipt['fixtures']>=10 and receipt['no_image_request']
    assert sha(raw/'body.bin')==receipt['sha256'] and (raw/'body.bin').stat().st_size==receipt['bytes']
    if not receipt['parsed_successfully']:
        dump(out/'independent_audit.json',dict(all_complete=True,successful_metadata=False,receipt_preserved=True,
            body_sha256=receipt['sha256'],no_retry=True,no_pixels=True));return
    doc=json.loads((raw/'body.bin').read_bytes());saved=load(out/'manifest_metadata.json')
    assert receipt['status']==200 and receipt['bytes']==int(receipt['headers']['Content-Length'])
    assert doc['type']=='Manifest' and saved['version']==3
    assert saved['manifest_id']==doc['id'] and saved['manifest_label']==doc['label']
    assert saved['source_statements']=={k:v for k,v in doc.items() if k in {'rights','license','attribution','requiredStatement','metadata','seeAlso','related','rendering'}}
    canvas_records=[];extra=[];matches=[];image_count=0;text_count=0
    for index,c in enumerate(doc['items']):
        assert c['type']=='Canvas' and not c.get('annotations')
        lab=c.get('label');labels=[]
        if isinstance(lab,str):labels=[lab]
        elif isinstance(lab,dict):
            for language,texts in lab.items():assert isinstance(texts,list) and all(isinstance(t,str) for t in texts);labels+=texts
        else:assert lab is None
        if any(re.fullmatch(r'(?:f(?:ol)?\.?\s*)?106v',v.strip(),re.IGNORECASE) for v in labels):matches.append(index)
        images=[];texts=[]
        for page in c.get('items',[]):
            for annotation in page.get('items',[]):
                bodies=annotation['body'] if isinstance(annotation['body'],list) else [annotation['body']]
                for body in bodies:
                    if body.get('type',body.get('@type')) in {'Image','dctypes:Image'}:
                        images.append({k:v for k,v in body.items() if k in {'id','@id','type','@type','format','width','height','service'}})
                    elif body.get('type',body.get('@type')) in {'TextualBody','cnt:ContentAsText'}:
                        texts.append({k:v for k,v in body.items() if k in {'type','@type','value','chars','language','format'}})
                    else:raise AssertionError('Unreviewed annotation body')
        image_count+=len(images);text_count+=len(texts)
        canvas_records.append(dict(index=index,id=c['id'],label=lab,labels=labels,width=c.get('width'),height=c.get('height'),image_bodies=images,text_bodies=texts))
        extra.append(dict(index=index,canvas_id=c['id'],metadata=c.get('metadata')))
    assert canvas_records==saved['canvases'] and matches==saved['target_matches']
    assert saved['target_status']==('UNIQUE_METADATA_ONLY' if len(matches)==1 else 'NOTREADY')
    dump(out/'all_canvas_metadata_supplement.json',extra)
    dump(out/'independent_audit.json',dict(all_complete=True,successful_metadata=True,
        utc=datetime.now(timezone.utc).isoformat(),raw_bytes=receipt['bytes'],raw_sha256=receipt['sha256'],
        canvases_verified=len(canvas_records),image_body_pointers=image_count,text_body_annotations=text_count,
        unique_target_index=matches[0] if len(matches)==1 else None,
        all_source_labels_dimensions_services_match=True,all_canvas_metadata_retained=True,
        outside_painting_annotations_present=False,no_pixels=True,no_caption_or_species_truth=True,
        parser_scope_limitation='v3 additional canvas annotations would require separate qualification; none present in this source'))
    print(load(out/'independent_audit.json'))

if __name__=='__main__':main()
