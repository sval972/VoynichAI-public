"""Save source-coordinate audit regions, with provenance and no source modification."""
import hashlib,json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
REGIONS=[('f106r','f106r_lines18_21',[320,1310,2400,1540]),('f106v','f106v_lines21_24',[480,1570,2480,1840]),('f106v','f106v_lines11_14',[490,880,2480,1150]),('f78v','f78v_top_lines',[930,280,2630,1000]),('f78v','f78v_lower_lines',[1000,2150,2670,3030])]
output=ROOT/'data/images/audit_regions'
output.mkdir(parents=True,exist_ok=True)
records=[]
for page,name,box in REGIONS:
    source=ROOT/f'data/images/yale/{page}.jpg'
    target=output/f'{name}.png'
    with Image.open(source) as img:
        assert 0<=box[0]<box[2]<=img.width and 0<=box[1]<box[3]<=img.height
        img.crop(box).save(target)
    records.append({'page':page,'name':name,'source':str(source.relative_to(ROOT)).replace('\\','/'),
         'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'box_xyxy_original_pixels':box,
         'local_path':str(target.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
         'derivation':'Exact original-pixel rectangular extraction; no enhancement or resizing.',
         'region_status':'Viewing region; locus alignment evaluated separately in audit notes.'})
(ROOT/'data/metadata/image_audit_regions.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
