"""Hår i Cycles: huvudet bakifrån i en frisörkappa. Varje strå läggs för sig.
python3 har.py <langd> <form> <nyans> <ut.png> [bredd] [samples]"""
import bpy, numpy as np, sys, math
from scipy.spatial import cKDTree
D=bpy.data
rng=np.random.default_rng(7)
# ---------- kroppen som avståndsfunktion (1 enhet = 10 cm, +y är mot kameran) ----------
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ell(p,c,r):
    q=(p-np.array(c)); r=np.array(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def kaps(p,a,b,ra,rb):
    a=np.array(a,float); b=np.array(b,float); ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def huvud(p): return smin(ell(p,(0,.12,.1),(.76,.92,.98)),ell(p,(0,-.3,-.45),(.56,.62,.78)),.25)
def hals(p): return kaps(p,(0,0,-.5),(0,.12,-2.2),.48,.55)
def oron(p):
    q=np.concatenate([np.abs(p[...,0:1]),p[...,1:]],-1)-np.array([.82,-.02,-.12]); a=.5; x=q[...,0]*np.cos(a)-q[...,1]*np.sin(a); y=q[...,0]*np.sin(a)+q[...,1]*np.cos(a)
    q=np.stack([x,y,q[...,2]],-1); return np.maximum(ell(q,(0,0,0),(.07,.2,.31)),-ell(q,(.1,-.03,.02),(.09,.13,.22)))
def kropp(p):
    a=np.abs(p[...,0:1]); q=np.concatenate([a,p[...,1:]],-1)
    d=smin(kaps(q,(.0,.1,-2.12),(1.5,.12,-2.5),.5,.44),kaps(q,(1.5,.12,-2.5),(2.0,.1,-5.5),.46,.62),.35)
    return smin(d,ell(q,(0,.1,-4),(1.75,.85,1.9)),.5)
HANG=[True]
def fall(p): return kaps(p*np.array([.73,1,1],np.float32),(0,.50,.0) if HANG[0] else (0,.40,-.45),(0,.54,-2.0),.5,.5)
def fall2(p): return kaps(p*np.array([.73,1,1],np.float32),(0,.54,-2.0),(0,.66,-6),.5,.5)
def sdf(p): return smin(huvud(p),hals(p),.22) if HANG[0] is None else smin(huvud(p),np.minimum(fall(p),fall2(p)),.25)
def grad(f,p,e=.004):
    g=np.stack([f(p+np.eye(3)[i]*e)-f(p-np.eye(3)[i]*e) for i in range(3)],-1); return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-6)
