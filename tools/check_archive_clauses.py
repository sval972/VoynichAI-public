"""Offline documentary checks for the ten local standards snapshots only."""
from hashlib import sha256
from pathlib import Path
from io import BytesIO
import re
import sys

root = Path(__file__).resolve().parents[1]
base = root/'reports/standards_review'
cache = root/'.cache/standards20261223'
sys.path.insert(0,str(root/'environments/E560_pypdf610'))
from pypdf import PdfReader


def require(x,label):
    if not x:
        raise ValueError(label)


def main():
    names = {'iiif21.html','iiif30.html','fadgi.pdf','meta.pdf','premis.pdf','errata.html',
             'mix.html','mix.xsd','niso.html','niso.pdf'}
    docs, urls = {}, {}
    for line in (base/'SOURCES.md').read_text('utf8').splitlines():
        if not line.startswith('|') or 'https://' not in line:
            continue
        _,name,title,_,checksum,_ = line.split('|')
        require(name in names and name not in docs,name)
        url = title.split('](')[1][:-1]
        b = (cache/name).read_bytes()
        require(sha256(b).hexdigest()==checksum.strip(chr(96)),name)
        urls[url] = name
        if name.endswith('.pdf'):
            pdf = PdfReader(BytesIO(b))
            docs[name] = [' '.join(p.extract_text().split()) for p in pdf.pages]
        else:
            docs[name] = b.decode('latin1' if name in {'mix.html','errata.html'} else 'utf8')
    require(set(docs)==names and len(urls)==10,'ledger')
    n=0
    for filename in ('README.md','SIZE.md','CAPTURE.md','RECORDS.md','SOURCES.md'):
        for link in re.findall(r'\]\(([^)]+)\)',(base/filename).read_text('utf8')):
            url,_,anchor=link.partition('#')
            if url.startswith('https://'):
                obj=docs[urls[url]]
                if anchor.startswith('page='):
                    require(isinstance(obj,list) and 1<=int(anchor[5:])<=len(obj),anchor)
                elif anchor:
                    require('id="'+anchor+'"' in obj,anchor)
            else:
                require((base/url).is_file(),url)
            n+=1
    for f,labels in {
        'iiif21.html':('2.1.1','2017-06-09','rounding method is implementation specific',
                       'maintains the aspect ratio','sizeAboveFull'),
        'iiif30.html':('3.0.0','2020-06-03','as closely as possible','rounding method is implementation specific',
                       'sizeUpscaling'),
        'errata.html':('eventDetailInformation','linkingObjectRole'),
        'mix.html':('mix.xsd','2.0'),
        'niso.html':('17937','Z39.87-2006')
    }.items():
        for term in labels:
            require(term in docs[f],(f,term))
    for tag in ('imageWidth imageHeight ObjectIdentifier Fixity fileSize SpatialMetrics samplingFrequencyPlane '
                'samplingFrequencyUnit xSamplingFrequency ySamplingFrequency SourceID SourceSize TargetData '
                'TargetID externalTarget performanceData ChangeHistory ImageProcessing dateTimeProcessed '
                'sourceData ProcessingSoftware processingActions PreviousImageMetadata').split():
        require('name="'+tag+'"' in docs['mix.xsd'],tag)
    for name,checks in {
        'fadgi':{12:'2.4.1 Sampling Frequency',16:'2.4.9 Reproduction Scale Accuracy',
                 18:'2.4.12 Skew',27:'3.1 Bound Volumes',29:'access files',
                 92:'7.4.2 Reference Targets',93:'same session',105:'10.1 Inspection',106:'Completeness'},
        'meta':{2:'3.0 Unported',44:'4.0 International',6:'preservation masters',
                21:'2.14 Sampling rate',22:'2.16 Obtained sampling rate',23:'2.21 Geometric distortion',
                26:'2.26 Technical metadata',30:'3.2 Workflow targets',31:'production day',35:'4.1 Cropping'},
        'premis':{47:'1.1 objectIdentifier',69:'1.5.2 fixity',74:'1.5.3 size',95:'1.5.7 objectCharacteristicsExtension',
                  127:'1.13 relationship',141:'1.14 linkingEventIdentifier',148:'2.1 eventIdentifier',
                  153:'2.4 eventDetailInformation',165:'2.7 linkingObjectIdentifier',168:'2.7.3 linkingObjectRole'},
        'niso':{32:'7.1.1 imageWidth',33:'xSamplingFrequency = imageWidth',47:'8.1.2 SourceID',
                49:'8.1.3.1 SourceXDimension',85:'9.1.1 samplingFrequencyPlane',86:'xSamplingFrequency = imageHeight',
                97:'9.3.1 targetType',99:'9.3.4 performanceData',103:'10.1.2 sourceData',
                106:'10.1.6 processingActions',107:'10.2 Previous Image Metadata'}
    }.items():
        for number,term in checks.items():
            require(term in docs[name+'.pdf'][number-1],(name,number,term))
    print('Verified 10 source digests,',n,'link occurrences, anchors, terms and PDF clause locations.')


if __name__=='__main__':
    main()
