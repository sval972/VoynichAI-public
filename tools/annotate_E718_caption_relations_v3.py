"""Exposed-source documentary annotation; not physical reading or botanical truth."""
from pathlib import Path
from datetime import datetime,timezone
import re,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E718_preregistration.json');verify_bindings(reg['bindings'])
source='literature/raw/LR098/02_primary_records.json';text=load(source)['result']
lines={};last=-1
markers=list(re.finditer(r'(?<!\w)L(\d+): ',text))
for i,m in enumerate(markers):
    n=int(m[1])
    if n<last:break
    end=markers[i+1].start() if i+1<len(markers) else len(text)
    content=text[m.end():end].rstrip()
    assert n not in lines;lines[n]=dict(start=m.end(),end=m.end()+len(content),text=content);last=n
assert set(lines)==set(range(436))
# Fix all full-caption starts from the first PubMed document. Teasers are retained separately.
spans=[(1,260,261),(2,271,272),(3,282,282),(4,292,295)]
captions=[];panels=[]
for fig,a,b in spans:
    start=lines[a]['start'];end=lines[b]['end'];content=text[start:end]
    assert '…' not in content
    captions.append(dict(figure=fig,line_start=a,line_end=b,start=start,end=end))
    matches=list(re.finditer(r'\(([A-F])\) ',content))
    for i,m in enumerate(matches):
        pstart=start+m.start();pend=start+(matches[i+1].start() if i+1<len(matches) else len(content))
        panels.append(dict(figure=fig,panel=m[1],start=pstart,end=pend))
by={(p['figure'],p['panel']):p for p in panels}
assert list(by)==[(1,x) for x in 'ABCD']+[(2,x) for x in 'ABCD']+[(3,x) for x in 'ABC']+[(4,x) for x in 'ABCDEF']
objects=[]
def add(fig,panel,slot,manuscript,folio,names,taxon,group=None,group_qualifier=None,taxon_qualifier='asserted',count=1,note=None,subobjects=None):
    p=by[fig,panel];span=text[p['start']:p['end']]
    assert manuscript in span and folio in span and taxon in span
    found=[]
    phrases=list(re.finditer(r'labelled(?: with Latin)? (.*?)(?:,? (?:is|are|appears|depicts)\b)',span))
    for name in names:
        candidates=[]
        for phrase in phrases:
            for m in re.finditer(re.escape(name),phrase[1]):candidates.append((phrase,m))
        assert len(candidates)==1,(fig,panel,name)
        phrase,m=candidates[0];offset=p['start']+phrase.start(1)+m.start()
        found.append(dict(verbatim=name,start=offset,end=offset+len(name)))
    objects.append(dict(id=f'F{fig}{panel}_{sum(o["figure"]==fig and o["panel"]==panel for o in objects)+1}',figure=fig,panel=panel,
        source_span=dict(start=p['start'],end=p['end']),manuscript_as_stated=manuscript,folio_as_stated=folio,
        slot_as_stated=slot,literal_labels=found,literal_label_supplied=bool(names),
        author_taxon=taxon,author_taxon_qualifier=taxon_qualifier,author_cultivar_group=group,
        author_group_qualifier=group_qualifier,minimum_plant_instances=count,
        physical_label_independently_verified=False,botany_independently_verified=False,
        note=note,subobject_interpretations=subobjects or []))