N_=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
# ---------- strån ----------
LANGD={'kort':None,'page':-1.02,'axel':-2.02,'lang':-3.5}
SPAR={}
def stran(langd,form,n=17000,barn=5,amp=1.,klipp=None):
    """amp: hur mycket av formen som syns. klipp: (från, till, hur långt saxen kommit 0-1, tid sedan dess) för filmen"""
    global rng
    rng=np.random.default_rng(7); HANG[0]=None if langd=='kort' else langd in('axel','lang')
    if SPAR.get('nyckel')==(form,langd=='kort'): Q,P,h,off,s_,rs,m,ds,kort,n=SPAR['v']; Q=Q.copy(); rng.bit_generator.state=rs
    else:
        P=N_(rng.normal(size=(n*3,3)))*3
        for _ in range(14): P=P-huvud(P)[:,None]*grad(huvud,P)
        y,z,x=P[:,1],P[:,2],np.abs(P[:,0])
        # hårfästet: nacken, runt örat, pannan
        lag=np.where(y>.25,-.80+.25*(x/.6)**2, np.where(y>-.25,-.1+.0*x,.55-.0*x))
        P=P[z>lag+rng.normal(size=len(z))*.03][:n].astype(np.float32); n=len(P)
        G=grad(huvud,P); krona=np.array([.10,.62,.93])
        T=P-krona; front=P[:,1]<krona[1]-.1
        T[front]=np.stack([np.sign(P[front,0]-.1)*1.,.55*np.ones(front.sum()),-.7*np.ones(front.sum())],-1)
        T=N_(T+rng.normal(size=T.shape)*.05); T=N_(T-(T*G).sum(-1,keepdims=True)*G)
        h=np.clip((P[:,2]+.8)/1.85,0,1)
        vol={'rakt':.21,'vagor':.36,'lockar':.5}[form]; kort=langd=='kort'
        if kort: vol*=.32
        off=.015+vol*h**.8*(.45+.55*rng.random(n))
        off=np.where(front&(not kort),off*(.3+.7*np.clip(np.abs(P[:,0]-.1)/.45,0,1)),off)
        d=N_(T+G*(.9 if kort else .55)); m=150; ds=.042 if not kort else .012
        Q=np.empty((n,m,3),np.float32); p=P.copy(); d=d.astype(np.float32); off=off.astype(np.float32); tyng=.13 if not kort else .018
        for i in range(m):
            Q[:,i]=p
            d=N_(d+np.array([0,0,-1])*tyng); q=p+d*ds
            s=sdf(q); g=grad(sdf,q); mal=off*min(1,(i+1)/14); inn=np.maximum(mal-s,0)[:,None]

            ut_=np.clip(s-mal-.02,0,.25)[:,None]*(.08 if not kort else .05)
            q=q+g*inn*.6-g*ut_; d=N_(q-p); p=p+d*ds
        # fler strån runt varje simulerat strå
        J=rng.normal(size=(n*barn,3)).astype(np.float32); J[:n]=0; par=np.tile(np.arange(n),barn); Gp=G[par].astype(np.float32); J-=(J*Gp).sum(-1,keepdims=True)*Gp
        sp=(np.linspace(1,.75,m)[None,:,None]).astype(np.float32)
        Q=Q[par]+J[:,None]*.022*sp+(Gp*rng.normal(size=(n*barn,1)).astype(np.float32)*.012)[:,None]*np.linspace(0,1,m,dtype=np.float32)[None,:,None]
        P=P[par]+J*.022; h=h[par]; off=off[par]; n=n*barn
        if klipp: SPAR.update(nyckel=(form,langd=='kort'),v=(Q.copy(),P,h,off,0,rng.bit_generator.state,m,ds,kort,n))
    # slingor
    nk={'rakt':2600,'vagor':700,'lockar':620}[form]; ci=rng.choice(n,nk,False); _,k=cKDTree(P).query(P[ci]); 
    _,c=cKDTree(P[ci]).query(P+rng.normal(size=P.shape)*.02); led=ci[c]
    t=np.linspace(0,1,m); styrka={'rakt':.5,'vagor':.68,'lockar':.94}[form]*(.4 if kort else 1)
    vikt=(np.clip(t*(5 if form!='rakt' else 2.2),0,1)**1.2*styrka)[None,:,None]
    rel=Q-Q[led]; vikt=vikt.astype(np.float32)
    # en slinga ska hålla ihop: dra in rörelsen mot ledarstrået, men behåll tjocklek
    L=np.linalg.norm(rel,axis=-1,keepdims=True); rel2=rel*(np.minimum(L,.13 if form!='lockar' else .075)/np.maximum(L,1e-5)); Q=Q[led]+rel*(1-vikt)+rel2*vikt*.55
    s=np.arange(m)*ds
    fas=rng.random(nk)*6.28; fk=rng.normal(1,.13 if form=='vagor' else .26,nk); ak=rng.normal(1,.18 if form=='vagor' else .33,nk).clip(.35,1.7); hand=rng.choice([-1,1],nk)
    if form!='rakt':
        A,K=(.105,5.4) if form=='vagor' else (.105,12.5)
        A*=amp
        if kort: A*=.55; K*=1.5
        tang=N_(np.gradient(Q[ci],axis=1)); e2=np.cross(tang,np.array([0,1.,0.])); e2=N_(e2+1e-4); e1=np.cross(tang,e2)
        w=np.clip(s/(.7 if not kort else .25),0,1)[None,:]**1.3*A*ak[c][:,None]
        if form=='vagor': fas=P[ci][:,0]*1.3+rng.normal(size=nk)*.4
        f=s[None,:]*K*fk[c][:,None]*(1 if form=='lockar' else .9+.1*fk[c][:,None])+fas[c][:,None]+rng.normal(size=(n,1))*(.13)
        Q+=((w*np.cos(f))[...,None]*e2[c]+(w*np.sin(f)*hand[c][:,None]*(.95 if form=='lockar' else .8))[...,None]*e1[c]).astype(np.float32)
    else:
        Q[...,0]+=(np.sin(s[None]*1.6+fas[c][:,None])*.02*np.clip(s/1.5,0,1)[None]).astype(np.float32)
    # slingorna driver isär, och längderna smalnar av nedåt
    if not kort:
        u=s[None,:,None]; dr=rng.normal(size=(nk,1,3))*np.sin(u*rng.uniform(.7,1.8,(nk,1,1))+rng.random((nk,1,1))*6.28)*np.clip(u/1.5,0,1)*{'rakt':.04,'vagor':.05,'lockar':.085}[form]
        Q+=dr[c].astype(np.float32)
        Q[...,0]*=1-.09*np.clip((-Q[...,2]-1.2)/2.4,0,1)**1.2
    # småhår
    lös=(rng.random(n)<.05)[:,None]; brus=np.cumsum(rng.standard_normal((n,m,3),np.float32),1)*np.float32(.0022); Q+=brus*np.where(lös,2.6,.55)[...,None].astype(np.float32)*np.float32(ds/.042); del brus,rel,rel2,L
    Q=Q.astype(np.float32)
    for b in range(0,n,10000):
        q=Q[b:b+10000]; ss=sdf(q); i=ss<.012; x=q[i]; q[i]=x+((.014-ss[i])[...,None]*grad(sdf,x)).astype(np.float32)
    # saxen
    seg=np.linalg.norm(np.diff(Q,axis=1),axis=-1); arc=np.concatenate([np.zeros((n,1)),np.cumsum(seg,1)],1)
    if kort:
        Lm=(.07+.46*np.clip((P[:,2]+.55)/1.3,0,1)**1.25)*(1+rng.normal(size=n)*.13)*(1.25 if form!='rakt' else 1)
        slut=np.minimum(Lm,arc[:,-1])
    else:
        zL=LANGD[langd]; kr=1 if langd=='lang' else .15; fr=0
        zc=zL+.18*Q[...,0]**2*kr+rng.normal(size=(n,1))*({'rakt':.022,'vagor':.07,'lockar':.13}[form])-(rng.random((n,1))**6)*.05
        if langd=='lang': zc=zc+.12*(rng.random((n,1))**3)
        under=Q[...,2]<zc; i=np.where(under.any(1),under.argmax(1),m-1); slut=arc[np.arange(n),i]
    if klipp:
        # saxen går från vänster till höger i bild; det avklippta faller
        z0=LANGD['lang']+.18*Q[...,0]**2+(zc-zL-.18*Q[...,0]**2*kr); und=Q[...,2]<z0; slut0=arc[np.arange(n),np.where(und.any(1),und.argmax(1),m-1)]
        x=Q[:,70,0]; tk=(1.1-x)/2.2+np.random.default_rng(3).normal(size=n)*.02; dt=(klipp*1.9-tk)
        klar=dt>0; fall_=klar&(dt<.75)&(slut0-slut>.1)
    M=64 if form!='lockar' else 110
    if kort: M=26
    ut=np.empty((n,M,3),np.float32); u=np.linspace(0,1,M)
    pos=u[None]*slut[:,None]
    sk=(np.arange(n)*1000.)[:,None]
    for a in range(3): ut[...,a]=np.interp((pos+sk).ravel(),(arc+sk).ravel(),Q[...,a].ravel()).reshape(n,M)
    if klipp:
        full=Q_ut(Q,arc,np.zeros(n),slut0,M); ut[~klar]=full[~klar]
        bit=Q_ut(Q,arc,slut,slut0,M)[fall_]; d=dt[fall_]; g2=np.random.default_rng(5); ci_=c[fall_]; rr=g2.normal(size=(nk,3)); 
        mid=bit.mean(1,keepdims=True); a=(rr[ci_][:,0]*1.1*d)[:,None]; r_=bit-mid; x=r_[...,0]*np.cos(a)-r_[...,2]*np.sin(a); z=r_[...,0]*np.sin(a)+r_[...,2]*np.cos(a)
        bit=mid+np.stack([x,r_[...,1],z],-1); bit[...,0]+=(rr[ci_][:,1]*.25*d)[:,None]; bit[...,1]+=(.25*d+.15*rr[ci_][:,2]*d)[:,None]; bit[...,2]-=(9*d*d)[:,None]
        ut=np.concatenate([ut,bit.astype(np.float32)])
    return ut
