"""E1130 source-only wholeform panel selection; no image/network operations."""
import hashlib,json
from collections import Counter,defaultdict
from src.statistics.space_pressure_selection import image_map
from src.statistics.count_free_gaps import checked_cuts
VIEWS=('ZL_EVA','IT_EVA');GLYPHS=set('abcdefghijklmnopqrstuvxyz')
KNOWN_PIXEL_PAGES=('f15v','f16r','f20v','f22v','f24r','f58r','f69r','f78v','f100r','f106r','f106v','f108r','f111r')
CLASSES=('SAME','DIFFERENT','SAME','DIFFERENT')
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def digest(x):return hashlib.sha256(x.encode()).hexdigest()
def one_edit(a,b):
    if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))==1
    if abs(len(a)-len(b))!=1:return False
    if len(a)>len(b):a,b=b,a
    return any(a==b[:i]+b[i+1:] for i in range(len(b)))
def internal_one_edit(a,b):return a!=b and a[0]==b[0] and a[-1]==b[-1] and one_edit(a[1:-1],b[1:-1])
def source_view(row):
    stream=tuple(row['stream']);cuts=checked_cuts(row['cuts'],len(stream));bounds=(0,*cuts,len(stream))
    if not stream or not set(stream)<=GLYPHS or len(cuts)<2:raise ValueError('Original eligible supported TRAINline required')
    words=[list(stream[a:b]) for a,b in zip(bounds,bounds[1:])]
    return dict(source_index=row['source_index'],stream=list(stream),cuts=list(cuts),words=words,
        prediction_path=row['original_prediction_path'],prediction_sha256=row['original_prediction_sha256'],
        evaluation_path=row['original_evaluation_path'],evaluation_sha256=row['original_evaluation_sha256'])
def pair_identity(a,b,kind):return dict(expected_class=kind,page=a['page'],group=a['group'],fold=a['fold'],a=a,b=b)
def choose_panel(pairs):
    ranked=sorted(pairs,key=lambda p:(p['rank_sha256'],canonical(p['identity'])));chosen=[];used=set();loci=Counter();same_types=set();different_types=set()
    for kind in CLASSES:
        for p in ranked:
            d=p['identity']
            if d['expected_class']!=kind:continue
            endpoints=(d['a'],d['b']);keys=[(r['locus'],r['index']) for r in endpoints];wordkey=tuple(sorted(r['word'] for r in endpoints))
            if any(k in used for k in keys) or any(loci[r['locus']]>=2 for r in endpoints):continue
            if kind=='SAME' and wordkey[0] in same_types:continue
            if kind=='DIFFERENT' and wordkey in different_types:continue
            chosen.append(p);used.update(keys)
            for r in endpoints:loci[r['locus']]+=1
            if kind=='SAME':same_types.add(wordkey[0])
            else:different_types.add(wordkey)
            break
        else:break
    return chosen
def select(rows_by_view,split,inventory):
    if set(rows_by_view)!=set(VIEWS):raise ValueError('Two separate fixed witnesses required')
    images=image_map(inventory);by_locus=defaultdict(dict);groupfold={};seen={v:set() for v in VIEWS}
    for view in VIEWS:
        for row in rows_by_view[view]:
            g=row['group'];page=row['page'];locus=row['locus']
            if g not in split or split[g]['split']!='train' or page not in split[g]['pages']:raise ValueError('Original TRAINpage/group membership required')
            if row['source_index'] in seen[view] or view in by_locus[locus]:raise ValueError('Duplicate witness identity/locus')
            if groupfold.setdefault(g,row['fold'])!=row['fold']:raise ValueError('Physicalgroup crosses folds')
            seen[view].add(row['source_index']);by_locus[locus][view]=row
    frame=[];excluded=[];counts=Counter()
    for locus,views in sorted(by_locus.items()):
        reference={v:dict(source_index=r['source_index'],prediction_path=r['original_prediction_path'],prediction_sha256=r['original_prediction_sha256'],
            evaluation_path=r['original_evaluation_path'],evaluation_sha256=r['original_evaluation_sha256']) for v,r in views.items()}
        if len(views)!=2:reason='unpaired_locus'
        else:
            a,b=(views[v] for v in VIEWS)
            if (a['page'],a['group'],a['fold'])!=(b['page'],b['group'],b['fold']):raise ValueError('Crosswitness metadata disagreement')
            packed={v:source_view(views[v]) for v in VIEWS}
            if packed[VIEWS[0]]['words']!=packed[VIEWS[1]]['words']:reason='complete_word_disagreement'
            elif a['page'] not in images:reason='no_unique_ordinary_image_mapping'
            else:
                frame.append(dict(locus=locus,page=a['page'],group=a['group'],fold=a['fold'],agreed_words=packed[VIEWS[0]]['words'],views=packed));continue
        counts[reason]+=1;excluded.append(dict(locus=locus,reason=reason,views=reference))
    pages=[]
    for page in sorted({r['page'] for r in frame}):
        lines=[r for r in frame if r['page']==page];occ=[]
        for line in lines:
            for index,letters in enumerate(line['agreed_words']):
                word=''.join(letters)
                if 4<=len(word)<=10:occ.append(dict(locus=line['locus'],index=index,word=word,page=page,group=line['group'],fold=line['fold'],source_indices={v:line['views'][v]['source_index'] for v in VIEWS}))
        pairs=[];closed=page in KNOWN_PIXEL_PAGES
        if not closed:
            for i,a in enumerate(occ):
                for b in occ[i+1:]:
                    if a['locus']==b['locus']:continue
                    kind='SAME' if a['word']==b['word'] else ('DIFFERENT' if internal_one_edit(a['word'],b['word']) else None)
                    if kind is None:continue
                    endpoints=sorted((a,b),key=lambda r:(r['locus'],r['index']));d=pair_identity(*endpoints,kind);pairs.append(dict(identity=d,rank_sha256=digest('E1130/pair/'+canonical(d))))
        pairs.sort(key=lambda p:(p['rank_sha256'],canonical(p['identity'])));chosen=choose_panel(pairs)
        pages.append(dict(page=page,page_rank_sha256=digest('E1130/page/'+page),image=images[page],source_excluded_known_pixels=closed,
            agreed_loci=len(lines),eligible_occurrences=len(occ),candidate_pairs=pairs,selected_pairs=chosen,ready=len(chosen)==4))
    pages.sort(key=lambda p:(p['page_rank_sha256'],p['page']));ready=[p['page'] for p in pages if p['ready']]
    return dict(frame=frame,exclusions=excluded,exclusion_counts=dict(counts),paired_ordinary_loci=len(frame),known_pixel_pages=list(KNOWN_PIXEL_PAGES),
        pages=pages,history_candidates=ready[:3],outcome='READY_FOR_SOURCE_HISTORY_ONLY' if ready else 'UNASSESSABLE_PANEL_SUPPORT',
        image_access=False,retrieval_registered=False,physical_outcome='NOT_RUN',selector='fixed greedy SAME,DIFFERENT,SAME,DIFFERENT; no backtracking')
