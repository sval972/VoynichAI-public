import random
from src.statistics.answer_count_projection import project_string
def finite_cases():
    rng=random.Random(675)
    for i in range(4096):
        p=rng.choice([2,3,5]);m=rng.randrange(1,6);n=rng.randrange(1,5);k=rng.randrange(1,3);A=[[rng.randrange(4) for _ in range(n)] for _ in range(m)];B=[[rng.randrange(p) for _ in range(k)] for _ in range(m)];yield dict(case_id=i,A=A,B=B,prime=p)
def chunk_controls():
    rng=random.Random(67501)
    for i in range(256):
        n=rng.randrange(2,13);view=['NONLAYOUT_LITERAL_V1','LETTER_LITERAL_FOLD_V1'][i%2];chunks=[''.join(rng.choice(['a','B','ß','Ä','*','?',' ','\t']) for _ in range(rng.randrange(4))) for _ in range(n)];lines=[[rng.randrange(n) for _ in range(rng.randrange(1,30))] for _ in range(rng.randrange(1,40))];A=[[line.count(j) for j in range(n)] for line in lines];answers=[''.join(chunks[j] for j in line) for line in lines];projected=[project_string(text,view) for text in chunks];alphabet=sorted(set(''.join(projected)));B=[[project_string(text,view).count(c) for c in alphabet] for text in answers];X=[[text.count(c) for c in alphabet] for text in projected];yield dict(case_id=i,A=A,B=B,prime=101,answer_view=view,alphabet=alphabet,chunks=chunks,source_lines=lines,answers=answers,known_integer_count_map=X)
