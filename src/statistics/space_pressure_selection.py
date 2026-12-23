"""Pure E1119 paired-witness selection; no image access or scoring."""
import hashlib,json,re
from collections import defaultdict,Counter
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def image_map(manifest):
    mapped=defaultdict(list)
    for canvas in manifest['canvases']:
        labels=[s for values in canvas['label'].values() for s in values]
        if len(labels)!=1 or not re.fullmatch(r'[0-9]+[rv]',labels[0]):continue
        if len(canvas['images'])!=1:continue
        image=canvas['images'][0]
        if image.get('format')!='image/jpeg':continue
        mapped['f'+labels[0]].append(dict(url=image['id'],canvas_id=canvas['canvas_id'],width=canvas['width'],height=canvas['height']))
    return {p:rows[0] for p,rows in mapped.items() if len(rows)==1}
def select(records,split,manifest):
    by_locus=defaultdict(dict);counts=Counter();images=image_map(manifest)
    for index,r in records:
        if r['split']!='train' or split[r['folio_group']]['split']!='train' or r['page'] not in split[r['folio_group']]['pages']:
            raise ValueError('Only correctly grouped TRAIN records allowed')
        if r['view'] not in ('ZL|strict-v1','IT|strict-v1'):continue
        if r['view'] in by_locus[r['locus_id']]:raise ValueError('Duplicate source locus/view')
        by_locus[r['locus_id']][r['view']]=(index,r)
    paired=[]
    for locus,d in sorted(by_locus.items()):
        if len(d)!=2:counts['unpaired_loci']+=1;continue
        entries=[d[w] for w in ('ZL|strict-v1','IT|strict-v1')];rows=[r for _,r in entries]
        if len({(r['page'],r['folio_group']) for r in rows})!=1:raise ValueError('Paired locus metadata disagreement')
        if rows[0]['tokens']!=rows[1]['tokens']:counts['token_disagreement_loci']+=1;continue
        if len(rows[0]['tokens'])<3:raise ValueError('E030 eligibility mismatch')
        if rows[0]['page'] not in images:counts['no_unique_ordinary_image_loci']+=1;continue
        paired.append(dict(locus=locus,page=rows[0]['page'],group=rows[0]['folio_group'],
            source_indices=[i for i,_ in entries],words=rows[0]['tokens'],units=[r['units'] for r in rows]))
    targets=[];counterparts=defaultdict(list)
    for line in paired:
        for i,letters in enumerate(line['words']):
            word=''.join(letters);u=[tuple(units[i]) for units in line['units']]
            if any(not units for units in u):raise ValueError('Empty canonical word')
            occurrence=dict(locus=line['locus'],index=i,source_indices=line['source_indices'],word=word,units=u,
                page=line['page'],group=line['group'])
            if i==len(line['words'])-1 and word.endswith('m') and len(word)>1 and all(units[-1]=='B3' for units in u):targets.append(occurrence)
            if word.endswith('iin') and len(word)>3 and all(units[-1]=='G1' for units in u):counterparts[line['page'],word[:-3]].append(occurrence)
    candidates=[]
    for target in targets:
        for alt in counterparts[target['page'],target['word'][:-1]]:
            if target['locus']==alt['locus']:continue
            if target['group']!=alt['group']:raise ValueError('Page group mismatch')
            if any(a[:-1]!=b[:-1] for a,b in zip(target['units'],alt['units'])):continue
            identity=dict(page=target['page'],group=target['group'],base=target['word'][:-1],target=target,counterpart=alt)
            candidates.append(dict(identity=identity,rank_sha256=digest('E1119/pair/'+canonical(identity))))
    pages=[]
    for page in sorted({r['identity']['page'] for r in candidates}):
        ranked=sorted([r for r in candidates if r['identity']['page']==page],key=lambda r:(r['rank_sha256'],canonical(r['identity'])))
        chosen=[];used=set()
        for r in ranked:
            ident=r['identity'];keys=[(ident[k]['locus'],ident[k]['index']) for k in ('target','counterpart')]
            if any(k in used for k in keys):continue
            chosen.append(r);used.update(keys)
            if len(chosen)==2:break
        pages.append(dict(page=page,page_rank_sha256=digest('E1119/page/'+page),image=images[page],candidate_pairs=ranked,
            selected_pairs=chosen,ready=len(chosen)==2))
    pages.sort(key=lambda p:(p['page_rank_sha256'],p['page']))
    return dict(counts=dict(counts),paired_ordinary_loci=len(paired),target_occurrences=len(targets),candidate_pairs=len(candidates),
        pages=pages,history_candidates=[p['page'] for p in pages if p['ready']][:3],
        outcome='READY_FOR_SOURCE_HISTORY_ONLY' if any(p['ready'] for p in pages) else 'UNASSESSABLE_PAIR_SUPPORT',
        image_access=False)
