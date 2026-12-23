"""Extract published code columns only, excluding corpus-frequency columns."""
import json
from pathlib import Path
import re
import pdfplumber

def main():
    rows = []
    with pdfplumber.open('data/raw/E008_sources/STA1_def.pdf') as pdf:
        for n,p in enumerate(pdf.pages[1:], start=2):
            # Counts are to the right of the four encoding columns and never used.
            words=p.crop((45,60,340,p.height-30)).extract_words()
            headers = [w for w in words if w['text']=='STA' and w['x0']<110]
            if len(headers)!=1:
                continue
            h=headers[0]['top']
            heads = [w for w in words if abs(w['top']-h)<1]
            codes = [w for w in heads if w['text'] in ('Eva','v101')]
            if len(codes)<3:
                continue
            centers=[(w['x0']+w['x1'])/2 for w in codes]
            for w in words:
                if not (w['top']>h+5 and w['x0']<110 and re.fullmatch('[A-Z][0-9a-z]',w['text'])):
                    continue
                cells=[]
                for center in centers[:2]:
                    ws = [q['text'] for q in words if abs(q['top']-w['top'])<=2 and abs((q['x0']+q['x1'])/2-center)<14]
                    cells.append(' '.join(ws))
                if cells[1] and re.fullmatch('[A-Za-z0-9]|[()!%]',cells[1]):
                    rows.append([n,w['text'],*cells])
    Path('tmp/reeds_chart_columns.json').write_text(json.dumps(rows))
    print(ascii([r for r in rows if r[-1] in '7CpjzdA(Y5%SW!Zb3']))
if __name__=='__main__':
    main()

