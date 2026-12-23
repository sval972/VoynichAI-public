"""Project dated source/target folios from the editorial notes and verify pinned blobs."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile

from tools.suriano_referral_intake import CACHE, NS, PIN, collect

def run():
    tree=json.loads(Path('tmp/suriano_tree.json').read_bytes())
    assert tree['sha']==PIN
    blobs={x['path']:x['sha'] for x in tree['tree']}
    groups=defaultdict(list)
    receipts=[]
    skipped=Counter()
    data=collect()
    for volume,record in data.items():
        blob=(CACHE/f'{volume:02d}.docx').read_bytes()
        assert hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==blobs[record['source']]
        receipts.append({k:record[k] for k in ('source','sha256','count')})
        root=ET.fromstring(zipfile.ZipFile(io.BytesIO(blob)).read('word/document.xml'))
        head=page=None
        for p in root.iter(NS+'p'):
            txt=''.join(t.text or '' for t in p.iter(NS+'t')).strip()
            if txt=='/START LETTER/':
                head=page=None
            if head is None and re.match(r'^\d{1,2} [A-Za-zà-ÿ]+ 16\d\d[, ]', txt):
                head=txt
            if m:=re.match(r'^/\s*(\d+[rv])\s*/',txt):
                page=m[1]
            for k in p.iter(NS+'footnoteReference'):
                i=k.get(NS+'id')
                s=record['notes'].get(i,'')
                if not re.search(r'cifr|decodif|decif',s,re.I) or not re.search(r'rimand|richiam|rinvio|segno',s,re.I):
                    continue
                m=re.search(r'a\s+c{1,2}\.\s*(\d+[rv])',s,re.I)
                if not (m and page and head):
                    skipped['unparsed_or_margin']+=1
                    continue
                groups[(volume,head)].append((i,page,m[1]))
    def num(p):
        return int(p[:-1])*2+(p[-1]=='v')
    inversions=[]
    ties=0
    edges=0
    for (v,h),rows in groups.items():
        for before,after in zip(rows,rows[1:]):
            edges+=1
            if num(before[2])>num(after[2]):
                inversions.append([v,h,before,after])
            if before[2]==after[2]:
                ties+=1
    result={'repository':'https://github.com/HuygensING/suriano','commit':PIN,
            'accessed':'2026-12-02','docx_receipts':receipts,'named_dispatches_with_addresses':len(groups),
            'located_notes':sum(map(len,groups.values())),'omitted':dict(skipped),'adjacent_references':edges,
            'same_decode_start_face':ties,'decreasing_decode_start_face':inversions,
            'groups':[{'volume':v,'heading':h,'notes':rows} for (v,h),rows in groups.items()]}
    Path('results/exploratory/20261202_suriano_addresses.json').write_text(json.dumps(result,indent=2)+'\n')
    print(len(groups),result['located_notes'],dict(skipped),edges,ties,len(inversions))
    print(ascii(inversions[:4]))
if __name__=='__main__':
    run()

