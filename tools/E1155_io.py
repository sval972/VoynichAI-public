"""Named derived TRAIN reader reused; only lengths/identity reach new models."""
from tools.E1151_io import load,sha,write,gz,models,R
from tools.E1154_work import query
from src.statistics.invariant_wordshape import project

def minimal(path,manifest,split,fit_groups,view,fold):
    r=query(path,manifest);assert r['fold']==fold and r['group']not in fit_groups[view][str(fold)] and split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'];shape=project(r['tail'],r['K']);assert sum(shape['lengths'])==r['observed_glyphs'];return dict(**{k:r[k] for k in ('source_index','locus','page','group','fold')},**shape,source_path=path,source_sha256=manifest[path],analysis_role='train',actual_glyphs_or_firstword_supplied=False)

def independent_minimal(path,manifest,split,fit_groups,view,fold):
    r=query(path,manifest);assert r['fold']==fold and r['group']not in fit_groups[view][str(fold)] and split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'];lengths=[];current=0
    for u in r['tail']:
        if u==' ':assert current>0;lengths.append(current);current=0
        else:current+=1
    assert current>0;lengths.append(current);assert len(lengths)==r['K']-1 and 3<=r['K']<=64 and sum(lengths)==r['observed_glyphs']<=4096
    return dict(**{k:r[k] for k in ('source_index','locus','page','group','fold')},lengths=lengths,K=r['K'],observed_words=len(lengths),source_path=path,source_sha256=manifest[path],analysis_role='train',actual_glyphs_or_firstword_supplied=False)
