import math
import os
import bpy
from mathutils import Vector

MODELS_DIR = "/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/frontend/public/models"
OUT_DIR = "/Users/zhouwei5/.gemini/antigravity/brain/db9c3388-4fac-4946-8ab6-6b5d99fe030b"


def setup_cycles(samples=56):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    cprefs = bpy.context.preferences.addons.get("cycles")
    if cprefs:
        cprefs.preferences.compute_device_type = "METAL"
        cprefs.preferences.get_devices()
        for d in cprefs.preferences.devices:
            d.use = (d.type == "METAL")
    s.cycles.device = "GPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.use_denoising = True
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080


def make_studio_floor_and_lights(bg_col=(0.06, 0.08, 0.10), sun_energy=6.5, sun_col=(1.0, 0.90, 0.75)):
    s = bpy.context.scene
    world = bpy.data.worlds.new("W_Show")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*bg_col, 1.0)
    bg.inputs["Strength"].default_value = 0.65
    s.world = world

    bpy.ops.mesh.primitive_plane_add(size=40.0, location=(0, 0, -0.36))
    fl = bpy.context.active_object
    m = bpy.data.materials.new("M_FloorDark")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.035, 0.042, 0.048, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.28
    fl.data.materials.append(m)

    sun_d = bpy.data.lights.new("L_Sun", type='SUN')
    sun_d.energy = sun_energy
    sun_d.color = sun_col
    sun_d.angle = math.radians(1.2)
    sun_o = bpy.data.objects.new("L_Sun", sun_d)
    s.collection.objects.link(sun_o)
    sun_o.rotation_euler = (Vector((0, 0, 0)) - Vector((-5.5, -4.5, 5.2))).normalized().to_track_quat('-Z', 'Y').to_euler()

    fill_d = bpy.data.lights.new("L_Fill", type='AREA')
    fill_d.energy = 140.0
    fill_d.size = 7.0
    fill_d.color = (0.82, 0.90, 1.0)
    fill_o = bpy.data.objects.new("L_Fill", fill_d)
    s.collection.objects.link(fill_o)
    fill_o.location = (5.0, -6.5, 5.8)
    fill_o.rotation_euler = (Vector((0, 0, 1.0)) - fill_o.location).normalized().to_track_quat('-Z', 'Y').to_euler()


def import_glb_into_group(filename, loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS_DIR, filename))
    added = [o for o in bpy.data.objects if o not in before]
    grp = bpy.data.objects.new("GRP_" + filename, None)
    bpy.context.scene.collection.objects.link(grp)
    for o in added:
        if o.parent is None:
            o.parent = grp
    grp.location = loc
    grp.rotation_euler = (0, 0, math.radians(rot_z))
    grp.scale = (scale, scale, scale)
    return grp, added


def aim_camera(loc, target, lens=35.0):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.focus_distance = (Vector(target) - Vector(loc)).length
    cd.dof.aperture_fstop = 6.4
    co = bpy.data.objects.new("Cam", cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).normalized().to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = co


# ---------------------------------------------------------------------------
# RENDER 04: 格物解构重器矩阵 · 徽派马头墙四水归堂剖面 × 盛唐七铺作双下昂斗拱 × 千工拔步床 × 交椅
# ---------------------------------------------------------------------------
def render_shot_04():
    bpy.ops.wm.read_homefile(use_empty=True)
    setup_cycles(56)
    make_studio_floor_and_lights()

    # 1. Left: 徽派四水归堂马头墙天井五层爆炸剖面
    _, hui_objs = import_glb_into_group("arch_huizhou_skywell.glb", loc=(-3.05, 0.45, 0.35), rot_z=18)
    hui_deltas = {
        "YZ_Hui_01_SkywellPool": -0.28,
        "YZ_Hui_02_HallFrame": -0.04,
        "YZ_Hui_03_CarvedBeam": 0.26,
        "YZ_Hui_04_MatouWall": 0.58,
        "YZ_Hui_05_InwardRoof": 0.96,
    }
    for o in hui_objs:
        for k, dz in hui_deltas.items():
            if o.name.startswith(k):
                o.location.z += dz

    # 2. Center: 佛光寺盛唐七铺作双抄双下昂斗拱五层爆炸解剖
    _, dg_objs = import_glb_into_group("arch_tang_dougong.glb", loc=(0.15, 0.15, 0.38), rot_z=-16)
    dg_deltas = {
        "YZ_Dg_01_ColumnLudou": -0.26,
        "YZ_Dg_02_FirstHua": -0.04,
        "YZ_Dg_03_SecondHua": 0.22,
        "YZ_Dg_04_DoubleAng": 0.50,
        "YZ_Dg_05_EavePurlin": 0.84,
    }
    for o in dg_objs:
        for k, dz in dg_deltas.items():
            if o.name.startswith(k):
                o.location.z += dz

    # 3. Right: 明代千工拔步床 6 层拆解 + 前景交椅与鲁班锁
    _, bb_objs = import_glb_into_group("mortise_babu_bed.glb", loc=(3.05, 0.55, 0.32), rot_z=-22)
    bb_deltas = {
        "YZ_Babu_01_BasePlatform": -0.24,
        "YZ_Babu_02_CorridorRail": -0.02,
        "YZ_Babu_03_BedFrame": 0.14,
        "YZ_Babu_04_ScreenPanels": 0.38,
        "YZ_Babu_05_GualuoFrieze": 0.64,
        "YZ_Babu_06_CanopyTop": 0.92,
    }
    for o in bb_objs:
        for k, dz in bb_deltas.items():
            if o.name.startswith(k):
                o.location.z += dz

    import_glb_into_group("mortise_jiaoyi_chair.glb", loc=(-1.25, -1.65, -0.35), rot_z=24)
    import_glb_into_group("mortise_fangjiao_stand.glb", loc=(1.45, -1.65, -0.35), rot_z=-18)
    import_glb_into_group("mortise_luban_lock.glb", loc=(0.15, -1.85, -0.35), rot_z=32)

    aim_camera((0.15, -8.85, 4.15), (0.05, 0.0, 1.35), lens=34.0)
    bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "render_04_arch_anatomy_showcase.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered Shot 04 (Expanded Architecture & Mortise Museum Matrix)!")


