from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import gzip,json,shutil,subprocess,uuid,re
p=Path(__file__).resolve().parent
source=p/'Source Icons'
out=p/'Colored Icons'
icons=sorted(out.glob('*.png'))
assert len(icons)==76
title='Everyday Objects - Color Edition'; jar=p/(title+'.iconjar')
(jar/'icons').mkdir(parents=True,exist_ok=True)
uid=lambda n:str(uuid.uuid5(uuid.NAMESPACE_URL,'everyday-objects-color-edition/'+n)).upper()
sid=uid(title); stamp='2026-12-19 12:00:00'
m={'meta':{'version':2,'build':{'version':'50604','build':'2.11.4'},'date':stamp},
   'sets':{sid:{'date':stamp,'licence':'','name':title,'sort':0,'identifier':sid}},'licences':{},'groups':{},'items':{}}
def test_and_pack(path):
    im=lambda f,*flags:subprocess.check_output(['magick',str(f),*flags])
    original=source/path.name
    w,h=map(int,im(path,'-format','%w %h','info:').split())
    a=['-alpha','extract','-depth','8','gray:-']
    assert im(path,*a)==im(original,*a),path.name
    n=path.stem
    i=uid(n); fn=re.sub('[^a-z0-9]+','-',n.lower()).strip('-')+'.png'
    shutil.copyfile(path,jar/'icons'/fn)
    return i,{'height':h,'width':w,'date':stamp,'identifier':i,'parent':sid,'file':fn,'type':1,'unicode':'',
          'tags':'Everyday Objects,Color Edition,Skeuomorphic,'+n.replace(' ',', '),'name':n}
with ThreadPoolExecutor(5) as pool:
    m['items'].update(pool.map(test_and_pack,icons))
assert len(list((jar/'icons').glob('*.png')))==len(set(v['file'] for v in m['items'].values()))==76
(jar/'META').write_bytes(gzip.compress(json.dumps(m).encode(),mtime=0))
print('76 of 76 masks match the source exactly; all package files present.')
