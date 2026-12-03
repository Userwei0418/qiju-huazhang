import bpy
from mathutils import Vector

s = bpy.data.scenes["YINGZAO | 古器今居·节气书斋样板岛"]
bpy.context.window.scene = s

s.render.engine = "CYCLES"
s.cycles.device = "GPU"
s.cycles.samples = 64
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.02
s.cycles.use_denoising = True
s.cycles.max_bounces = 6
s.render.resolution_x = 1920
s.render.resolution_y = 1080
s.render.resolution_percentage = 100

out_dir = "/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/web-demo/renders"
sun = bpy.data.objects["YZ_Light_SolarSun"]
fill = bpy.data.objects["YZ_Light_SkyFill"]
lantern = bpy.data.objects["YZ_Light_BambooLantern"]
bg = s.world.node_tree.nodes.get("Background")

# -----------------------------------------------------------------------
# SHOT 1: 春分申时 · 冰裂纹花窗与翠竹斜阳全景 (Hero Diorama)
# -----------------------------------------------------------------------
sun.data.energy = 9.2
sun.data.color = (1.0, 0.89, 0.72)
fill.data.energy = 85.0
lantern.data.energy = 12.0
bg.inputs["Color"].default_value = (0.16, 0.21, 0.25, 1.0)
bg.inputs["Strength"].default_value = 0.48

s.camera = bpy.data.objects["YZ_Cam_01_SolarIsland_Hero"]
s.render.filepath = f"{out_dir}/render_01_spring_icecrack_sun.png"
bpy.ops.render.render(write_still=True)
print("Rendered Shot 01!")

# -----------------------------------------------------------------------
# SHOT 2: 格物解构 · 宋式夹头榫画案 & 明式圈椅 榫卯爆炸拆解特写
# -----------------------------------------------------------------------
table_props = bpy.data.objects["YZ_TableDecor_Props"]
table_props.hide_render = True

explode_offsets = {
    "YZ_SongTable_01_TopPanel": Vector((0, 0, 0.30)),
    "YZ_SongTable_02_SupportBars": Vector((0, 0, 0.13)),
    "YZ_SongTable_03_ApronSpandrels": Vector((0, 0, 0.02)),
    "YZ_SongTable_04_SplitTopLegs": Vector((0, 0, -0.16)),
    "YZ_SongTable_05_SideStretchers": Vector((0, 0, -0.26)),
    "YZ_MingChair_01_CrestRing": Vector((0, 0, 0.28)),
    "YZ_MingChair_02_SBackSplat": Vector((0, 0.14, 0.14)),
    "YZ_MingChair_03_PostsAndSpindles": Vector((0, -0.06, 0.11)),
    "YZ_MingChair_04_MiteredSeat": Vector((0, 0, -0.02)),
    "YZ_MingChair_05_ApronAndStretchers": Vector((0, 0, -0.20)),
}
saved_locs = {}
for oname, delta in explode_offsets.items():
    obj = bpy.data.objects[oname]
    saved_locs[oname] = obj.location.copy()
    obj.location = obj.location + delta

# Lift SongTable & MingChair roots slightly so downward-exploded legs float cleanly above floor!
t_root = bpy.data.objects["YZ_SongTable_Root"]
c_root = bpy.data.objects["YZ_MingChair_Root"]
t_root_z, c_root_z = t_root.location.z, c_root.location.z
t_root.location.z += 0.26
c_root.location.z += 0.22

s.camera = bpy.data.objects["YZ_Cam_02_Mortise_Exploded"]
s.render.filepath = f"{out_dir}/render_02_mortise_exploded_closeup.png"
bpy.ops.render.render(write_still=True)
print("Rendered Shot 02!")

# Restore assembled rest pose!
for oname, orig_loc in saved_locs.items():
    bpy.data.objects[oname].location = orig_loc
t_root.location.z = t_root_z
c_root.location.z = c_root_z
table_props.hide_render = False

# -----------------------------------------------------------------------
# SHOT 3: 秋分戌时夜读 · 非遗竹编宫灯与月色花窗意境特写
# -----------------------------------------------------------------------
sun.data.energy = 1.15
sun.data.color = (0.52, 0.68, 1.0)  # Cool moonlight through ice-crack window!
fill.data.energy = 18.0
fill.data.color = (0.45, 0.58, 0.85)
lantern.data.energy = 68.0
lantern.data.color = (1.0, 0.66, 0.28)
bg.inputs["Color"].default_value = (0.04, 0.06, 0.10, 1.0)
bg.inputs["Strength"].default_value = 0.22

s.camera = bpy.data.objects["YZ_Cam_03_Night_LanternStudy"]
s.render.filepath = f"{out_dir}/render_03_night_bamboo_lantern.png"
bpy.ops.render.render(write_still=True)
print("Rendered Shot 03!")

# Restore warm Spring Equinox afternoon hero state in live Blender viewport!
sun.data.energy = 9.2
sun.data.color = (1.0, 0.89, 0.72)
fill.data.energy = 85.0
fill.data.color = (0.82, 0.90, 1.0)
lantern.data.energy = 16.0
bg.inputs["Color"].default_value = (0.16, 0.21, 0.25, 1.0)
bg.inputs["Strength"].default_value = 0.48
s.camera = bpy.data.objects["YZ_Cam_01_SolarIsland_Hero"]
bpy.ops.wm.save_as_mainfile(filepath="/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/blender/Yingzao_SolarTerm_Study_Island.blend", copy=True)
print("All 3 1080p Cycles shots complete & blend saved!")