# ---------------------------------------------------------------------------
# RENDER 05: 古器今居新资产全家福样板岛 · 满洲五彩窗 × 云岫沙发 × 斗拱猫爬架 × 三星堆神树灯 × 宋代古琴点茶
# ---------------------------------------------------------------------------
def render_shot_05():
    bpy.ops.wm.read_homefile(use_empty=True)
    setup_cycles(56)
    make_studio_floor_and_lights(bg_col=(0.07, 0.09, 0.11), sun_energy=8.2, sun_col=(1.0, 0.88, 0.72))

    import_glb_into_group("plinth_24_solar_terms.glb", loc=(0, 0, 0), scale=1.08)

    # Custom warm Nanmu floor & L-walls
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.04))
    fl = bpy.context.active_object
    fl.scale = (4.8, 4.5, 0.08)
    m_fl = bpy.data.materials.new("M_Fl")
    m_fl.use_nodes = True
    m_fl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.22, 0.12, 1.0)
    m_fl.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.34
    fl.data.materials.append(m_fl)

    # Back North Wall (Songyan/Qiuxiang warm Xuan wall)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 2.22, 1.48))
    nw = bpy.context.active_object
    nw.scale = (4.82, 0.14, 2.85)
    m_nw = bpy.data.materials.new("M_NW")
    m_nw.use_nodes = True
    m_nw.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.58, 0.64, 0.54, 1.0)
    nw.data.materials.append(m_nw)

    # Hang 千里江山图 scroll & 文徵明室雅匾联 on Back Wall!
    import_glb_into_group("wall_landscape_scroll.glb", loc=(-0.85, 2.13, 1.85), rot_z=0)
    import_glb_into_group("wall_calligraphy_plaque.glb", loc=(1.25, 2.13, 1.72), rot_z=0)

    # Left Wall Window: 广作岭南五彩套色满洲窗 + 博古满月洞门框景!
    import_glb_into_group("win_guang_manzhou.glb", loc=(-2.36, -0.15, 1.55), rot_z=90)
    import_glb_into_group("partition_moon_gate.glb", loc=(-1.35, 0.95, 0.08), rot_z=25)

    # Contemporary × Song-Ming × AI Cultural Craft Ensemble!
    import_glb_into_group("modern_floor_rug_ink.glb", loc=(0.15, -0.25, 0.082))
    import_glb_into_group("modern_cloud_sofa.glb", loc=(-0.55, 1.32, 0.08), rot_z=180)
    import_glb_into_group("modern_tea_island.glb", loc=(-0.35, -0.05, 0.08), rot_z=0)
    import_glb_into_group("song_tea_whisk_set.glb", loc=(-0.55, -0.05, 0.83), rot_z=12)
    import_glb_into_group("ai_bluewhite_speaker.glb", loc=(-1.05, -0.05, 0.83), rot_z=0)
    import_glb_into_group("ming_official_hat_chair.glb", loc=(0.95, -0.15, 0.08), rot_z=-75)
    import_glb_into_group("ming_drum_stool.glb", loc=(-0.35, -0.85, 0.08), rot_z=0)
    import_glb_into_group("song_guqin_table.glb", loc=(-1.25, -1.25, 0.08), rot_z=28)
    import_glb_into_group("ai_mortise_cat_tree.glb", loc=(1.55, 1.25, 0.08), rot_z=-35)
    import_glb_into_group("ai_sanxingdui_lamp.glb", loc=(1.72, -1.15, 0.08), rot_z=0)
    import_glb_into_group("tang_pipa_stand.glb", loc=(0.45, 1.65, 0.08), rot_z=-15)
    import_glb_into_group("lamp_palace_hex.glb", loc=(-1.88, 1.65, 0.08), rot_z=30)

    aim_camera((6.65, -8.45, 5.15), (0.0, 0.05, 1.05), lens=33.0)
    bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "render_05_manzhou_cat_livingroom.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered Shot 05 (65-Asset Full Ensemble Island)!")


if __name__ == "__main__":
    render_shot_04()
    render_shot_05()
