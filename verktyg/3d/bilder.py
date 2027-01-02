"""Alla frisyrer. python3 bilder.py <utmapp> <bredd> <samples> <start> <steg>"""
import sys,os,bpy,har
ut,w,sp,i0,st=sys.argv[1],*map(int,sys.argv[2:6]); os.makedirs(ut,exist_ok=True)
J=[(l,f) for l in ('axel','kort','page','lang') for f in ('vagor','rakt','lockar')]
for l,f in J[i0::st]:
    kvar=[n for n in har.NYANS if not os.path.exists(f'{ut}/{l}-{f}-{n}.png')]
    if not kvar: continue
    S,o=har.scen(l,f,[kvar[0]],w,sp)
    for n in kvar:
        o.data.materials[0]=har.harmat(n); fil=f'{ut}/{l}-{f}-{n}.png'; S.render.filepath=fil+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(fil+'.tmp.png',fil)