def Q_ut(Q,arc,a0,a1,M):
    n=len(Q); pos=a0[:,None]+np.linspace(0,1,M)[None]*(a1-a0)[:,None]; sk=(np.arange(n)*1000.)[:,None]
    return np.stack([np.interp((pos+sk).ravel(),(arc+sk).ravel(),Q[...,a].ravel()).reshape(n,M) for a in range(3)],-1).astype(np.float32)
# ---------- scen ----------
def lin(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in v)+(1,)
def yta(f,m,lo,hi,steg,namn):
    from skimage.measure import marching_cubes
    ax=[np.arange(l,h,steg) for l,h in zip(lo,hi)]; V=f(np.stack(np.meshgrid(*ax,indexing='ij'),-1)); v,F,_,_=marching_cubes(V,0,spacing=(steg,)*3); v+=np.array(lo)
    me=D.meshes.new(namn); me.from_pydata(v.tolist(),[],F[:,::-1].tolist()); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=D.objects.new(namn,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def pbr(n,col,r,**k):
    m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=r
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
# nyans: (rot, topp, var börjar topp)
NYANS={'svart':('#0b0807','#0e0a08'),'kastanj':('#2c150b','#40200f'),'koppar':('#7a2a0b','#a63f10'),'blond':('#aa622f','#eea673'),'silver':('#9a9691','#cfcbc4'),'balayage':('#24130b','#d48c66')}
def harmat(ny,ny2=None):
    a,b=NYANS[ny]; m=D.materials.new('har'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear()
    h=N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; o=N.new('ShaderNodeOutputMaterial'); L.new(h.outputs[0],o.inputs['Surface'])
    i=N.new('ShaderNodeHairInfo'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=lin(a); e[1].color=lin(b); r.color_ramp.interpolation='EASE'
    e[0].position,e[1].position=(.3,.82) if ny=='balayage' else (.0,.45)
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(i.outputs['Random'],ad.inputs[0]); k=.3 if ny=='balayage' else .25; ad.inputs[1].default_value=k; 
    su=N.new('ShaderNodeMath'); su.operation='SUBTRACT'; L.new(i.outputs['Intercept'],su.inputs[0]); su.inputs[1].default_value=k/2; L.new(su.outputs[0],ad.inputs[2])
    L.new(ad.outputs[0],r.inputs[0]); hv=N.new('ShaderNodeHueSaturation'); 
    if ny2:
        r2=N.new('ShaderNodeValToRGB'); e=r2.color_ramp.elements; e[0].color=lin(NYANS[ny2][0]); e[1].color=lin(NYANS[ny2][1]); r2.color_ramp.interpolation='EASE'; e[1].position=.45; L.new(ad.outputs[0],r2.inputs[0])
        at=N.new('ShaderNodeAttribute'); at.attribute_name='farg'; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(at.outputs['Fac'],mx.inputs[0]); L.new(r.outputs[0],mx.inputs[6]); L.new(r2.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],hv.inputs['Color'])
    else: L.new(r.outputs[0],hv.inputs['Color'])
    mr=N.new('ShaderNodeMapRange'); L.new(i.outputs['Random'],mr.inputs[0]); mr.inputs[3].default_value=.7; mr.inputs[4].default_value=1.35; L.new(mr.outputs[0],hv.inputs['Value'])
    L.new(hv.outputs[0],h.inputs['Color'])
    for s in h.inputs:
        if s.name=='Roughness': s.default_value=.28
        if s.name=='Radial Roughness': s.default_value=.42
        if s.name=='Random Roughness': s.default_value=.3
        if s.name=='Coat': s.default_value=.1
    return m
def ljus(loc,mal,st,eff,col,sprid=None):
    from mathutils import Vector
    l=D.lights.new('l','AREA'); l.size=st; l.energy=eff; l.color=lin(col)[:3]; o=D.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(mal)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if sprid: l.spread=sprid
def kappa(p):
    a=np.arctan2(p[...,0],p[...,1]-.1); d=np.minimum(smin(kropp(p),hals(p)-.06,.22)-.085,9)
    r=np.clip((-p[...,2]-1.75)/2,0,1); v=np.sin(a*9+np.sin(a*3+1)*1.5+p[...,2]*.5)*.5+np.sin(a*17+2+p[...,2]*.8)*.22
    return np.maximum(d-v*.13*r**1.1, p[...,2]+1.32+.1*p[...,1])
def scen(langd,form,nyanser,w=900,sp=64):
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'
    c.samples=sp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.adaptive_min_samples=16; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.transmission_bounces=6; c.glossy_bounces=4; c.diffuse_bounces=2; c.sample_clamp_indirect=4; c.transparent_max_bounces=8
    S.render.film_transparent=True; S.render.use_persistent_data=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
    W=D.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=lin('#cfd6e0'); W.node_tree.nodes['Background'].inputs[1].default_value=.22
    k=D.objects.new('kam',D.cameras.new('kam')); S.collection.objects.link(k); S.camera=k; k.data.lens=85; k.data.sensor_width=36
    k.location=(3.2,16.5,.5); k.rotation_euler=(Vector((.0,0,-1.42))-k.location).to_track_quat('-Z','Y').to_euler(); S.render.resolution_x=w; S.render.resolution_y=int(w*1.2); S.render.resolution_percentage=100
    yta(lambda p:smin(smin(huvud(p),hals(p),.22),oron(p),.06),pbr('hud','#b98468',.5,Subsurface_Weight=.25,Subsurface_Scale=.08),(-1.2,-1.4,-2.4),(1.2,1.4,1.3),.025,'hud')
    yta(kappa,pbr('kappa','#cdc8c6',.8,Sheen_Weight=.5),(-3.2,-1.6,-6),(3.2,1.8,-1.2),.045,'kappa')
    ljus((-5,8,5),(0,0,-1),3.4,1500,'#fff3e2'); ljus((5.5,-6.5,4.5),(0,0,-.6),1.5,4200,'#ffdcae'); ljus((-6,-4,2),(0,0,-1.5),2,600,'#dfe8ff')
    if langd is None: return S,k
    return S,lagg(S,stran(langd,form),harmat(nyanser[0]))
def lagg(S,K,mt,farg=None):
    n,m,_=K.shape
    hc=D.hair_curves.new('har'); hc.add_curves([m]*n); hc.attributes['position'].data.foreach_set('vector',K.ravel())
    ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); t=np.linspace(0,1,m); ra.data.foreach_set('value',np.tile((.0021*(1-.45*t**4)).astype(np.float32),n))
    o=D.objects.new('har',hc); S.collection.objects.link(o); S.cycles_curves.shape='THICK' if hasattr(S,'cycles_curves') else None
    if farg is not None: hc.attributes.new('farg','FLOAT','POINT').data.foreach_set('value',farg.ravel().astype(np.float32))
    hc.materials.append(mt)
    return o
if __name__=='__main__':
    import time
    l,f,ny,ut=sys.argv[1:5]; w=int(sys.argv[5]) if len(sys.argv)>5 else 500; sp=int(sys.argv[6]) if len(sys.argv)>6 else 32
    t=time.time(); S,hc=scen(l,f,[ny],w,sp); print('scen',time.time()-t); t=time.time(); S.render.filepath=ut; bpy.ops.render.render(write_still=True); print('rendering',time.time()-t)
