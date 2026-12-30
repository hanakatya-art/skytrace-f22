"""Blender 4.3.2. Open output/SKYTRACE_Su57.blend before running this script.

Build a separate, editable inspection scene for the four in-game store meshes.
Only presentation poses are keyed here. The GLBs use the aircraft's release clips.
"""
import math
import os
from pathlib import Path
import bpy
from mathutils import Vector

BASE = Path(__file__).resolve().parents[2]
OUT = BASE / "output/Su57_Stores"
OUT.mkdir(exist_ok=True, parents=True)
scene = bpy.context.scene
if "Su57" not in bpy.data.objects:
    raise RuntimeError("Open SKYTRACE_Su57.blend first.")
scene.frame_set(1)
scene.timeline_markers.clear()
rows = [
    ("DartR", "R-74M2", "AIR TO AIR    /    SHORT RANGE", 1.362),
    ("FoxL", "R-77M", "AIR TO AIR    /    MEDIUM RANGE", .403),
    ("HammerR", "KAB-500S", "AIR TO GROUND    /    GUIDED BOMB", -.557),
    ("CruiseR", "Kh-69", "AIR TO GROUND    /    CRUISE MISSILE", -1.643),
]
arms = [bpy.data.objects[r[0]] for r in rows]
family = set(arms)
for o in arms:
    family.update(o.children_recursive)
    o.parent = None
    o.scale = (1, 1, 1)
for o in family:
    o.animation_data_clear()
for obj in list(bpy.data.objects):
    if obj not in family and obj.type != "LIGHT":
        bpy.data.objects.remove(obj, do_unlink=True)
for text in list(bpy.data.texts):
    bpy.data.texts.remove(text)


def collection(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def angle(a):
    return math.radians(a)


def new_object(group, name, data):
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    return obj


stage = collection("Studio   /   Camera and labels")
theta = angle(11.)
front = Vector((0., -math.cos(theta), math.sin(theta)))
up = Vector((0., math.sin(theta), math.cos(theta)))
right = Vector((1., 0., 0.))
camera = new_object(stage, "Exhibit", bpy.data.cameras.new("Display lens"))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 8.32
camera.data.clip_start = .02
camera.data.clip_end = 100.
camera.location = front * 18.
camera.rotation_euler = (-front).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera
scene.name = "SKYTRACE  /  Su-57   •   Stores"
scene.frame_start = 1
scene.frame_end = 180
scene.render.fps = 30
scene.render.resolution_x = 2400
scene.render.resolution_y = 1500
scene.render.resolution_percentage = 100
scene.cycles.samples = 96
scene.render.filepath = "//STORES_"
for lamp in bpy.data.objects:
    if lamp.type == "LIGHT":
        lamp.data.energy *= .82
        lamp.hide_set(True)
for empty in list(bpy.data.collections):
    if empty != stage and not empty.all_objects:
        bpy.data.collections.remove(empty)
for idx, (branch, code, note, z) in enumerate(rows):
    group = collection(f"0{idx+1}   /   {code}")
    r = arms[idx]
    for o in [r, *r.children_recursive]:
        for prior in list(o.users_collection):
            prior.objects.unlink(o)
        group.objects.link(o)
    r.name = code
    r.location = right * 1.066 + up * z
    r.rotation_mode = "XYZ"
    r.rotation_euler = (0., 0., math.pi / 2)
    r.empty_display_size = .105
    r["Display"] = code
    r["Presentation"] = note
    if idx != 3:
        for frame, roll in [(1, 0.), (181, 360.)]:
            r.rotation_euler.y = angle(roll)
            r.keyframe_insert(data_path="rotation_euler", index=1, frame=frame)
        for fc in r.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    else:
        for key, sign in [("GlideRL", -1.), ("GlideRR", 1.)]:
            hinge = bpy.data.objects[key]
            hinge.rotation_mode = "XYZ"
            for frame, degrees in [(1, 0), (22, 0), (61, 78), (118, 78), (159, 0), (181, 0)]:
                hinge.rotation_euler.z = angle(degrees * sign)
                hinge.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)
for frame, label in [(1, "Stowed"), (22, "Deploy"), (61, "Open"), (118, "Retract"), (159, "Closed")]:
    scene.timeline_markers.new(label, frame=frame)
for empty in list(bpy.data.collections):
    if empty != stage and not empty.all_objects:
        bpy.data.collections.remove(empty)

