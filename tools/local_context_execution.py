from pathlib import Path
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from src.imaging.local_context_agreement import select_context,assess_context
from src.imaging.image_patch_agreement import pose_scores
def execute(spec,box,folder):
    o=Path(folder);o.mkdir(parents=True,exist_ok=False)
    with Image.open(spec['source_path']) as im:assert im.mode=='L';source=np.asarray(im).copy()
    with Image.open(spec['target_path']) as im:assert im.mode=='L';target=np.asarray(im).copy()
    support=np.load(spec['support_path'],allow_pickle=False);selection=select_context(source,support,box);np.savez_compressed(o/'selection.npz',**selection);dump(o/'case_input.json',dict(**spec,box=box));arrays={};summaries={}
    for key,matrix in spec['poses'].items():
        a,s=pose_scores(selection,target,matrix);np.savez_compressed(o/('pose_'+key+'.npz'),**a);arrays[key]=a;summaries[key]=s
    m=assess_context(selection,arrays['candidate'],arrays['wrong_shift64']);secondary=None
    if 'nominal_published' in arrays and len(selection['centers']):secondary=float(np.median(arrays['candidate']['patch_scores']-arrays['nominal_published']['patch_scores']))
    dump(o/'metrics.json',dict(**m,poses=summaries,candidate_minus_nominal_paired_score=secondary));return m
