"""Fixed bibliographic hypothesis, not a historical identity assertion."""
from urllib.parse import urlencode
QUERY='title:("medical botany") AND creator:(Woodville) AND mediatype:texts'
FIELDS=['identifier','title','creator','year','date','volume','collection','mediatype']
URL='https://archive.org/advancedsearch.php?'+urlencode([('q',QUERY)]+[('fl[]',x)for x in FIELDS]+[('sort[]','identifier asc'),('rows','10'),('page','1'),('output','json')])
CAP=524288
