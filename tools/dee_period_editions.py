"""Earlier deposited readings of the exposed Dee passage under the frozen detector."""
import re
import unicodedata
import zipfile

from tools.dee_period_control import SOURCE, detect, opaque, write, fundamental, recipes, models

def grade(name, text):
    ids=opaque(text,name)
    call,top,scores=detect(ids)
    return dict(length=len(text),raw_top=top,call=call,
                candidate_z={p:round(scores[p][0],4) for p in (3,5,9,15,45,90) if p in scores})

def run():
    front=(SOURCE/'paper3.txt').read_text('utf8').split('3.1 Transcription of the Ciphertext\nHermeticae Philosophiae medulla.\n')[1]
    back=(SOURCE/'paper4.txt').read_text('utf8').split('3.2 Transcription of the Table')[0]
    faces=unicodedata.normalize('NFKC',front+back).split('Page 2')
    assert [len(x.strip().splitlines()) for x in faces]==[18,20]
    results={}
    for side,text in zip(('13v','13r'), faces,strict=True):
        def parts(s):
            return [''.join(re.findall('[a-z]+',x.lower())) for x in re.split(r'\[[^]]*\]',s)]
        for name,unit in [('face',text)]+[(str(i),line) for i,line in enumerate(text.strip().splitlines(),1)]:
            for j,s in enumerate(parts(unit),1):
                if s:
                    key=f'{side}/{name}/{j}'
                    results[key]=grade(key,s)
    # Archive transcription is a distinct source, with many physical wraps rejoined.
    with zipfile.ZipFile(SOURCE/'data.zip') as z:
        raw=z.read('dee2')
    stream=''.join(re.findall('[a-z]+',raw.decode('ascii').lower()))
    results['author_archive_dee2_whole']=grade('author_archive_dee2',stream)
    write('earlier_editions',results)
    sizes=sorted({r['length'] for r in results.values()})
    controls={}
    for i,(address,words) in enumerate(list(recipes())[:16]):
        panel='development' if i<8 else 'challenge'
        true,arms=models(words,panel,i%8)
        controls[address]=dict(panel=panel,true_period=true,by_length={
            n:{name:detect(ids[:n])[:2] for name,ids in arms.items()} for n in sizes})
    write('earlier_edition_controls',controls)
    # Verify the equivalent rows from the page headed "corrected form", Fig 5.
    alphabet='abcdefghiklmnopqrstuwxyz'
    upper,lower=alphabet[:12],alphabet[12:]
    rows={}
    for k in range(12):
        shift=(k+1)%12
        bottom=lower[shift:]+lower[:shift]
        if k==0:
            assert bottom=='opqrstuwxyzn'
        mapping=dict(zip(upper+bottom,bottom+upper,strict=True))
        assert all(mapping[mapping[x]]==x for x in alphabet)
        signature=''.join(mapping[x] for x in alphabet)
        for index in (2*k,2*k+1):
            rows[alphabet[index]]=signature
    phrase='sicalteriasonaureafeliciportabisuelleracolcho'
    assert len(set(rows.values()))==12 and fundamental([rows[c] for c in phrase])==45
    write('table_check',dict(number_of_distinct_substitutions=12,row_classes=[alphabet[i:i+2] for i in range(0,24,2)],
        equivalent_rows_in_key=len(set(rows[c] for c in phrase)),fundamental=45))
    # Separately exposed external demonstration. No plaintext enters detect().
    first='shmghozxkwxfg'
    def decode(phase):
        return ''.join(rows[phrase[(phase+i)%45]][alphabet.index(c)] for i,c in enumerate(first))
    assert decode(0)[5:]=='diaphano' and decode(1)[5:]=='lceymcnu'
    write('exposed_word_check',dict(cipher_offsets_one_based=[6,13],phase_zero=decode(0)[5:],
          phase_one=decode(1)[5:],grade='Edinburgh Dc.1.30 f.64r, first recipe line, word 3; Ambix fig.7'))
if __name__=='__main__':
    run()