add(1,'A','lower left','Egerton 747','26v',[],'Cucumis sativus')
add(1,'A','right','Egerton 747','26v',['Cucurbita'],'Lagenaria siceraria',note='Same supplied documentary relation as E716; no new image view.')
add(1,'B','left','Latin 6823','42v',['citruli'],'Cucumis sativus')
add(1,'B','right','Latin 6823','42v',['Cucumeris'],'Citrullus lanatus')
add(1,'C','image; no side stated','Latin 6823','106r',['melones'],'Cucumis melo',note='Chate melon common description retained; no explicit named cultivar-group string in this panel.')
add(1,'D','plant; no side stated','ms. 873','29v',['Cucumer'],'Cucumis sativus')
add(2,'A','left','Sloane 4016','32v',['citruli'],'Cucumis sativus')
add(2,'A','right','Sloane 4016','32v',['Citrus'],'Citrus medica')
add(2,'B','central two plants','Masson 116','226v–227r',['Melones'],'Cucumis melo',group='Chate Group',group_qualifier='asserted',count=2,note='One documentary relation and shared label for two plants, not independent label instances.')
add(2,'C','plant; no side stated','ms. 459','74r',['Citrioli'],'Cucumis sativus')
add(2,'D','plant; no side stated','ms. 459','170r',['Melones'],'Cucumis melo',note='Chate melon common description retained; no explicit cultivar-group string.')
add(3,'A','plant; no side stated','Egerton 2020','162v',['citron piçolo','citrollo'],'Cucumis sativus',note='Two literal names in one labelled phrase. Preserve both and the phrase relation; not two independent plants.')
add(3,'B','plant; no side stated','Egerton 2020','161v',['molom'],'Cucumis melo',group='Chate Group',group_qualifier='asserted')
add(3,'C','plant; no side stated','Egerton 2020','162r',['cogombaro'],'Cucumis melo',group='Flexuosus Group',group_qualifier='asserted')
add(4,'A','top','ms. 227 2°','77v',['coucourdes'],'Cucumis sativus',subobjects=[dict(slot='shoot to left',fruits=3,author_group='Cornichon Group',qualifier='suggestive'),dict(slot='shoot to right',fruits=1,author_group='American Pickling Group',qualifier='suggestive')],note='Different fruit groups proposed within the same pictured plant; no extra literal label for each fruit.')
add(4,'A','right','ms. 227 2°','77v',['citrules'],'Citrus',taxon_qualifier='appears to be',note='Genus-level tentative identification only. A separately reported BNF attribution to later copies is ancillary, not established species truth for this exact leaf.')
add(4,'B','image; no side stated','ms. 227 2°','76r',[],'Cucumis melo',group='Chate Group',group_qualifier='apparently')
add(4,'C','image; no side stated','Français 12321','76v',['coucourdes'],'Cucumis sativus',group='Cornichon Group',group_qualifier='asserted')
add(4,'D','top','Français 12321','75v',['cucurbita'],'Lagenaria siceraria')
add(4,'D','bottom','Français 12321','75v',['citruli'],'Cucumis melo',group='Chate Group',group_qualifier='apparently')
add(4,'E','left','Français 1311','11r',[],'Cucumis sativus',group='American Pickling Group',group_qualifier='asserted')
add(4,'F','image; no side stated','ms. 993','43r',['Cucumerus'],'Cucumis sativus',group='American Pickling Group',group_qualifier='asserted')
assert len(objects)==22
ancillary=[dict(id='F4A_later_copies_BNF',source_span=dict(start=lines[293]['start'],end=lines[293]['end']),
    quoted_label='citronnier',reported_secondary_taxon='Citrus limon',attributor='BNF website as reported by paper authors',specific_copy_manuscript=None,specific_copy_folio=None,
    exclusion='No exact copy/folio supplied; not another independently identified object or exact-leaf species assignment. Similar later copies may share ancestry.')]
out=Path('results/E718/v1');assert not out.exists();out.mkdir(parents=True)
dump(out/'annotation.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=source,source_sha256=sha(source),offset_unit='Unicode codepoints in decoded result string, not HTTP bytes',
    source_document='First PubMed document only, total436line markers',captions=captions,panels=panels,objects=objects,ancillary=ancillary,
    annotation_grain='Caption-described principal plant/image groups; explicit descendant fruit descriptions retained as subobjects. Joint labelled plants remain one relation, not duplicated observations.',
    exact_literal_variants_preserved=True,manual_documentary_annotation=True,source_exposed_before_annotation=True,native_word_assignments=0,image_views=0,network_requests=0,
    limits='Published author identifications, not independently verified physical captions, taxa, historical prevalence or language evidence. Specimen copies may be dependent.'))
paths=['tools/annotate_E718_caption_relations_v3.py',(out/'annotation.json').as_posix()]
dest=Path('data/metadata/E718_annotation_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),before_aggregate_run=True,bindings={p:sha(p) for p in paths}))
print(dict(caption_figures=len(captions),panels=len(panels),relations=len(objects),frozen=True))
