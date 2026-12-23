"""Independent source/frame and dynamic-edit selector reconstruction. No pixels."""
import json,hashlib,re
from collections import defaultdict,Counter

VIEWS=('ZL_EVA','IT_EVA')
CLOSED=('f15v','f16r','f20v','f22v','f24r','f58r','f69r','f78v','f100r','f106r','f106v','f108r','f111r')
def cj(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def edit(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        cur=[i]
        for j,y in enumerate(b,1):cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=cur
    return prev[-1]
def rebuild(rows,split,inventory):
    mapping=defaultdict(list)
    for c in inventory['canvases']:
        labels=sum(c['label'].values(),[])
        if len(labels)==1 and re.fullmatch('[0-9]+[rv]',labels[0]) and len(c['images'])==1 and c['images'][0].get('format')=='image/jpeg':
            mapping['f'+labels[0]].append(dict(url=c['images'][0]['id'],canvas_id=c['canvas_id'],width=c['width'],height=c['height']))
    images={p:x[0] for p,x in mapping.items() if len(x)==1};by=defaultdict(dict);gf={}
    for v,rs in rows.items():
        ids=set()
        for r in rs:
            assert r['source_index'] not in ids and v not in by[r['locus']];ids.add(r['source_index'])
            assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
            assert gf.setdefault(r['group'],r['fold'])==r['fold'];by[r['locus']][v]=r
    frame=[];excluded=[];counts=Counter()
    for locus,vs in sorted(by.items()):
        refs={v:dict(source_index=r['source_index'],prediction_path=r['original_prediction_path'],prediction_sha256=r['original_prediction_sha256'],evaluation_path=r['original_evaluation_path'],evaluation_sha256=r['original_evaluation_sha256']) for v,r in vs.items()}
        reason='unpaired_locus'
        if len(vs)==2:
            a,b=[vs[v] for v in VIEWS];assert all(a[k]==b[k] for k in ('page','group','fold'));packed={}
            for v,r in vs.items():
                s=list(r['stream']);cuts=list(r['cuts']);assert cuts==sorted(set(cuts)) and len(cuts)>=2 and all(0<t<len(s) for t in cuts)
                assert set(s)<=set('abcdefghijklmnopqrstuvxyz');bounds=[0]+cuts+[len(s)];words=[s[x:y] for x,y in zip(bounds,bounds[1:])]
                packed[v]=dict(**refs[v],stream=s,cuts=cuts,words=words)
            if packed[VIEWS[0]]['words']!=packed[VIEWS[1]]['words']:reason='complete_word_disagreement'
            elif a['page'] not in images:reason='no_unique_ordinary_image_mapping'
            else:
                frame.append(dict(locus=locus,page=a['page'],group=a['group'],fold=a['fold'],agreed_words=packed[VIEWS[0]]['words'],views=packed));continue
        counts[reason]+=1;excluded.append(dict(locus=locus,reason=reason,views=refs))
    pages=[]
    for page in sorted({r['page'] for r in frame}):
        lines=[r for r in frame if r['page']==page];occ=[]
        for r in lines:
            for index,letters in enumerate(r['agreed_words']):
                w=''.join(letters)
                if 4<=len(w)<=10:occ.append(dict(locus=r['locus'],index=index,word=w,page=page,group=r['group'],fold=r['fold'],source_indices={v:r['views'][v]['source_index'] for v in VIEWS}))
        pairs=[]
        if page not in CLOSED:
            for i,a in enumerate(occ):
                for b in occ[i+1:]:
                    if a['locus']==b['locus']:continue
                    x,y=a['word'],b['word'];kind='SAME' if x==y else ('DIFFERENT' if x[0]==y[0] and x[-1]==y[-1] and edit(x[1:-1],y[1:-1])==1 else None)
                    if kind:
                        aa,bb=sorted([a,b],key=lambda z:(z['locus'],z['index']));d=dict(expected_class=kind,page=page,group=aa['group'],fold=aa['fold'],a=aa,b=bb)
                        pairs.append(dict(identity=d,rank_sha256=h('E1130/pair/'+cj(d))))
        pairs.sort(key=lambda z:(z['rank_sha256'],cj(z['identity'])));chosen=[];used=set();lc=Counter();types={'SAME':set(),'DIFFERENT':set()}
        for kind in ('SAME','DIFFERENT','SAME','DIFFERENT'):
            found=False
            for p in pairs:
                d=p['identity'];ab=[d['a'],d['b']];ids={(x['locus'],x['index']) for x in ab};key=tuple(sorted(x['word'] for x in ab))
                if d['expected_class']!=kind or used&ids or any(lc[x['locus']]>1 for x in ab) or key in types[kind]:continue
                chosen.append(p);used|=ids;types[kind].add(key);lc.update(x['locus'] for x in ab);found=True;break
            if not found:break
        pages.append(dict(page=page,page_rank_sha256=h('E1130/page/'+page),image=images[page],source_excluded_known_pixels=page in CLOSED,agreed_loci=len(lines),eligible_occurrences=len(occ),candidate_pairs=pairs,selected_pairs=chosen,ready=len(chosen)==4))
    pages.sort(key=lambda z:(z['page_rank_sha256'],z['page']));ready=[p['page'] for p in pages if p['ready']]
    return dict(frame=frame,exclusions=excluded,exclusion_counts=dict(counts),paired_ordinary_loci=len(frame),known_pixel_pages=list(CLOSED),pages=pages,history_candidates=ready[:3],outcome='READY_FOR_SOURCE_HISTORY_ONLY' if ready else 'UNASSESSABLE_PANEL_SUPPORT',image_access=False,retrieval_registered=False,physical_outcome='NOT_RUN',selector='fixed greedy SAME,DIFFERENT,SAME,DIFFERENT; no backtracking')
