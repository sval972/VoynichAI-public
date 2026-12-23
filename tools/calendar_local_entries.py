"""Descriptive transfer from the edited Oxford mnemonic to independently dated print fields."""
from calendar import monthrange
from hashlib import sha256
from html import unescape
from pathlib import Path
import json
import re


# Appendix B, ff. 5v–25v. January and July were exposed before selection.
# Each key identifies the named feast, permitting Latin inflections. February 24
# is explicitly disputed (Mathias in the verse, Matthew in the English table).
DONOR = {
    2: [(2,'purific'),(5,'agath'),(22,'petri'),(24,None),(27,'audebert|aud(e|o)bert|aubert')],
    3: [(1,'albini'),(12,'gregor'),(25,'annunci|annunt')],
    4: [(4,'ambros'),(10,'leonis'),(23,'georg'),(25,'marci')],
    5: [(1,'iacobi|jacobi'),(3,'crucis'),(6,'iohannis|johannis'),(9,'nicol'),(16,'honor'),(26,'august')],
    6: [(11,'barnab'),(24,'iohannis|johannis'),(25,'elig'),(29,'petri')],
    8: [(1,'petri'),(10,'laur'),(15,'assump'),(24,'barthol'),(29,'iohannis|johannis')],
    9: [(1,'egid|aegid'),(8,'nativitas.*marie'),(12,'turin'),(14,'crucis'),(21,'math|matth'),(25,'firmin'),(27,'cosm'),(29,'mich')],
    10: [(1,'remig'),(4,'francisc'),(9,'dion'),(18,'luce|luca'),(21,'mili.*virg'),(25,'crisp'),(28,'s[iy]mon'),(31,'quint')],
    11: [(1,'omnium sanct'),(2,'animar|defunct'),(11,'martin'),(23,'clement'),(25,'cath|kath'),(29,'saturn'),(30,'andree')],
    12: [(1,'elig'),(4,'barbar'),(6,'nicol'),(8,'concep'),(13,'lucie'),(21,'thom'),(25,'nativitas domini'),(27,'iohannis|johannis'),(28,'innocent')],
}


def main():
    path = Path('cache/calendar-control/perg26bkal.html')
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == '3ead902b3339daf580f1ed5097cddf7c9e50f93d3e18a312f2a714ae7689a3d4'
    fields = {}
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>',raw.decode('latin1'),re.I|re.S):
        cells = [unescape(re.sub('<[^>]*>','',v)).strip().lower()
                 for v in re.findall(r'<td[^>]*>(.*?)</td>',row,re.I|re.S)]
        if len(cells) != 4 or not re.fullmatch(r'\d\d\.\d\d',cells[0]): continue
        d,m = map(int,cells[0].split('.'))
        assert (m,d) not in fields
        fields[m,d] = cells[-1]
    assert len(fields) == 365
    def grade(m,d,pattern):
        field = fields[m,d]
        if pattern is None: return 'ambiguous'
        if not field: return 'blank'
        return 'match' if re.search(pattern,field) else 'other'
    result={}
    for m,entries in DONOR.items():
        n=monthrange(1511,m)[1]
        digest=sha256(f'Rawlinson E40/{m}'.encode()).digest()
        shift=int.from_bytes(digest[:8],'big') % n
        direction=(-1 if digest[8]&1 else 1)
        anchors=entries[:2]
        slots=[(shift+direction*(day-1)) % n for day,_ in anchors]
        solutions=[]
        for candidate in range(1,13):
            if monthrange(1511,candidate)[1]!=n:continue
            for sign in (-1,1):
                for offset in range(n):
                    dates=[(sign*v+offset)%n+1 for v in slots]
                    if all(grade(candidate,d,p)=='match' for d,(_,p) in zip(dates,anchors)):
                        solutions.append((candidate,sign,offset))
        # The diagnostic evaluates the imported names at their calendar address
        # only if the two selected local anchors check and locate it uniquely.
        status=[grade(m,d,p) for d,p in anchors]
        identified=len(solutions)==1 and solutions[0][0]==m and status==['match']*2
        result[m]=dict(anchor_status=status,solutions=len(solutions),equal_length_months=sum(
            monthrange(1511,k)[1]==n for k in range(1,13)),later=[
            [d,grade(m,d,p) if identified else 'abstain'] for d,p in entries[2:]])
        print(m,status,len(solutions),[(d,fields[m,d],g) for d,g in result[m]['later']])
    Path('results/preparation/calendar_local_entries.json').write_text(json.dumps(
        dict(dated_fields=len(fields),empty_fields=sum(not f for f in fields.values()),months=result),indent=2)+'\n')


if __name__=='__main__':main()
