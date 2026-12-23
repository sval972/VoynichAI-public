"""Tables for the historical spelling report; consumes only completed score files."""
from pathlib import Path
import json

ROOT=Path('results/preparation')
FILES=[('Hebrew','scripture'),('Arabic','scripture'),('Latin','scripture'),('English','scripture'),('English','sonnets')]


def counts(row,*keys):
    return '/'.join(str(row.get(k,0)) for k in keys)


def digest():
    result=[]
    sections=[
        ('Unfamiliar reference spellings, distinct types',
         'Challenge | Types | Graph bigram top correct | Position top correct | Oracle bigram top correct | Bigram accepted right/wrong/abstain | Unseen bags, types | On unseen bags, right/wrong/abstain'),
        ('All held tokens, refusal and contiguous reading',
         'Challenge | Tokens | Bigram right/wrong/abstain | Position right/wrong/abstain | Oracle right/wrong/abstain | Budget abstentions (bigram) | Longest accepted run, bigram / given order'),
        ('Collision limits and wrong controls',
         'Challenge | Ambiguous bags / affected tokens | Modal ceiling tokens / types | Bigram / position / dictionary top correct | Wrong-language top correct / wrong | Wrong-key confident right/wrong | Shuffled-reference confident right/wrong')]
    for section,(title,header) in enumerate(sections):
        result.extend(['','## '+title,'','| '+header+' |','|'+'---|'*(header.count('|')+1)])
        for lang,genre in FILES:
            d=json.loads((ROOT/f'order_recovery_{lang}_{genre}.json').read_bytes())
            for block in ('prior_held','next_block'):
                if block not in d['blocks']:continue
                b=d['blocks'][block];m=b['methods']
                name=lang+(' sonnets' if genre=='sonnets' else '')+(' +1,000' if block=='next_block' else '')
                def s(method,group='all/tokens'):return m[method]['strata'][group]
                methods=['graph/bigram','graph/position','oracle/bigram']
                unit='unfamiliar_reference_form/types'
                g=s(methods[0],unit);allg=s(methods[0]);new=s(methods[0],'unseen_reference_bag/types')
                accepted=['accepted_correct','accepted_wrong','accepted_abstain']
                if section==0:
                    row=[name,g['n'],*[s(i,unit).get('top_correct',0) for i in methods],counts(g,*accepted),new['n'],counts(new,*accepted)]
                elif section==1:
                    row=[name,b['n'],*[counts(s(i),*accepted) for i in methods],allg.get('cap',0),
                         str(m[methods[0]]['runs']['maximum'])+' / '+str(m['graph/as_given']['runs']['maximum'])]
                else:
                    row=[name,counts(b,'collision_bags','collision_tokens'),counts(b,'oracle_modal_tokens','oracle_modal_types'),
                         '/'.join(str(s(i).get('top_correct',0)) for i in methods[:2]+['graph/dictionary']),
                         counts(s('graph/wrong_language'),'top_correct','top_wrong'),
                         counts(s('wrong_key/bigram'),*accepted[:2]),counts(s('graph/shuffled_reference'),*accepted[:2])]
                result.append('| '+' | '.join(map(str,row))+' |')
    return '\n'.join(result)+'\n'


if __name__=='__main__':print(digest())
