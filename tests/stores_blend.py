"""Run in Blender with Su57_Stores.blend open."""
import bpy
from math import pi

scene = bpy.context.scene
assert scene.frame_start == 1 and scene.frame_end == 180
assert scene.camera.data.type == "ORTHO"
assert len([o for o in scene.objects if o.type == "MESH" and o.parent]) == 6
for n in ("R-74M2", "R-77M", "KAB-500S", "Kh-69"):
    pivot = bpy.data.objects[n]
    assert pivot.parent is None
    assert abs(pivot.scale.x - 1.) < 1e-4
    assert pivot.children_recursive
fonts = [f for f in bpy.data.fonts if f.users and f.filepath != "<builtin>"]
assert len(fonts) == 3
for font in fonts:
    assert font.packed_file and font.filepath.startswith("//fonts/")
for image in [i for i in bpy.data.images if i.users and i.type == "IMAGE"]:
    assert image.packed_file and image.filepath.startswith("//maps/")
for f in (1, 61, 117, 161):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    left = bpy.data.objects["GlideRL"].rotation_euler.z
    right = bpy.data.objects["GlideRR"].rotation_euler.z
    assert abs(left + right) < 1e-5
    assert abs(right) > 1. if f in (61, 117) else abs(right) < .001
    for name in ("R-74M2", "R-77M", "KAB-500S"):
        assert abs(bpy.data.objects[name].rotation_euler.y - (f - 1) * pi / 90.) < 1e-5
print("STORE BLEND OK / 4 store hierarchies, 6 meshes, packed typography, independent display pivots")
