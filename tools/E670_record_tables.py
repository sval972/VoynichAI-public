"""Output packaging/counting only; matching decisions are supplied externally."""
from collections import Counter,defaultdict
from src.statistics.word_power_necessities import word_power
def package(e,other,descriptor,r):
    row=e['row'];j=r['center_index'];match=r['other_center_index'] is not None
    same=bool(other and not r['metadata_mismatch_fields'] and e['descriptors']['old_strict_eligible'] and other['descriptors']['old_strict_eligible'] and row['strict_tokens']==other['row']['strict_tokens'])
    return dict(source_id=row['source_id'],locus_id=row['locus_id'],descriptor=descriptor,record_index=e['record_index'],other_record_index=None if other is None else other['record_index'],source_sha256=row['source_sha256'],source_line_start=row['source_line_start'],source_line_end=row['source_line_end'],page=row['page'],folio_group=row['folio_group'],comparison=r,old_strict_interior=e['descriptors']['segments'][j]['OLD_STRICT_INTERIOR'],both_old_strict_full_locus_agreement=same,other_old_strict_interior=None if not match else other['descriptors']['segments'][r['other_center_index']]['OLD_STRICT_INTERIOR'],matched_source_segments=None if not match else e['segments'][j-1:j+2],matched_other_segments=None if not match else other['segments'][r['other_center_index']-1:r['other_center_index']+2])
class Tables:
    def __init__(self):self.status=Counter();self.words=defaultdict(list);self.offsets=Counter();self.old=Counter();self.n=0
    def add(self,x):
        self.n+=1;r=x['comparison'];self.status[x['source_id'],x['descriptor'],r['status']]+=1
        if x['source_id']=='ZL' and r['other_center_index'] is not None:
            self.words[x['descriptor'],r['word']].append(dict(locus_id=x['locus_id'],page=x['page'],folio_group=x['folio_group'],ZL_record_index=x['record_index'],IT_record_index=x['other_record_index'],ZL_center=r['center_index'],IT_center=r['other_center_index'],both_old_strict_full_locus_agreement=x['both_old_strict_full_locus_agreement']))
            self.offsets[x['descriptor'],r['other_center_index']-r['center_index']]+=1;self.old[x['descriptor'],x['both_old_strict_full_locus_agreement']]+=1
    def value(self):
        words=[dict(descriptor=k[0],word=k[1],power=word_power(k[1]),occurrences=len(v),references=v) for k,v in sorted(self.words.items())]
        summaries=[]
        for desc in sorted({k[0] for k in self.words}):
            selected=[w for w in words if w['descriptor']==desc];refs=[r for w in selected for r in w['references']]
            summaries.append(dict(descriptor=desc,pairs=len(refs),literal_types=len(selected),loci=len({r['locus_id'] for r in refs}),groups=len({r['folio_group'] for r in refs}),proper_power_types=sum(w['power']['maximal_exponent']>1 for w in selected),proper_power_occurrences=sum(w['occurrences'] for w in selected if w['power']['maximal_exponent']>1)))
        return dict(eligible_centers=self.n,status_counts=[dict(source_id=k[0],descriptor=k[1],status=k[2],count=v) for k,v in sorted(self.status.items())],canonical_pair_summaries=summaries,old_full_locus_overlap=[dict(descriptor=k[0],both_old_strict_full_locus_agreement=k[1],pairs=v) for k,v in sorted(self.old.items())],segment_index_offsets=[dict(descriptor=k[0],IT_minus_ZL=k[1],pairs=v) for k,v in sorted(self.offsets.items())]),words
