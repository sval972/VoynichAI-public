from pathlib import Path
import sys,unittest,random,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.pdf_paint_state import PaintState,classify_nonpaint,font_glyph_page_box,intersect
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E681_code_freeze.json')['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_pdf_paint_state.py');assert suite.countTestCases()==19;assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(681);rows=[];counts=collections.Counter()
for i in range(2048):
    p=PaintState();mode=rng.randrange(8);fill=rng.choice([0.,.5,1.]);stroke=rng.choice([0.,.5,1.]);trans=rng.choice([True,True,False]);p.state.update(text_render_mode=mode,fill_alpha=fill,stroke_alpha=stroke,transparency_qualified=trans,font_geometry_qualified=rng.choice([True,True,False]));clip=[rng.randrange(-20,20),rng.randrange(-20,20),rng.randrange(20,60),rng.randrange(20,60)];box=[rng.randrange(-60,0),rng.randrange(-60,0),rng.randrange(0,80),rng.randrange(0,80)];p.state['clip_enclosing_box']=clip;qualified=rng.choice([True,True,False]);actual=classify_nonpaint(p.state,box,qualified)
    channels=[fill] if mode in [0,4] else [stroke] if mode in [1,5] else [fill,stroke] if mode in [2,6] else [];outside=box[2]<=clip[0] or clip[2]<=box[0] or box[3]<=clip[1] or clip[3]<=box[1]
    expected='CERTIFIED_NONPAINTING_TEXT_MODE' if mode in [3,7] else 'CERTIFIED_ZERO_PAINT_OPACITY' if channels and trans and all(x==0 for x in channels) else 'CERTIFIED_GLYPH_OUTSIDE_ENCLOSING_CLIP' if mode in [0,4] and qualified and p.state['font_geometry_qualified'] and outside else 'POSSIBLY_PAINTED_OR_UNQUALIFIED';assert actual==expected
    # Independent exactly integral rectangle transform, font size/em=1.
    q=PaintState();q.state.update(cm=[rng.choice([1,2,-1]),0,0,rng.choice([1,2,-1]),rng.randrange(-10,10),rng.randrange(-10,10)],font_size=1000,horizontal_scale=rng.choice([.5,1.,2.]),text_rise=rng.randrange(-5,5));tm=[1,0,0,1,rng.randrange(-5,5),rng.randrange(-5,5)];bounds=[-2,-3,5,7];result=font_glyph_page_box(bounds,1000,q.state,tm);corners=[]
    for x in [-2,5]:
        for y in [-3,7]:corners.append((q.state['cm'][0]*(q.state['horizontal_scale']*x+tm[4])+q.state['cm'][4],q.state['cm'][3]*(y+q.state['text_rise']+tm[5])+q.state['cm'][5]))
    oracle=[min(x for x,y in corners),min(y for x,y in corners),max(x for x,y in corners),max(y for x,y in corners)];assert result==oracle
    counts[actual]+=1;rows.append(dict(case=i,state=p.state,glyph_box=box,glyph_geometry_qualified=qualified,result=actual,font_state=q.state,text_matrix=tm,font_bounds=bounds,page_bbox=result))
out=Path('results/E681/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=19,cases=2048,statuses=dict(counts),stroke_expansion_explicitly_withheld=True,no_source_pdf_or_answers_used=True));print(dict(fixtures=19,cases=2048))
