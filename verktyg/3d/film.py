"""Skrollfilmen: långt kastanjebrunt hår klipps, färgas koppar och får vågor. python3 film.py <utmapp> <bredd> <samples> <start> <steg> <antal>"""
import sys,os,math,numpy as np,bpy
from mathutils import Vector
import har
ut,w,sp,i0,st,N=sys.argv[1],*map(int,sys.argv[2:7]); os.makedirs(ut,exist_ok=True)
S,k=har.scen(None,None,None,w,sp); mt=harm=har.harmat('kastanj','koppar'); S.render.use_persistent_data=False
mj=lambda f,a,b:(lambda x:x*x*(3-2*x))(min(1,max(0,(f-a)/(b-a))))
lj=lambda f,a,b:min(1,max(0,(f-a)/(b-a)))
for i in range(i0,N,st):
    fil=f'{ut}/{i:03d}.png'
    if os.path.exists(fil): continue
    f=i/(N-1); kl=max(1e-6,lj(f,.13,.45)); K=har.stran("axel","vagor",amp=mj(f,.66,1),klipp=kl); n,m,_=K.shape; nb=17000*5
    u=np.linspace(0,1,m)[None]; g=np.random.default_rng(2); nb=har.SPAR['v'][-1]; c=-.35+1.75*lj(f,.43,.73); F=np.clip((c-u-g.normal(size=(n,1))*.07)/.3,0,1); F=F*F*(3-2*F); F[nb:]=0
    o=har.lagg(S,K,mt,F); v=math.radians(-24+(24+11.0)*mj(f,-.25,1.0)); R=16.8; k.location=(R*math.sin(v),R*math.cos(v),.5); k.rotation_euler=(Vector((0,0,-1.42))-k.location).to_track_quat('-Z','Y').to_euler()
    S.render.filepath=fil+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(fil+'.tmp.png',fil); h=o.data; bpy.data.objects.remove(o); bpy.data.hair_curves.remove(h)