# Labels are editable Blender type objects. Put them in a separate collection so
# an artist can take just one object hierarchy to a different scene.
def ink(label, rgb):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1.)
    t = mat.node_tree
    e = t.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*rgb, 1.)
    t.links.new(e.outputs[0], t.nodes.get("Material Output").inputs[0])
    return mat


bright = ink("Print   /   white", (.89, .968, 1.0))
aqua = ink("Print   /   mint", (.083, .70, .591))
muted = ink("Print   /   cool", (.377, .546, .655))
rule = ink("Print   /   keyline", (.095, .157, .207))
fonts = [bpy.data.fonts.load(str(BASE / "project/ui" / (n + ".ttf"))) for n in (
    "BarlowCondensed-SemiBold", "IBMPlexMono-Medium", "BarlowCondensed-ExtraBoldItalic")]
for f in fonts:
    f.pack()


def label(s, x, y, h, font, mat, anchor="LEFT"):
    data = bpy.data.curves.new(s, "FONT")
    data.font = fonts[font]
    data.body = s
    data.align_x = anchor
    data.align_y = "CENTER"
    data.size = h
    data.resolution_u = 6
    data.materials.append(mat)
    obj = new_object(stage, s, data)
    obj.rotation_euler = camera.rotation_euler
    obj.location = right * x + up * y + front * 2.0
    obj.visible_shadow = False
    return obj


def line(x, y, w, h, mat):
    data = bpy.data.meshes.new("Keyline")
    data.from_pydata([(a, b, 0.) for a, b in ((0., 0.), (w, 0.), (w, h), (0., h))], [], [(0, 1, 2, 3)])
    data.materials.append(mat)
    obj = new_object(stage, "Rule", data)
    obj.rotation_euler = camera.rotation_euler
    obj.location = right * x + up * y + front * 2.05
    obj.visible_shadow = False


label("SKYTRACE", -3.796, 2.22, .299, 2, bright)
label("SU-57    /    STORES", -2.412, 2.213, .144, 1, aqua)
label("057      /      PAK FA", 3.75, 2.213, .134, 1, muted, "RIGHT")
line(-3.78, 1.935, 7.554, .009, rule)
for i, (branch, code, note, z) in enumerate(rows):
    line(-3.773, z - .158, .027, .331, aqua)
    label(code, -3.58, z + .072, .395, 0, bright)
    label(note, -3.57, z - .212, .106, 1, muted)
    if i != 3:
        line(-3.773, z - .497, 1.898, .006, rule)
line(-3.78, -2.224, 7.554, .009, rule)
label("FLIGHT SIMULATOR     /     ART ASSETS", -3.77, -2.391, .094, 1, muted)
label("1.4.0", 3.76, -2.391, .108, 1, aqua, "RIGHT")

scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = arms[3]
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            sh = area.spaces.active
            sh.overlay.show_overlays = False
            sh.shading.type = "SOLID"
            sh.shading.color_type = "MATERIAL"
            sh.shading.light = "STUDIO"
            sh.shading.show_cavity = True
            sh.shading.cavity_type = "WORLD"
            sh.camera = camera
            sh.region_3d.view_perspective = "CAMERA"
            sh.region_3d.view_camera_zoom = 3.4
bpy.data.texts.new("START HERE").write(
    "SKYTRACE 1.4.0  /  SU-57   /   STORES\n\n"
    "Space starts a six-second turntable. Frames 61-118 show the Kh-69 wings extended.\n"
    "Each numbered collection holds one editable store. The type and rules are in Studio.\n"
    "Use the separate GLBs to import the original animated pivots at the origin.\n"
    "These are game models. The motions are artistic and intended for playback only.\n"
)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
for font in fonts:
    font.filepath = "//fonts/" + Path(font.filepath).name
for im in bpy.data.images:
    if im.packed_file:
        im.filepath = "//maps/" + im.name
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Su57_Stores.blend"), compress=True, relative_remap=False)
if os.environ.get("STORES_PREVIEW"):
    scene.render.filepath = str(BASE / "qa/stores_render.png")
    scene.render.resolution_x = int(os.environ.get("STORE_WIDTH", 960))
    scene.render.resolution_y = int(scene.render.resolution_x * .625)
    scene.cycles.samples = int(os.environ.get("STORE_SAMPLES", 4))
    scene.frame_set(int(os.environ.get("STORE_FRAME", 1)))
    bpy.ops.render.render(write_still=True)
