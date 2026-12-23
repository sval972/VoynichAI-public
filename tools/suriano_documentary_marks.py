"""Post-observation documentary detail views. These positions never enter the held matcher."""
from pathlib import Path
import json
from PIL import Image, ImageDraw

# Centers measured on narrow, word-masked strips after the frozen held run.
ORIGIN = {'034v':(.09,.244),'038r':(.055,.168),'080r':(.06,.20),'081r':(.055,.185),
          '084r':(.065,.18),'082r':(.075,.232),'082v':(.18,.325),'083r':(.08,.235)}
ROWS=[
    (('034v',9,151),('038r',29,15)),
    (('034v',53,455),('038r',20,273)),
    (('080r',28,257),('082r',37,70)),
    (('081r',38,85),('082v',50,161)),
    (('081r',38,273),('082v',50,259)),
    (('084r',24,127),('083r',30,264)),
]
def main():
    ledger=[]
    board=Image.new('RGB',(450,375),'white')
    draw=ImageDraw.Draw(board)
    for i,row in enumerate(ROWS):
        items=[]
        for j,(p,cx,cy) in enumerate(row):
            im=Image.open(Path('literature/raw/SURIANO_NOTES')/f'page_03_{p}.jpg')
            w,h=im.size
            a,b=ORIGIN[p]
            scale=min(138/((b-a)*w),490/(.87*h))
            x,y=round(a*w+cx/scale),round(.06*h+cy/scale)
            box=x-44,y-35,x+45,y+36
            col=(i//3)*2+j
            top=(i%3)*125
            board.paste(im.crop(box),(112*col,top+22))
            draw.text((112*col,top+4),f'{i+1}   f.{p}',fill='black')
            items.append({'face':p,'xyxy_on_1200':box})
        ledger.append(items)
    Path('results/exploratory/20261202_suriano_documentary_marks.json').write_text(json.dumps(ledger,indent=2)+'\n')
    board.save('results/exploratory/20261202_suriano_documentary_marks.png')
if __name__=='__main__':
    main()

