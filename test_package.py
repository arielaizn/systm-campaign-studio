"""Offline package checks. Optionally replay a matching original and upscale through a mock transport."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from types import SimpleNamespace
from contextlib import redirect_stdout
import argparse, base64, hashlib, io, json, os, runpy, shutil, yaml

ROOT=Path(__file__).resolve().parent

def script(name,helper):
    return runpy.run_path(str(ROOT/('campaign-'+name)/'scripts'/(helper+'.py')))

def require(ok):
    if not ok:
        raise ValueError('Failed package self-test')

def refusal(fn):
    try:
        fn()
    except (FileExistsError,ValueError):
        return
    raise ValueError('Operation should have been rejected')

def test(tmp):
    setup=runpy.run_path(str(ROOT/'install.py'))
    target=tmp/'installation'
    require(setup['install'](target)==9 and not target.exists())
    require(setup['install'](target,True)==9 and setup['install'](target,True)==0)
    laws=set()
    for skill in target.glob('campaign-*'):
        text=(skill/'SKILL.md').read_text(encoding='utf-8')
        meta=yaml.safe_load(text.split('---')[1])
        ui=yaml.safe_load((skill/'agents/openai.yaml').read_text(encoding='utf-8'))
        require(meta['name']==skill.name and '$'+skill.name in ui['interface']['default_prompt'])
        laws.add(text.split('## חוק יסוד')[1].strip().split('\n\n')[1])
    require(len(laws)==1)
    (target/'campaign-studio/SKILL.md').write_text('Edited')
    refusal(lambda:setup['install'](target,True))
    compiler=script('continuity','briefs')['compile_briefs']
    # The compiler hashes bytes only. This fixture is never used as an image.
    master=tmp/'master.jpg'
    master.write_bytes(b'local hashing test')
    for name in ('luneor','orvane','vessa'):
        config=tmp/'look.json'
        shutil.copyfile(ROOT/'campaign-studio/references'/(name+'.json'),config)
        rows=compiler(config,tmp/name)
        require([r['id'] for r in rows]==[f'{i:02d}' for i in range(1,21)])
        require(all(r['sha256']==hashlib.sha256(master.read_bytes()).hexdigest() for r in rows))
    print('Nine skills, safe install, one continuity rule and 60 briefs passed')

def replay(tmp,original,upscaled):
    api=script('gemini-upscale','gemini')
    review=script('selects','review')['make']
    pack=script('studio','deliver')['pack']
    master=tmp/'master.jpg'
    shutil.copyfile(original,master)
    # Use a different file for the identity fixture. No request will leave this process.
    source=tmp/'reference.jpg'
    shutil.copyfile(upscaled,source)
    folder=tmp/'run'
    decisions=tmp/'selection.json'
    shot=SimpleNamespace(mode='shoot',folder=folder,take='02',source=[source],
                         brief=tmp/'luneor/02.txt',reviews=None,execute=True)
    low=folder/'2K/02.jpg'
    up=SimpleNamespace(mode='upscale',folder=folder,take='02',source=[low],
                       brief=None,reviews=decisions,execute=True)
    def post(url,headers,json,**kwargs):
        size=json['generationConfig']['imageConfig']['imageSize']
        parts=json['contents'][0]['parts']
        require(url==api['URL'] and not kwargs['allow_redirects'])
        if size=='8K':
            require(len(parts)==1 and base64.b64decode(parts[0]['inlineData']['data'])==original.read_bytes())
        f=upscaled if size=='8K' else original
        data=base64.b64encode(f.read_bytes()).decode()
        val={'inlineData':{'mimeType':'image/jpeg','data':data}}
        result={'modelVersion':api['MODEL'],'candidates':[{'content':{'parts':[val]}}]}
        return SimpleNamespace(status_code=200,json=lambda:result)
    with patch('requests.post',side_effect=post) as client, patch.dict(os.environ,GEMINI_API_KEY='offline-fixture'),redirect_stdout(io.StringIO()):
        shot.execute=False
        api['run'](shot)
        require(client.call_count==0)
        shot.execute=True
        api['run'](shot)
        refusal(lambda:api['run'](shot))
        review(folder/'2K',tmp/'review','02.jpg',1)
        row={'status':'pending','file':'02.jpg','sha256':api['digest'](low.read_bytes())}
        decisions.write_text(json.dumps([row]))
        refusal(lambda:api['run'](up))
        row.update(status='select')
        decisions.write_text(json.dumps([dict(row,sha256='wrong')]))
        refusal(lambda:api['run'](up))
        decisions.write_text(json.dumps([row]))
        api['run'](up)
        require(client.call_count==2)
        require(pack(folder,decisions,tmp/'ready.zip',1,True)==2)
        refusal(lambda:pack(folder,decisions,tmp/'wrong.zip',2,True))
        client.side_effect=None
        client.return_value=SimpleNamespace(status_code=402)
        shot.take='03'
        refusal(lambda:api['run'](shot))
        refusal(lambda:api['run'](shot))
        require(client.call_count==3 and (folder/'billing-stop').is_file())
    print('Offline replay, review, rejection, source binding, paired archive and billing stop passed')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pair',nargs=2,type=Path,metavar=('ORIGINAL_JPEG','UPSCALED_JPEG'))
    opt=p.parse_args()
    with TemporaryDirectory() as folder:
        tmp=Path(folder)
        test(tmp)
        if opt.pair:
            replay(tmp,*opt.pair)
