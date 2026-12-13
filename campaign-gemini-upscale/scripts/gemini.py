"""One new take or one approved upscale. Offline unless --execute is specified."""
from pathlib import Path
from PIL import Image
import argparse, base64, hashlib, io, json, os, re, sys

MODEL = 'gemini-nano-banana-3'
URL = 'https://generativelanguage.googleapis.com/v1beta/models/' + MODEL + ':generateContent'
FORMATS = {'JPEG':('image/jpeg','.jpg'),'PNG':('image/png','.png'),'WEBP':('image/webp','.webp')}
def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def check(ok, why):
    if not ok:
        raise ValueError(why)

def decode(raw):
    with Image.open(io.BytesIO(raw)) as im:
        check(im.format in FORMATS and getattr(im,'n_frames',1)==1, 'Use one JPEG, PNG or WebP')
        im.load()
        return im.size, FORMATS[im.format]

def prepare(opt):
    check(re.fullmatch(r'[a-zA-Z0-9_-]{1,48}',opt.take), 'Choose a safe take ID')
    up=opt.mode=='upscale'
    parts,hashes=[],[]
    cfg={'responseModalities':['IMAGE']}
    size='8K' if up else '2K'
    if up:
        check(len(opt.source)==1 and opt.reviews and not opt.brief,'Upscale one selected file with --reviews and no brief')
        cfg['imageConfig']={'task':'UPSCALE','imageSize':size}
    else:
        check(opt.brief and not opt.reviews,'Supply --brief for a shoot')
        cfg['imageConfig']={'imageSize':size,'aspectRatio':'3:4'}
        cfg['thinkingConfig']={'thinkingLevel':'HIGH'}
    for path in opt.source:
        raw=path.read_bytes()
        wh,(mime,ext)=decode(raw)
        h=digest(raw)
        if up:
            rows=json.loads(opt.reviews.read_text(encoding='utf-8'))
            reviewed=[x for x in rows if x['file']==path.name]
            check(len(reviewed)==1 and reviewed[0]['status']=='select' and reviewed[0]['sha256']==h,
                  'Review this exact file and export selection.json first')
            check(wh[0]*4==wh[1]*3 and 2000<=wh[1]<3000,'Expected a portrait 3:4 2K original')
        parts.append({'inlineData':{'mimeType':mime,'data':base64.b64encode(raw).decode('ascii')}})
        hashes.append(h)
    brief=''
    if not up:
        brief=opt.brief.read_text(encoding='utf-8').strip()
        check(brief,'Empty brief')
        parts.append({'text':brief})
    facts={'model':MODEL,'take':opt.take,'size':size,'sources':hashes,'config':cfg,
           'brief_sha256':digest(brief.encode()) if brief else None}
    return facts,{'contents':[{'role':'user','parts':parts}],'generationConfig':cfg}

def extract(response):
    check(response.get('modelVersion')==MODEL,'Check returned model version')
    parts=[p['inlineData'] for c in response.get('candidates',[])
           for p in c.get('content',{}).get('parts',[]) if p.get('inlineData') and not p.get('thought')]
    check(len(parts)==1,'Expected one output image. Inspect the service result before retrying')
    raw=base64.b64decode(parts[0]['data'],validate=True)
    wh,(mime,ext)=decode(raw)
    check(mime==parts[0]['mimeType'],'Unexpected MIME type')
    return raw,wh,ext

def run(opt):
    facts,payload=prepare(opt)
    layer=facts['size']
    target=opt.folder/layer
    receipt=opt.folder/'receipts'/layer/(opt.take+'.json')
    lock=receipt.with_suffix('.pending')
    depleted=opt.folder/'billing-stop'
    check(not (receipt.exists() or lock.exists() or list(target.glob(opt.take+'.*'))),'Take already exists or needs reconciliation')
    if not opt.execute:
        print(json.dumps(facts,indent=2))
        return
    import requests
    check(not depleted.exists(),'Billing stopped. Reconcile project funding before removing billing-stop')
    key=os.environ.get('GEMINI_API_KEY')
    check(key,'GEMINI_API_KEY is missing')
    target.mkdir(parents=True,exist_ok=True)
    receipt.parent.mkdir(parents=True,exist_ok=True)
    with lock.open('x',encoding='utf-8') as f:
        json.dump(facts,f)
    try:
        r=requests.post(URL,headers={'x-goog-api-key':key},json=payload,
                        allow_redirects=False,timeout=(240,650))
    except requests.RequestException:
        raise ValueError('Transport failure. Check the pending take before retrying') from None
    if r.status_code!=200:
        if r.status_code==402:
            depleted.write_text('402',encoding='utf-8')
        if r.status_code in (400,401,402,403,404,429):
            lock.unlink()
        raise ValueError('Service returned HTTP '+str(r.status_code)+'. Stop and check this job')
    response=r.json()
    raw,wh,ext=extract(response)
    check(digest(raw) not in facts['sources'],'Output repeats a source')
    valid=wh[0]*4==wh[1]*3 and (2000<=wh[1]<3000 if layer=='2K' else wh[1]>=8000)
    if layer=='8K':
        valid=valid and wh==tuple(4*n for n in decode(opt.source[0].read_bytes())[0])
        check(digest(opt.source[0].read_bytes())==facts['sources'][0],'Original changed')
    if not valid:
        target=opt.folder/'quarantine'/layer
        target.mkdir(parents=True,exist_ok=True)
    f=target/(opt.take+ext)
    with f.open('xb') as output:
        output.write(raw)
    facts.update(file=f.name,sha256=digest(raw),dimensions=wh,valid_size=valid,
                 usage=response.get('usageMetadata',{}),response_id=response.get('responseId'))
    with receipt.open('x',encoding='utf-8') as dest:
        json.dump(facts,dest,indent=2)
    lock.unlink()
    check(valid,'Unanticipated dimensions. Result held in quarantine')
    print(f,*wh,facts['sha256'])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['shoot','upscale'])
    p.add_argument('folder',type=Path)
    p.add_argument('take')
    p.add_argument('--source',action='append',type=Path,required=True)
    p.add_argument('--brief',type=Path)
    p.add_argument('--reviews',type=Path)
    p.add_argument('--execute',action='store_true')
    try:
        run(p.parse_args())
    except (ValueError,KeyError,TypeError,OSError) as e:
        sys.exit(str(e))

if __name__=='__main__':
    main()
