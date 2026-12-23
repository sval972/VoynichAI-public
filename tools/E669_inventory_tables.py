"""Inventory formatting only; selection decisions supplied as recorded booleans."""
from collections import Counter,defaultdict
MASKS=('RAW_DOT_INTERIOR','CONSERVATIVE_P0P1_LOCAL','CONSERVATIVE_P0P1_EDGE_SENSITIVITY','OLD_STRICT_INTERIOR')
class Inventory:
    def __init__(self):
        self.rows=Counter();self.locus_types=Counter();self.flags=Counter();self.exclusions=Counter();self.boundaries=Counter();self.overlap=Counter();self.masks=defaultdict(lambda:dict(occurrences=0,types=set(),loci=set(),groups=set()))
    def add(self,row,d,desc):
        src=row['source_id'];self.rows[src]+=1;self.locus_types[src,row['locus_type']]+=1
        for f in row['flags']:self.flags[src,f]+=1
        for f in row['line_analysis_exclusions']:self.exclusions[src,f]+=1
        for b in d['boundaries']:self.boundaries[src,b['source_kind']]+=1
        for seg,sd in zip(d['segments'],desc['segments'],strict=True):
            self.overlap[src,sd['OLD_STRICT_INTERIOR'],sd['CONSERVATIVE_P0P1_LOCAL']]+=1
            for mask in MASKS:
                if sd[mask]:
                    x=self.masks[src,mask];x['occurrences']+=1;x['types'].add(seg['text']);x['loci'].add(row['locus_id']);x['groups'].add(row['folio_group'])
    def value(self):
        def table(c,fields):return [dict(zip(fields,k),count=v) for k,v in sorted(c.items())]
        return dict(source_rows=dict(self.rows),locus_types=table(self.locus_types,['source_id','locus_type']),original_flags=table(self.flags,['source_id','flag']),original_exclusions=table(self.exclusions,['source_id','exclusion']),boundaries=table(self.boundaries,['source_id','source_kind']),old_new_overlap=table(self.overlap,['source_id','OLD_STRICT_INTERIOR','CONSERVATIVE_P0P1_LOCAL']),descriptor_inventory=[dict(source_id=k[0],descriptor=k[1],occurrences=v['occurrences'],literal_types=len(v['types']),loci=len(v['loci']),groups=len(v['groups'])) for k,v in sorted(self.masks.items())])
