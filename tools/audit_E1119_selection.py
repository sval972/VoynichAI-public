"""Independent identity enumeration for E1119's TRAIN-only selection phase."""
import gzip,hashlib,json,re,sys,time
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def expected(records,split,manifest):
    images={};labels=Counter()
    for c in manifest['canvases']:
        text=sum(c['label'].values(),[])
        if len(text)!=1 or re.fullmatch('[0-9]+[rv]',text[0]) is None or len(c['images'])!=1:continue
        image=c['images'][0]
        if image.get('format')!='image/jpeg':continue
        p='f'+text[0];labels[p]+=1;images[p]=dict(url=image['id'],canvas_id=c['canvas_id'],width=c['width'],height=c['height'])
    images={p:v for p,v in images.items() if labels[p]==1};counts=Counter();rows={}
    for index,r in records:
        assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
        if r['view'] in ('ZL|strict-v1','IT|strict-v1'):
            key=r['locus_id'],r['view'];assert key not in rows;rows[key]=index,r
    paired=[]
    for locus in sorted({l for l,_ in rows}):
        if any((locus,w) not in rows for w in ('ZL|strict-v1','IT|strict-v1')):counts['unpaired_loci']+=1;continue
        zi,z=rows[locus,'ZL|strict-v1'];ii,it=rows[locus,'IT|strict-v1']
        assert (z['page'],z['folio_group'])==(it['page'],it['folio_group'])
        if z['tokens']!=it['tokens']:counts['token_disagreement_loci']+=1;continue
        assert len(z['tokens'])>=3
        if z['page'] not in images:counts['no_unique_ordinary_image_loci']+=1;continue
        paired.append((zi,z,ii,it))
    occurrences=[];targets=[]
    for zi,z,ii,it in paired:
        for i,letters in enumerate(z['tokens']):
            units=[tuple(z['units'][i]),tuple(it['units'][i])];word=''.join(letters);assert all(units)
            item=dict(locus=z['locus_id'],index=i,source_indices=[zi,ii],word=word,units=units,page=z['page'],group=z['folio_group'])
            occurrences.append(item)
            if i+1==len(z['tokens']) and len(word)>1 and word[-1]=='m' and all(u[-1]=='B3' for u in units):targets.append(item)
    def serialize(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'))
    def digest(s):return hashlib.sha256(s.encode()).hexdigest()
    pairs=[]
    for t in targets:
        for a in occurrences:
            if a['page']!=t['page'] or a['locus']==t['locus'] or a['word']!=t['word'][:-1]+'iin':continue
            if not all(u[-1]=='G1' for u in a['units']):continue
            if not all(u[:-1]==v[:-1] for u,v in zip(t['units'],a['units'])):continue
            assert t['group']==a['group'];ident=dict(page=t['page'],group=t['group'],base=t['word'][:-1],target=t,counterpart=a)
            pairs.append(dict(identity=ident,rank_sha256=digest('E1119/pair/'+serialize(ident))))
    pages=[]
    for p in sorted({r['identity']['page'] for r in pairs}):
        ranked=sorted((r for r in pairs if r['identity']['page']==p),key=lambda r:(r['rank_sha256'],serialize(r['identity'])))
        chosen=[];used=[]
        for r in ranked:
            t=r['identity']['target'];a=r['identity']['counterpart'];keys=[(t['locus'],t['index']),(a['locus'],a['index'])]
            if set(keys).intersection(used):continue
            chosen.append(r);used.extend(keys)
            if len(chosen)==2:break
        pages.append(dict(page=p,page_rank_sha256=digest('E1119/page/'+p),image=images[p],candidate_pairs=ranked,selected_pairs=chosen,ready=len(chosen)==2))
    pages.sort(key=lambda p:(p['page_rank_sha256'],p['page']))
    return dict(counts=dict(counts),paired_ordinary_loci=len(paired),target_occurrences=len(targets),candidate_pairs=len(pairs),pages=pages,
        history_candidates=[p['page'] for p in pages if p['ready']][:3],outcome='READY_FOR_SOURCE_HISTORY_ONLY' if any(p['ready'] for p in pages) else 'UNASSESSABLE_PAIR_SUPPORT',image_access=False)
def main():
    start=time.monotonic()
    for frozen in ('data/metadata/E1119_selection_preregistration.json','data/metadata/E1119_selection_code_freeze.json','results/E1119/selection_output_freeze.json'):
        for p,h in load(frozen)['bindings'].items():assert sha(p)==h,p
    with gzip.open(R/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as f:records=[(i,json.loads(line)) for i,line in enumerate(f)]
    value=expected(records,load('data/metadata/folio_split.json'),load('data/metadata/yale_canvases.json'))
    assert json.loads(json.dumps(value))==load('results/E1119/selection.json')
    assert time.monotonic()-start<60
    with (R/'results/E1119/selection_audit.json').open('x',encoding='utf-8') as f:json.dump(dict(identity_enumeration_PASS=True,seconds=time.monotonic()-start,history_candidates=value['history_candidates'],image_access=False),f,indent=2);f.write('\n')
    print('E1119 selection independent audit PASS',value['outcome'],value['history_candidates'])
if __name__=='__main__':main()
