"""Create identified viewing derivatives; never modify source images."""
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
output=ROOT/'data/images/previews'
output.mkdir(parents=True,exist_ok=True)
for page in ['f106r','f106v','f78v']:
    with Image.open(ROOT/f'data/images/yale/{page}.jpg') as img:
        width=1000
        img.resize((width,round(img.height*width/img.width)),Image.Resampling.LANCZOS).save(output/f'{page}_1000.jpg',quality=82)
print('Three project-local reduced previews written; originals unchanged.')
