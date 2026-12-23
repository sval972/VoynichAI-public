"""Descriptive graphs of attributed documentary relations, never semantic truth."""
from collections import defaultdict
import re

def relation_summary(annotation):
    objects=annotation['objects'];ids=[o['id'] for o in objects]
    if len(set(ids))!=len(ids):raise ValueError('Duplicate relation identity')
    for o in objects:
        if o['minimum_plant_instances']<1:raise ValueError('Invalid object multiplicity')
        names=[x['verbatim'] for x in o['literal_labels']]
        if len(names)!=len(set(names)):raise ValueError('Duplicated label in one relation')
        if o['literal_label_supplied']!=bool(names):raise ValueError('Missing-label flag disagrees')
    def graph(casefold):
        forward=defaultdict(lambda:defaultdict(list));reverse=defaultdict(lambda:defaultdict(list));unprojected=[]
        detailed=defaultdict(lambda:defaultdict(list));variants=defaultdict(set)
        for o in objects:
            taxon=o['author_taxon'];hard=o['author_taxon_qualifier']=='asserted'
            species=taxon if hard and re.fullmatch(r'[A-Z][a-z]+ [a-z]+',taxon) else None
            if species is None:unprojected.append(o['id'])
            detail=(taxon,o['author_taxon_qualifier'],o['author_cultivar_group'],o['author_group_qualifier'])
            for token in o['literal_labels']:
                original=token['verbatim'];name=original.casefold() if casefold else original;variants[name].add(original)
                detailed[name][detail].append(o['id'])
                if species is not None:forward[name][species].append(o['id']);reverse[species][name].append(o['id'])
        return dict(comparison='casefold_only' if casefold else 'verbatim',
            original_variants={k:sorted(v) for k,v in sorted(variants.items())},
            detailed_name_to_attributed_taxa={name:[dict(author_taxon=k[0],taxon_qualifier=k[1],cultivar_group=k[2],group_qualifier=k[3],relations=sorted(v)) for k,v in sorted(targets.items(),key=lambda x:repr(x[0]))] for name,targets in sorted(detailed.items())},
            certain_species_name_to_taxa={name:{taxon:sorted(v) for taxon,v in sorted(targets.items())} for name,targets in sorted(forward.items())},
            certain_species_taxon_to_names={taxon:{name:sorted(v) for name,v in sorted(targets.items())} for taxon,targets in sorted(reverse.items())},
            names_with_multiple_certain_species=[name for name,targets in sorted(forward.items()) if len(targets)>1],
            species_with_multiple_names=[taxon for taxon,targets in sorted(reverse.items()) if len(targets)>1],
            excluded_from_certain_species_projection=sorted(unprojected))
    return dict(relations=len(objects),named_relations=sum(bool(o['literal_labels']) for o in objects),
        unnamed_relations=sum(not o['literal_labels'] for o in objects),
        label_assignments=sum(len(o['literal_labels']) for o in objects),
        minimum_plant_instances=sum(o['minimum_plant_instances'] for o in objects),
        shared_label_object_groups=[o['id'] for o in objects if o['minimum_plant_instances']>1],
        multiple_label_relations=[o['id'] for o in objects if len(o['literal_labels'])>1],
        manuscript_identifiers_as_stated=sorted(set(o['manuscript_as_stated'] for o in objects)),
        taxa_as_stated=sorted(set(o['author_taxon'] for o in objects)),
        qualified_taxon_relations=[o['id'] for o in objects if o['author_taxon_qualifier']!='asserted'],
        qualified_group_relations=[o['id'] for o in objects if o['author_group_qualifier'] not in (None,'asserted')],
        descendant_interpretations=sum(len(o['subobject_interpretations']) for o in objects),
        exact=graph(False),casefold_only=graph(True),
        interpretation='Author-attributed source facts; no independent species truth, corpus prevalence, blindness or Voynich word assignment.')
