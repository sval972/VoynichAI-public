"""E1174 sole minimum-count exemption on immutable E719 TRAIN-derived rows."""
from collections import Counter
from src.statistics.unconditioned_rows import ALPHABET,CAP
MIN3='fewer_than_3_strict_tokens'

def project(raw,old_frames,split,folds):
    assert len(raw)==5464 and Counter(r['source_id'] for r in raw)==dict(ZL=2817,IT=2647)
    out={'ZL_EVA':[],'IT_EVA':[]};dispositions=[];seen=set()
    for i,r in enumerate(raw):
        # Do not touch flags/tokens/copied text until the TRAIN/ownership barrier.
        assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
        assert r['source_id'] in ('ZL','IT') and r['transcriber'] in ('',None)
        identity=(r['source_id'],r['locus_id']);assert identity not in seen;seen.add(identity)
        original=list(r['line_analysis_exclusions']);reasons=sorted(set(original)-{MIN3})
        d=dict(source_row_index=i,source_id=r['source_id'],locus=r['locus_id'],page=r['page'],group=r['folio_group'],original_exclusions=original,retained_exclusions=reasons,original_flags=list(r['flags']),original_inline_annotations=list(r.get('inline_annotations',[])),original_source_pointer={k:r.get(k) for k in ('source_sha256','source_line_start','source_line_end')})
        if reasons:dispositions.append(dict(d,status='OLD_EXCLUSIONS'));continue
        assert r['locus_type'] in ('P0','P1') and r['alphabet'] in ('Eva-','EvaT') and not r['invalid_locus'] and not r['flags']
        ws=r['strict_tokens'];assert isinstance(ws,list) and ws and all(isinstance(w,str) and w and set(w)<=set(ALPHABET) for w in ws)
        assert len(r['boundaries'])==len(ws)-1 and all(b=='certain' for b in r['boundaries'])
        assert (len(ws)<3)==(MIN3 in original)
        line=' '.join(ws);N=sum(map(len,ws));assert 1<=N<=CAP
        view=r['source_id']+'_EVA';group=r['folio_group'];assert group in folds and 0<=folds[group]<5
        out[view].append(dict(source_index=i,locus=r['locus_id'],page=r['page'],group=group,fold=folds[group],line=line,K=len(ws),glyphs=N,source_id=r['source_id'],analysis_role='train',old_source_index=None))
        dispositions.append(dict(d,status='ADMITTED',K=len(ws),sole_min3_exemption=len(ws)<3))
    support={}
    for v,rows in out.items():
        actual={r['locus']:r for r in rows if r['K']>=3};old={r['locus']:r for r in old_frames[v]};assert len(actual)==len(old)==(682 if v=='ZL_EVA' else 1575) and actual.keys()==old.keys(),'Source policy differs from frozen old subset'
        for locus,r in actual.items():
            o=old[locus];assert all(r[k]==o[k] for k in ('locus','page','group','fold','line','K','glyphs')),'Literal old subset/fold changed';r['old_source_index']=o['source_index']
        short=[r for r in rows if r['K']<3];groups={r['group'] for r in rows};sg={r['group'] for r in short};fold_counts={str(f):sum(r['fold']==f for r in rows) for f in range(5)}
        support[v]=dict(lines=len(rows),groups=len(groups),short_lines=len(short),short_groups=len(sg),fold_counts=fold_counts,old_subset_exact=True,ready=len(rows)>=200 and len(groups)>=20 and min(fold_counts.values())>0)
    return dict(frames=out,dispositions=dispositions,support=support,ready=all(s['ready'] for s in support.values()))
