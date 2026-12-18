# Run only in background on the generated library
import bpy
from mathutils import Vector
from pathlib import Path
assert bpy.app.background
s=bpy.context.scene
assert s.name in ('ODT.office','ODT.gray')
for o in s.objects:
 if o.get('itemId') in ('roof','west','lintel','blind','door','hall'):o.hide_set(True)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='MATERIAL';space.shading.show_cavity=True
  v=space.region_3d;v.view_rotation=Vector((4,-5,-6)).to_track_quat('-Z','Y');v.view_location=(2.87,-3,1);v.view_distance=9.6;v.view_perspective='ORTHO'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parents[1]/'blender'/(s.name[4:]+'.blend')),compress=True)
