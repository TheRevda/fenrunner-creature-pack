"""Render the original enemy source for documentation, not a gameplay capture."""
import bpy
from pathlib import Path
from mathutils import Vector
r=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(r/'SourceAssets/Mireclaw.blend'))
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=32
s.world=bpy.data.worlds.new('MireclawStudioWorld')
s.world.color=(.16,.18,.19);s.view_settings.view_transform='AgX'
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,2))
floor=bpy.context.object;m=bpy.data.materials.new('Studio');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.04,.055,.045,1);floor.data.materials.append(m)
bpy.ops.object.camera_add(location=(420,-560,290));camera=bpy.context.object;camera.rotation_euler=(Vector((25,0,52))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=445;s.camera=camera
for location,power,color in [((150,-250,400),1700000,(.8,.9,1)),((-150,180,300),2100000,(1,.65,.35)),((300,100,150),650000,(.65,1,.7))]:
    bpy.ops.object.light_add(type='AREA',location=location);l=bpy.context.object;l.data.energy=power;l.data.size=300;l.data.color=color;l.rotation_euler=(Vector((0,0,55))-l.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(r/'docs/images/mireclaw.png');bpy.ops.render.render(write_still=True)
