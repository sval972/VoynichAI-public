"""Fixed new-work bibliographic hypothesis; no source identity established."""
from urllib.parse import urlencode
QUERY='title:("American medicinal plants") AND creator:(Millspaugh) AND mediatype:texts'
FIELDS=['identifier','title','creator','year','date','volume','collection','mediatype']
URL='https://archive.org/advancedsearch.php?'+urlencode([('q',QUERY)]+[('fl[]',x) for x in FIELDS]+[('sort[]','identifier asc'),('rows','10'),('page','1'),('output','json')])
CAP=524288
