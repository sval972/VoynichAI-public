from pathlib import Path
from datetime import datetime,timezone
import sys,re,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
start=time.perf_counter();out=Path('results/E718/v1')
for name in ('preregistration','annotation_freeze','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E718_'+name+'.json')['bindings'])
a=load(out/'annotation.json');s=load(a['source'])['result'];assert a['source_sha256']==sha(a['source'])
assert a['offset_unit']=='Unicode codepoints in decoded result string, not HTTP bytes'
assert a['source_exposed_before_annotation'] and a['manual_documentary_annotation'] and a['exact_literal_variants_preserved']
assert a['native_word_assignments']==a['image_views']==a['network_requests']==0
# Second documentary pass: complete principal-object table, not generated from producer annotations.
expected=[
('F1A_1','Egerton 747','26v',[],'Cucumis sativus'),('F1A_2','Egerton 747','26v',['Cucurbita'],'Lagenaria siceraria'),
('F1B_1','Latin 6823','42v',['citruli'],'Cucumis sativus'),('F1B_2','Latin 6823','42v',['Cucumeris'],'Citrullus lanatus'),
('F1C_1','Latin 6823','106r',['melones'],'Cucumis melo'),('F1D_1','ms. 873','29v',['Cucumer'],'Cucumis sativus'),
('F2A_1','Sloane 4016','32v',['citruli'],'Cucumis sativus'),('F2A_2','Sloane 4016','32v',['Citrus'],'Citrus medica'),
('F2B_1','Masson 116','226v–227r',['Melones'],'Cucumis melo'),('F2C_1','ms. 459','74r',['Citrioli'],'Cucumis sativus'),
('F2D_1','ms. 459','170r',['Melones'],'Cucumis melo'),('F3A_1','Egerton 2020','162v',['citron piçolo','citrollo'],'Cucumis sativus'),
('F3B_1','Egerton 2020','161v',['molom'],'Cucumis melo'),('F3C_1','Egerton 2020','162r',['cogombaro'],'Cucumis melo'),
('F4A_1','ms. 227 2°','77v',['coucourdes'],'Cucumis sativus'),('F4A_2','ms. 227 2°','77v',['citrules'],'Citrus'),
('F4B_1','ms. 227 2°','76r',[],'Cucumis melo'),('F4C_1','Français 12321','76v',['coucourdes'],'Cucumis sativus'),
('F4D_1','Français 12321','75v',['cucurbita'],'Lagenaria siceraria'),('F4D_2','Français 12321','75v',['citruli'],'Cucumis melo'),
('F4E_1','Français 1311','11r',[],'Cucumis sativus'),('F4F_1','ms. 993','43r',['Cucumerus'],'Cucumis sativus')]
objects=a['objects'];assert [(o['id'],o['manuscript_as_stated'],o['folio_as_stated'],[n['verbatim'] for n in o['literal_labels']],o['author_taxon']) for o in objects]==expected
assert len(a['captions'])==4 and len(a['panels'])==17
for c,(fig,first,last) in zip(a['captions'],[(1,260,261),(2,271,272),(3,282,282),(4,292,295)]):
    assert (c['figure'],c['line_start'],c['line_end'])==(fig,first,last)
    assert s[c['start']:].startswith('(A) ') and '…' not in s[c['start']:c['end']]
    assert s[:c['start']].rstrip().endswith('L'+str(first)+':')
    chunk=s[c['start']:c['end']];panels=[p for p in a['panels'] if p['figure']==fig]
    assert [p['panel'] for p in panels]==list('ABCD' if fig<3 else 'ABC' if fig==3 else 'ABCDEF')
    assert panels[0]['start']==c['start'] and panels[-1]['end']==c['end']
    for i,p in enumerate(panels):
        assert s[p['start']:].startswith('('+p['panel']+') ')
        if i:assert panels[i-1]['end']==p['start']
        assert any(o['figure']==fig and o['panel']==p['panel'] for o in objects)
for o in objects:
    panel=next(p for p in a['panels'] if p['figure']==o['figure'] and p['panel']==o['panel'])
    assert o['source_span']=={k:panel[k] for k in ('start','end')};chunk=s[panel['start']:panel['end']]
    assert o['manuscript_as_stated'] in chunk and o['folio_as_stated'] in chunk and o['author_taxon'] in chunk
    assert not o['physical_label_independently_verified'] and not o['botany_independently_verified']
    for label in o['literal_labels']:
        assert s[label['start']:label['end']]==label['verbatim']
        assert panel['start']<=label['start']<label['end']<=panel['end']
        prefix=s[panel['start']:label['start']];assert 'labelled' in prefix
        # Bind before the first taxon-description verb following that labelled context.
        suffix=s[label['end']:panel['end']];assert any(k in suffix for k in (', is ', ', are ', ', appears ', ', depicts ',' is a depiction'))
