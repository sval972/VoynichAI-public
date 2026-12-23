from pathlib import Path
import subprocess,os,hashlib,json
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from collections import Counter
work=Path("tmp/basel_1484_20261202");work.mkdir(parents=True,exist_ok=True)
scr=Path("literature/raw/MARGIN_COLUMN/mainz1484_basel.pdf")
assert hashlib.sha256(scr.read_bytes()).hexdigest()=="c3e75f645db166fb41e81b60d1a42daab36d3075e5830aa6b12cbdf16fec0b6d"
blocks=json.loads(Path("literature/notes/MAINZ_1484_VISUAL_INITIALS_2026-11-27.json").read_bytes())["blocks"]
initials={b["first"]+i:c for b in blocks for i,c in enumerate(b["latin_heading"])}
roster={n:min([m for m in initials if m!=n and initials[m]==initials[n] and initials[n]!="?"],key=lambda m:(abs(m-n),m),default=None) for n in range(2,151,4)}
(work/"roster.json").write_text(json.dumps(roster))
ys={r["n"]:r["relative_y"] for r in json.loads(Path("tmp/mainz_headings/crops.json").read_bytes())}
sample=sorted(set(roster)|set(roster.values())-{None})
print(len(roster),len(sample),flush=True)
book={}
for n in sample:
    imgfile=work/("plate%03d.jpg"%n)
    if not imgfile.exists():
        pdfpage=str(12+2*(n-1))
        subprocess.run(["pdftoppm","-f",pdfpage,"-l",pdfpage,"-scale-to","2350","-jpeg","-singlefile",str(scr),str(imgfile.with_suffix(""))],check=True)
    im=Image.open(imgfile).convert("RGB")
    w,h=im.size
    y=int(ys[n]*h)
    aa=np.array(im).astype(np.int16);r,g,b=aa.transpose(2,0,1)
    dark=((r+g+b)<3*155) | ((r-g>40)&(r-b>28)&(r>92))
    # Locate the whitespace boundary below large heading type and before small prose.
    # Omit the extreme edges where binder shadows, marginalia and scans intrude.
    extent=dark[:,int(w*.155):int(w*.735)].mean(axis=1)
    def valley(lo,hi,target):
        indices=np.arange(int(lo),int(hi)+1)
        smoothed=np.convolve(extent,np.ones(3)/3,'same')
        return int(min(indices,key=lambda i: (smoothed[i]+0.00018*abs(i-target),abs(i-target))))
    top=valley(y-.029*h,y-.008*h,y-.018*h)
    split=valley(y+.006*h,y+.031*h,y+.014*h)
    bottom=valley(split+.047*h,split+.074*h,split+.055*h)
    book[n]=[top,split,bottom,w,h]
    if n in (2,6,10):print(n,ys[n],[round((v-y)/h,3) for v in (top,split,bottom)],flush=True)
    im.close()
(work/"boxes.json").write_text(json.dumps(book))
for offset in range(0,len(sample),24):
    group=sample[offset:offset+24]
    sheet=Image.new('RGB',(780,((len(group)+3)//4)*84),'white')
    for k,n in enumerate(group):
        im=Image.open(work/("plate%03d.jpg"%n)).convert('RGB');t,s,b,w,h=book[n]
        lo=t-round(.019*h);hi=b+round(.010*h)
        cut=im.crop((round(.08*w),lo,round(.83*w),hi)).resize((170,68))
        cut=cut.filter(ImageFilter.GaussianBlur(.8))
        d=ImageDraw.Draw(cut)
        for y,colour in [(t,'blue'),(s,'lime'),(b,'purple')]:
            yy=round((y-lo)/(hi-lo)*68);d.line((0,yy,169,yy),fill=colour,width=1)
        x,y=k%4*195,k//4*84
        sheet.paste(cut,(x+21,y));ImageDraw.Draw(sheet).text((x,y+20),str(n),fill='black')
    sheet.save(work/("geometry%d.png"%offset))
