"""Apply the external exercise to the actual sign-independent admissions and sheet sizes."""
from collections import Counter
from pathlib import Path
import json
from tools.homophone_exchangeability import simulate
from tools.relative_key_challenge import books


def main():
    volumes=json.loads(Path('results/preparation/exchangeability_opportunity.json').read_bytes())
    result=[]
    for case,record in volumes.items():
        layout=case.split('/')[1]
        sizes=[record[s+'_block_sizes'] for s in ('fit','held')]
        titles=('GEN','EXO') if layout=='A' else ('NUM','DEU')
        for language in ('Arabic','Latin'):
            words=[]
            for name,blocks in zip(titles,sizes):
                n=sum(blocks)
                words.append([w for w in books(language,name,n*3) if len(w)>=2][:n])
                assert len(words[-1])==n
            counts=Counter(''.join(words[0]))
            common=sorted(counts,key=lambda c:(-counts[c],c))[:10]
            for kind in ('independent','bijection','context','cycle'):
                for r in range(12 if kind=='independent' else 1):
                    result.append(simulate(language,case,words,sizes,common,kind,r,True))
    path=Path('results/preparation/homophone_matched_volumes.json')
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(len(result),'panels')


if __name__=='__main__':main()