by={o['id']:o for o in objects}
assert by['F2B_1']['minimum_plant_instances']==2 and all(o['minimum_plant_instances']==1 for o in objects if o['id']!='F2B_1')
assert [(o['id'],o['author_taxon_qualifier']) for o in objects if o['author_taxon_qualifier']!='asserted']==[('F4A_2','appears to be')]
assert [(o['id'],o['author_group_qualifier']) for o in objects if o['author_group_qualifier'] not in (None,'asserted')]==[('F4B_1','apparently'),('F4D_2','apparently')]
assert by['F4A_1']['subobject_interpretations']==[dict(slot='shoot to left',fruits=3,author_group='Cornichon Group',qualifier='suggestive'),dict(slot='shoot to right',fruits=1,author_group='American Pickling Group',qualifier='suggestive')]
anc=a['ancillary'];assert len(anc)==1 and anc[0]['quoted_label']=='citronnier' and anc[0]['reported_secondary_taxon']=='Citrus limon'
assert anc[0]['specific_copy_manuscript'] is None and anc[0]['specific_copy_folio'] is None
assert 'citronnier' in s[anc[0]['source_span']['start']:anc[0]['source_span']['end']]
summary=load(out/'summary.json')
assert summary['relations']==22 and summary['named_relations']==19 and summary['unnamed_relations']==3
assert summary['label_assignments']==20 and summary['minimum_plant_instances']==23
assert summary['shared_label_object_groups']==['F2B_1'] and summary['multiple_label_relations']==['F3A_1']
assert summary['manuscript_identifiers_as_stated']==sorted({o['manuscript_as_stated'] for o in objects})
assert len(summary['manuscript_identifiers_as_stated'])==11
assert summary['taxa_as_stated']==sorted({o['author_taxon'] for o in objects})
assert summary['qualified_taxon_relations']==['F4A_2'] and summary['qualified_group_relations']==['F4B_1','F4D_2'] and summary['descendant_interpretations']==2
for mode in ('exact','casefold_only'):
    folded=mode=='casefold_only';triples=[];detailed=[];variants={};excluded=[]
    for o in objects:
        words=o['author_taxon'].split();project=(o['author_taxon_qualifier']=='asserted' and len(words)==2 and words[0].isalpha() and words[0][0].isupper() and words[0][1:].islower() and words[1].isalpha() and words[1].islower())
        if not project:excluded.append(o['id'])
        detail=(o['author_taxon'],o['author_taxon_qualifier'],o['author_cultivar_group'],o['author_group_qualifier'])
        for n in o['literal_labels']:
            name=n['verbatim'].casefold() if folded else n['verbatim'];variants.setdefault(name,set()).add(n['verbatim'])
            detailed.append((name,detail,o['id']))
            if project:triples.append((name,o['author_taxon'],o['id']))
    names=sorted({n for n,t,i in triples});taxa=sorted({t for n,t,i in triples})
    forward={n:{t:sorted(i for nn,tt,i in triples if nn==n and tt==t) for t in taxa if any(nn==n and tt==t for nn,tt,i in triples)} for n in names}
    reverse={t:{n:sorted(i for nn,tt,i in triples if nn==n and tt==t) for n in names if any(nn==n and tt==t for nn,tt,i in triples)} for t in taxa}
    got=summary[mode];assert got['certain_species_name_to_taxa']==forward and got['certain_species_taxon_to_names']==reverse
    assert got['names_with_multiple_certain_species']==[n for n,v in forward.items() if len(v)>1]
    assert got['species_with_multiple_names']==[t for t,v in reverse.items() if len(v)>1]
    assert got['original_variants']=={k:sorted(v) for k,v in variants.items()}
    assert got['excluded_from_certain_species_projection']==sorted(excluded)==['F4A_2']
    expected_detail={}
    for name in sorted(variants):
        keys=sorted({k for n,k,i in detailed if n==name},key=repr)
        expected_detail[name]=[dict(author_taxon=k[0],taxon_qualifier=k[1],cultivar_group=k[2],group_qualifier=k[3],relations=sorted(i for n,kk,i in detailed if n==name and kk==k)) for k in keys]
    assert got['detailed_name_to_attributed_taxa']==expected_detail
    assert got['names_with_multiple_certain_species']==['citruli']
assert len(summary['exact']['original_variants'])==16 and len(summary['casefold_only']['original_variants'])==14
assert summary['exact']['certain_species_name_to_taxa']['citruli']=={'Cucumis melo':['F4D_2'],'Cucumis sativus':['F1B_1','F2A_1']}
assert load(out/'run_receipt.json')['fixtures']==13
assert time.perf_counter()-start<load('data/metadata/E718_preregistration.json')['phase_seconds']
dump(out/'documentary_review_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),annotation_sha256=sha(out/'annotation.json'),review='Separate pass over complete retained source spans and all22principalrelations; same research agent, not independent human or blinded botanical review.',coverage='All4fullcaptions/17panels,3unnamed relations, joint plants,2labelphrase, tentative genus,group qualifiers and descendant fruit descriptions retained.',certified_physical_transcription=False,certified_taxa=False,raw_source_unchanged=True))
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=13,full_captions=4,panels=17,principal_relations=22,named_relations=19,unnamed_relations=3,label_assignments=20,source_manuscript_identifiers=11,exact_literal_names=16,casefold_names=14,exact_ambiguous_species_names=['citruli'],uncertain_genus_not_promoted=True,source_offsets_and_all_graphs_replayed=True,network_requests=0,image_views=0,native_word_assignments=0,seconds=time.perf_counter()-start,limits='Independent implementation of graph arithmetic and source-binding checks, plus same-agent documentary review. Does not certify prose interpretation, physical labels, botanical identifications, independence or prevalence.'))
print(load(out/'independent_audit.json'))
