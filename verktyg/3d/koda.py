"""Packar filmen och frisyrerna till sajten. python3 koda.py <sajtmapp>   (TEST=1 fyller luckor med närmaste bild)"""
import sys,os,io,glob,struct
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
P=sys.argv[1]; T=os.environ.get('TEST'); N=96
for d in ('film','bilder/frisyrer','bilder/prov'): os.makedirs(f'{P}/{d}',exist_ok=True)
def avif(im,q,s=6): o=io.BytesIO(); im.save(o,'AVIF',quality=q,speed=s); return o.getvalue()
R=[i for i in range(N) if os.path.exists(f'film/{i:03d}.png')]
if not T: assert len(R)==N,len(R)
las=lambda i:Image.open(f'film/{min(R,key=lambda j:abs(j-i)):03d}.png').convert('RGBA')
with ThreadPoolExecutor(4) as ex:
    for f,w,q in (('d',800,50),('m',560,46)):
        B=list(ex.map(lambda i:avif(las(i).resize((w,w*6//5),Image.LANCZOS),q),range(N))); tagna=set()
        for k,s in enumerate((8,2,1)):
            d=b''
            for i in [*range(0,N,s)]+([N-1] if k==0 else []):
                if i in tagna: continue
                tagna.add(i); d+=struct.pack('<HI',i,len(B[i]))+B[i]
            open(f'{P}/film/{f}{k}.bin','wb').write(d)
        print('film',f,sum(map(len,B))//1000,'kB')
    las(0).save(f'{P}/film/start.avif',quality=60,speed=4); las(0).resize((560,672),Image.LANCZOS).save(f'{P}/film/start-m.avif',quality=55,speed=4)
    L=[f'{l}-{f}-{n}' for l in ('kort','page','axel','lang') for f in ('rakt','vagor','lockar') for n in ('svart','kastanj','koppar','blond','silver','balayage')]
    def b(n):
        p=f'bild/{n}.png'
        if not os.path.exists(p):
            assert T,n
            g=sorted(glob.glob(f'bild/{n.split("-")[0]}-*[a-z].png')) or sorted(glob.glob('t_*.png')); p=g[hash(n)%len(g)]
        im=Image.open(p).convert('RGBA'); a=avif(im.resize((960,1152),Image.LANCZOS),58); m=avif(im.resize((560,672),Image.LANCZOS),54)
        open(f'{P}/bilder/frisyrer/{n}.avif','wb').write(a); open(f'{P}/bilder/frisyrer/{n}-m.avif','wb').write(m); return len(a),len(m)
    S=list(ex.map(b,L)); print('frisyrer',[sum(x)//len(x)//1000 for x in zip(*S)],'kB i snitt, totalt',sum(map(sum,S))//1000)
for n in ('svart','kastanj','koppar','blond','silver','balayage'):
    p=f'prov/{n}.png'
    if not os.path.exists(p): assert T; p=sorted(glob.glob('film/???.png'))[0]; im=Image.open(p).convert('RGB').crop((240,350,480,750))
    else: im=Image.open(p).convert('RGB')
    im.resize((600,1000),Image.LANCZOS).save(f'{P}/bilder/prov/{n}.avif',quality=55,speed=4); im.resize((120,200)).crop((0,40,120,160)).save(f'{P}/bilder/prov/{n}-s.avif',quality=50)
