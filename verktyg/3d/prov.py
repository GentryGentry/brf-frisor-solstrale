"""Färgkartans hårprover: närbild på vågigt hår. python3 prov.py"""
import bpy,os,har
from mathutils import Vector
os.makedirs('prov',exist_ok=True); S,o=har.scen('lang','vagor',['svart'],480,24); S.render.resolution_y=800; k=S.camera; k.data.lens=330; k.rotation_euler=(Vector((0,.9,-1.55))-k.location).to_track_quat('-Z','Y').to_euler()
for n in har.NYANS:
    if os.path.exists(f'prov/{n}.png'): continue
    o.data.materials[0]=har.harmat(n); S.render.filepath=f'prov/{n}.png'; bpy.ops.render.render(write_still=True)
