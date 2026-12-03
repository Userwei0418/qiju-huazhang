import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = "/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/frontend/public/models"
RENDER_DIR = "/Users/zhouwei5/.gemini/antigravity/brain/db9c3388-4fac-4946-8ab6-6b5d99fe030b"
os.makedirs(OUT_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_homefile(use_empty=True)


def make_mat(name, color, metallic=0.0, roughness=0.45, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (color[0], color[1], color[2], alpha)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.09
    return m


def init_jiangxi_mats():
    return {
        # 江西标志性丹霞红砂石（铁红温润砂岩：门框、柱础、天井明塘栏石）
        "red_stone": make_mat("M_JiangxiRedSandstone", (0.58, 0.22, 0.17), roughness=0.68),
        # 赣派裸露水磨青砖（区别于徽派粉墙，赣派流坑/安义民居多用素面青灰水磨砖望火墙）
        "gan_brick": make_mat("M_GanBlueBrick", (0.28, 0.31, 0.34), roughness=0.72),
        # 赣南客家三合土夯墙（黄泥+石灰+河沙+糯米红糖暖赭夯土色）
        "sanhetu": make_mat("M_HakkaSanhetu", (0.64, 0.50, 0.36), roughness=0.82),
        # 花岗岩防潮勒脚与青石板
        "granite": make_mat("M_GraniteBase", (0.42, 0.43, 0.44), roughness=0.66),
        # 四水归堂天井碧水与龙虎暗沟
        "pool": make_mat("M_SkywellWater", (0.04, 0.16, 0.18), metallic=0.06, roughness=0.05, coat=0.95),
        # 赣派桐油本色杉木与硕大冬瓜梁
        "tung_wood": make_mat("M_TungOilTimber", (0.44, 0.27, 0.13), roughness=0.32, coat=0.38),
        # 深色老楠木与隔扇木框
        "dark_wood": make_mat("M_AgedTimber", (0.22, 0.13, 0.08), roughness=0.36, coat=0.25),
        # 榫头原木断面与样式雷烫样浅楠木色
        "tenon": make_mat("M_TenonRaw", (0.70, 0.52, 0.29), roughness=0.46),
        # 江右小青瓦屋面
        "tile": make_mat("M_GanGreyTile", (0.15, 0.17, 0.19), roughness=0.48, coat=0.16),
        # 堂屋内粉白照壁与宣纸窗芯
        "lime_inner": make_mat("M_InnerLimeWall", (0.89, 0.87, 0.82), roughness=0.80),
        # 祠堂描金匾额与铁皮包门铜钉
        "brass": make_mat("M_GiltBrass", (0.82, 0.62, 0.28), metallic=0.90, roughness=0.22),
    }


def add_box(bm, center, size, bevel=0.004, mat_idx=0, rot=None):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=size, verts=tmp.verts)
    if bevel > 0.0005:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=2, profile=0.5, affect='EDGES')
    if rot:
        bmesh.ops.rotate(tmp, matrix=Euler(rot).to_matrix(), verts=tmp.verts)
    bmesh.ops.translate(tmp, vec=center, verts=tmp.verts)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mat_idx
        nf.smooth = False
    tmp.free()


def add_cyl(bm, p0, p1, r0, r1=None, segs=20, smooth=True, mat_idx=0):
    if r1 is None:
        r1 = r0
    p0, p1 = Vector(p0), Vector(p1)
    vec = p1 - p0
    ln = vec.length
    if ln < 1e-6:
        return
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=ln)
    quat = Vector((0, 0, 1)).rotation_difference(vec.normalized())
    bmesh.ops.rotate(tmp, matrix=quat.to_matrix(), verts=tmp.verts)
    bmesh.ops.translate(tmp, vec=(p0 + p1) * 0.5, verts=tmp.verts)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    ax = vec.normalized()
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mat_idx
        nf.smooth = smooth and (abs(f.normal.dot(ax)) < 0.85)
    tmp.free()


def finish_mesh(bm, name, mat_list):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name + "_M")
    bm.to_mesh(m)
    bm.free()
    for mt in mat_list:
        m.materials.append(mt)
    obj = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def export_glb(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', use_active_scene=True,
        export_yup=True, export_apply=False, export_materials='EXPORT'
    )
    print(f"Exported {filename} ({os.path.getsize(path)/1024.0:.1f} KB)")


# ---------------------------------------------------------------------------
# J1. 赣派江右流坑「丹霞红石门框 · 叠涩望火墙 · 多进天井堂屋」五层剖面
#     (arch_ganpai_skywell.glb)  bbox ~ [2.80, 3.18, 2.86]
# ---------------------------------------------------------------------------
def build_ganpai_skywell():
    reset_scene()
    mats = init_jiangxi_mats()

    # Layer 1: YZ_Gan_01_RedstonePool — 丹霞红石阶基、红石天井栏与“龙虎暗沟”四水明塘
    bm1 = bmesh.new()
    # Main bluestone/granite plinth (2.72 x 2.78)
    add_box(bm1, (0, 0, 0.11), (2.72, 2.78, 0.22), 0.008, 0)
    # Sunken central skywell basin + Dragon-Tiger side drainage channels
    add_box(bm1, (0, -0.34, 0.225), (1.06, 0.72, 0.04), 0.003, 1)  # water mirror
    # Carved Jiangxi Red Sandstone curb around skywell & front step stones
    for sx in (-0.56, 0.56):
        add_box(bm1, (sx, -0.34, 0.25), (0.07, 0.80, 0.08), 0.004, 2)
    for sy in (-0.72, 0.04):
        add_box(bm1, (0, sy, 0.25), (1.18, 0.07, 0.08), 0.004, 2)
    # Dragon-Tiger drainage groove outlets (left & right redstone spouts)
    for sx in (-0.88, 0.88):
        add_box(bm1, (sx, -0.34, 0.23), (0.56, 0.08, 0.04), 0.002, 2)
    # Front 3-step Red Sandstone threshold stairs & drum stones (红石抱鼓阶石)
    for st in range(3):
        add_box(bm1, (0, -1.44 - st * 0.11, 0.05 + (2 - st) * 0.06), (0.98, 0.14, 0.07), 0.004, 2)
    for sx in (-0.56, 0.56):
        add_cyl(bm1, (sx - 0.04, -1.42, 0.34), (sx + 0.04, -1.42, 0.34), 0.13, 0.13, 20, True, 2)
        add_box(bm1, (sx, -1.42, 0.24), (0.12, 0.28, 0.09), 0.003, 2)
    # Red Sandstone column bases (红石覆盆柱础)
    col_coords = [
        (-0.96, -0.82), (0.96, -0.82),
        (-0.56, -0.02), (0.56, -0.02),
        (-0.96, 0.18), (0.96, 0.18),
        (-0.96, 1.02), (-0.48, 1.02), (0.48, 1.02), (0.96, 1.02),
    ]
    for cx, cy in col_coords:
        add_cyl(bm1, (cx, cy, 0.22), (cx, cy, 0.30), 0.085, 0.064, 18, True, 2)
    finish_mesh(bm1, "YZ_Gan_01_RedstonePool", [mats["granite"], mats["pool"], mats["red_stone"]])

    # Layer 2: YZ_Gan_02_HallColumns — 江右梭柱穿斗柱网、凹肚红石大门框与堂屋太师壁隔扇
    bm2 = bmesh.new()
    for cx, cy in col_coords:
        # Entasis shuttle column (梭柱收分)
        add_cyl(bm2, (cx, cy, 0.30), (cx, cy, 1.48), 0.054, 0.058, 16, True, 0)
        add_cyl(bm2, (cx, cy, 1.48), (cx, cy, 2.08), 0.058, 0.046, 16, True, 0)
        add_box(bm2, (cx, cy, 2.11), (0.045, 0.045, 0.05), 0.002, 3)  # Exposed tenon
    # Iconic Ganpai Recessed "Aodu" Red Sandstone Portal (八字凹肚红砂石门框门罩) on front south facade!
    for sx in (-0.42, 0.42):
        add_box(bm2, (sx, -1.28, 0.92), (0.11, 0.14, 1.38), 0.005, 1)
    add_box(bm2, (0, -1.28, 1.66), (1.06, 0.18, 0.16), 0.006, 1)  # Redstone lintel plaque beam
    add_box(bm2, (0, -1.36, 1.66), (0.48, 0.04, 0.11), 0.003, 4)  # Gilt clan plaque "理学名家"
    # Double dark-lacquer plank doors slightly ajar
    add_box(bm2, (-0.20, -1.22, 0.90), (0.36, 0.04, 1.30), 0.003, 2, rot=(0, 0, 0.22))
    add_box(bm2, (0.20, -1.22, 0.90), (0.36, 0.04, 1.30), 0.003, 2, rot=(0, 0, -0.22))
    # Rear Ancestral Hall Screen Wall (堂屋太师壁 + 格子隔扇)
    add_box(bm2, (0, 0.96, 1.12), (1.12, 0.06, 1.64), 0.004, 5)
    for sx in (-0.74, 0.74):
        add_box(bm2, (sx, 0.56, 1.05), (0.38, 0.04, 1.50), 0.003, 2)
    finish_mesh(bm2, "YZ_Gan_02_HallColumns", [
        mats["tung_wood"], mats["red_stone"], mats["dark_wood"], mats["tenon"], mats["brass"], mats["lime_inner"]
    ])

    # Layer 3: YZ_Gan_03_MelonBeams — 赣派标志性桐油硕大“冬瓜梁”、卷云雀替与二层走马暗楼
    bm3 = bmesh.new()
    # Plump cambered "Winter-Melon Beams" (冬瓜梁：圆浑微拱月梁式大栿) spanning Y and X
    for sx in (-0.96, -0.56, 0.56, 0.96):
        for seg in range(6):
            t0, t1 = seg / 6.0, (seg + 1) / 6.0
            y0 = -0.82 + t0 * 1.84
            y1 = -0.82 + t1 * 1.84
            camber = 0.055 * math.sin(math.pi * (t0 + t1) * 0.5)
            add_cyl(bm3, (sx, y0, 1.92 + camber), (sx, y1, 1.92 + camber), 0.072, 0.072, 16, True, 0)
    # Transverse tie beams (穿枋) & carved brackets (雀替)
    for cy in (-0.82, -0.02, 0.52, 1.02):
        add_cyl(bm3, (-1.02, cy, 2.02), (1.02, cy, 2.02), 0.058, 0.058, 16, True, 0)
    for sx in (-0.56, 0.56):
        add_box(bm3, (sx * 0.82, -0.02, 1.80), (0.22, 0.045, 0.11), 0.005, 2)
    # Upper gallery mezzanine planks & railing around skywell (走马楼美人靠)
    add_box(bm3, (0, 0.56, 1.62), (1.92, 0.92, 0.04), 0.003, 0)
    add_box(bm3, (0, 0.12, 1.82), (1.14, 0.04, 0.34), 0.003, 1)
    finish_mesh(bm3, "YZ_Gan_03_MelonBeams", [mats["tung_wood"], mats["dark_wood"], mats["tenon"]])

    # Layer 4: YZ_Gan_04_WanghuoWall — 赣派素面青砖高耸叠涩“望火墙”（翘角封火山墙，两侧半剖）
    bm4 = bmesh.new()
    # Left & Right exposed blue-brick gable walls + Rear enclosing wall + Redstone corner quoins (红石包角柱)
    for sx in (-1.28, 1.28):
        add_box(bm4, (sx, 0.06, 1.38), (0.11, 2.48, 2.32), 0.004, 0)
        # Redstone corner quoin blocks (赣派青砖墙配红石包角！)
        for kz in range(5):
            add_box(bm4, (sx, -1.16, 0.38 + kz * 0.42), (0.13, 0.16, 0.22), 0.003, 1)
        # 3-tier Stepped Ganpai Wanghuo Gable with upturned swallowtail tips (赣式高翘鹊尾望火墙)
        tiers = [
            (0.06, 1.06, 2.72, 0.38),
            (-0.48, 0.90, 2.52, 0.34),
            (0.68, 0.96, 2.58, 0.34),
        ]
        for ty, tlen, tz, th in tiers:
            add_box(bm4, (sx, ty, tz), (0.13, tlen, th), 0.004, 0)
            add_box(bm4, (sx, ty, tz + th * 0.5 + 0.035), (0.19, tlen + 0.08, 0.06), 0.004, 2)
            # Signature Ganpai upturned horn tip (翘角望火尖)
            for end_sign in (-1, 1):
                add_box(
                    bm4,
                    (sx, ty + end_sign * (tlen * 0.5 + 0.05), tz + th * 0.5 + 0.11),
                    (0.15, 0.14, 0.14), 0.004, 2,
                    rot=(end_sign * -0.45, 0, 0)
                )
    # Rear blue-brick enclosure wall with carved redstone lattice air-vent window
    add_box(bm4, (0, 1.28, 1.42), (2.46, 0.11, 2.40), 0.004, 0)
    add_box(bm4, (0, 1.30, 1.65), (0.58, 0.15, 0.58), 0.004, 1)
    finish_mesh(bm4, "YZ_Gan_04_WanghuoWall", [mats["gan_brick"], mats["red_stone"], mats["tile"]])

    # Layer 5: YZ_Gan_05_InwardRoof — 四水归堂内倾小青瓦屋面（中央精确留出天井采光漏斗口）
    bm5 = bmesh.new()
    # North rear hall main roof sloping inward toward skywell (-Y) and outward (+Y)
    add_box(bm5, (0, 0.42, 2.42), (2.44, 0.96, 0.07), 0.004, 0, rot=(0.34, 0, 0))
    add_box(bm5, (0, 1.06, 2.48), (2.44, 0.62, 0.07), 0.004, 0, rot=(-0.32, 0, 0))
    add_box(bm5, (0, 0.80, 2.64), (2.48, 0.12, 0.12), 0.005, 0)  # Main ridge
    # Front entrance hall roof sloping inward toward skywell (+Y)
    add_box(bm5, (0, -0.96, 2.34), (2.44, 0.72, 0.07), 0.004, 0, rot=(-0.34, 0, 0))
    # Left & Right side corridor roofs sloping inward toward central skywell
    for sx in (-0.92, 0.92):
        add_box(bm5, (sx, -0.32, 2.28), (0.74, 0.86, 0.065), 0.004, 0, rot=(0, -sx * 0.36, 0))
    # Exposed cedar rafters around the central skywell drip edge (四水滴水椽口)
    for rx in range(-5, 6):
        add_box(bm5, (rx * 0.10, -0.01, 2.22), (0.03, 0.22, 0.03), 0.001, 1, rot=(0.34, 0, 0))
        add_box(bm5, (rx * 0.10, -0.66, 2.18), (0.03, 0.22, 0.03), 0.001, 1, rot=(-0.34, 0, 0))
    finish_mesh(bm5, "YZ_Gan_05_InwardRoof", [mats["tile"], mats["tung_wood"]])

    export_glb("arch_ganpai_skywell.glb")


# ---------------------------------------------------------------------------
# J2. 赣南龙南关西新围「四角炮楼 · 九井十八厅方形客家围屋」五层微缩烫样剖面
#     (arch_hakka_weiwu.glb)  bbox ~ [3.10, 2.88, 3.10]
# ---------------------------------------------------------------------------
def build_hakka_weiwu():
    reset_scene()
    mats = init_jiangxi_mats()

    # Layer 1: YZ_Wei_01_NineWellsBase — 花岗岩防卫台基与棋盘式“九井”采光理水石池矩阵
    bm1 = bmesh.new()
    add_box(bm1, (0, 0, 0.10), (3.04, 3.04, 0.20), 0.008, 0)
    # 3x3 Checkerboard "Nine Skywells" (九井水院矩阵) carved with redstone curbs & water mirrors!
    well_offsets = (-0.68, 0.0, 0.68)
    for wx in well_offsets:
        for wy in well_offsets:
            add_box(bm1, (wx, wy, 0.205), (0.28, 0.28, 0.03), 0.002, 1)
            add_box(bm1, (wx, wy, 0.215), (0.34, 0.035, 0.04), 0.002, 2)
            add_box(bm1, (wx, wy + 0.15, 0.215), (0.34, 0.035, 0.04), 0.002, 2)
            add_box(bm1, (wx, wy - 0.15, 0.215), (0.34, 0.035, 0.04), 0.002, 2)
    # Front arched defense gate stone threshold
    add_box(bm1, (0, -1.58, 0.06), (0.84, 0.22, 0.12), 0.004, 2)
    finish_mesh(bm1, "YZ_Wei_01_NineWellsBase", [mats["granite"], mats["pool"], mats["red_stone"]])

    # Layer 2: YZ_Wei_02_CornerBastions — 三合土配青砖巨厚外堡墙 + 四角凸出瞭望炮楼（前侧半剖）
    bm2 = bmesh.new()
    # Thick Sanhetu + Blue-brick perimeter fortress walls (West, East, North full height; South cut low at front corners to reveal interior!)
    add_box(bm2, (-1.34, 0.0, 0.96), (0.18, 2.52, 1.52), 0.005, 0)  # West wall
    add_box(bm2, (1.34, 0.0, 0.96), (0.18, 2.52, 1.52), 0.005, 0)   # East wall
    add_box(bm2, (0.0, 1.34, 0.96), (2.52, 0.18, 1.52), 0.005, 0)   # North wall
    # Front South fortress gate wall (slightly lower cutaway flanks + heavy iron-plated Redstone Triple Gate in center!)
    for sx in (-0.82, 0.82):
        add_box(bm2, (sx, -1.34, 0.68), (0.86, 0.18, 0.96), 0.005, 0)
    # Central Redstone Arch Portal (三重铁皮大门框)
    add_box(bm2, (-0.28, -1.36, 0.72), (0.14, 0.24, 1.04), 0.004, 2)
    add_box(bm2, (0.28, -1.36, 0.72), (0.14, 0.24, 1.04), 0.004, 2)
    add_box(bm2, (0.0, -1.36, 1.28), (0.74, 0.26, 0.18), 0.005, 2)
    add_box(bm2, (0.0, -1.48, 1.28), (0.42, 0.04, 0.11), 0.003, 3)  # Gilt plaque "关西新围"
    # Four Projecting Corner Watchtower Bastions (四角高耸炮楼 + 斜向射击狭孔)
    for sx in (-1.36, 1.36):
        for sy in (-1.36, 1.36):
            tower_h = 1.96 if sy > 0 else 1.62
            add_box(bm2, (sx, sy, 0.20 + tower_h * 0.5), (0.46, 0.46, tower_h), 0.006, 1)
            # Redstone quoins & dark loophole firing slits (炮眼射击孔)
            add_box(bm2, (sx, sy, 0.30), (0.49, 0.49, 0.18), 0.004, 2)
            add_box(bm2, (sx * 1.14, sy, 1.22), (0.04, 0.06, 0.18), 0.001, 4)
            add_box(bm2, (sx, sy * 1.14, 1.22), (0.06, 0.04, 0.18), 0.001, 4)
    finish_mesh(bm2, "YZ_Wei_02_CornerBastions", [
        mats["sanhetu"], mats["gan_brick"], mats["red_stone"], mats["brass"], mats["dark_wood"]
    ])

    # Layer 3: YZ_Wei_03_InnerGalleries — 围屋内圈双层穿斗木构环通“走马楼”回廊与百间居室
    bm3 = bmesh.new()
    # Outer ring of two-story residential rooms & continuous inner wooden veranda (走马通廊)
    for ring_r in (1.02, 1.20):
        for i in range(-3, 4):
            c = i * 0.34
            for (px, py) in ((c, 1.08), (-1.08, c), (1.08, c)):
                add_cyl(bm3, (px, py, 0.22), (px, py, 1.54), 0.028, 0.026, 12, True, 0)
    # 2nd floor continuous ring gallery deck & balustrade
    add_box(bm3, (0.0, 1.12, 0.92), (2.28, 0.32, 0.04), 0.002, 0)
    add_box(bm3, (-1.12, 0.0, 0.92), (0.32, 2.28, 0.04), 0.002, 0)
    add_box(bm3, (1.12, 0.0, 0.92), (0.32, 2.28, 0.04), 0.002, 0)
    add_box(bm3, (0.0, 0.96, 1.06), (2.02, 0.03, 0.22), 0.002, 1)
    add_box(bm3, (-0.96, 0.0, 1.06), (0.03, 2.02, 0.22), 0.002, 1)
    add_box(bm3, (0.96, 0.0, 1.06), (0.03, 2.02, 0.22), 0.002, 1)
    finish_mesh(bm3, "YZ_Wei_03_InnerGalleries", [mats["tung_wood"], mats["dark_wood"]])

    # Layer 4: YZ_Wei_04_CentralHalls — 围屋核心中轴“十八厅”三进宗祠（下厅—叙伦堂—享堂）大木梁架
    bm4 = bmesh.new()
    hall_y = (-0.34, 0.34, 0.88)  # Three axial halls interspersed among the Nine Skywells!
    for idx, hy in enumerate(hall_y):
        hw = 0.82 if idx == 1 else 0.72
        hh = 1.48 if idx == 1 else 1.32
        # 4 main timber columns + plump winter-melon beams per hall
        for sx in (-hw * 0.5, hw * 0.5):
            for dy in (-0.16, 0.16):
                add_cyl(bm4, (sx, hy + dy, 0.22), (sx, hy + dy, 0.22 + hh), 0.036, 0.032, 14, True, 0)
                add_box(bm4, (sx, hy + dy, 0.24 + hh), (0.032, 0.032, 0.04), 0.001, 2)
        add_cyl(bm4, (-hw * 0.54, hy, 0.18 + hh), (hw * 0.54, hy, 0.18 + hh), 0.048, 0.048, 14, True, 0)
        if idx == 1:
            # Central Xulun Ancestral Hall (叙伦堂) gilt plaque & ancestral screen
            add_box(bm4, (0, hy + 0.14, 0.72), (0.58, 0.04, 0.88), 0.003, 3)
            add_box(bm4, (0, hy - 0.15, 1.36), (0.34, 0.035, 0.10), 0.002, 1)
    # Transverse side halls flanking the central halls ("十八厅"棋盘厅房横梁)
    for sx in (-0.68, 0.68):
        for hy in (-0.34, 0.34):
            add_box(bm4, (sx, hy, 1.28), (0.38, 0.28, 0.05), 0.003, 0)
    finish_mesh(bm4, "YZ_Wei_04_CentralHalls", [mats["tung_wood"], mats["brass"], mats["tenon"], mats["lime_inner"]])

    # Layer 5: YZ_Wei_05_FortressRoof — 四周环合青瓦防御坡顶 + 四角炮楼重檐攒尖顶 + 中轴三厅屋面
    bm5 = bmesh.new()
    # Perimeter ring roofs (North, West, East full; South lower threshold eaves)
    add_box(bm5, (0.0, 1.18, 1.82), (2.36, 0.52, 0.06), 0.004, 0, rot=(0.30, 0, 0))
    add_box(bm5, (-1.18, 0.0, 1.82), (0.52, 2.36, 0.06), 0.004, 0, rot=(0, -0.30, 0))
    add_box(bm5, (1.18, 0.0, 1.82), (0.52, 2.36, 0.06), 0.004, 0, rot=(0, 0.30, 0))
    add_box(bm5, (0.0, -1.26, 1.46), (1.96, 0.38, 0.055), 0.003, 0, rot=(-0.28, 0, 0))
    # Four Corner Watchtower Pyramidal Pavilion Roofs (四角炮楼攒尖瓦顶)
    for sx in (-1.36, 1.36):
        for sy in (-1.36, 1.36):
            rz = 2.28 if sy > 0 else 1.94
            add_cyl(bm5, (sx, sy, rz - 0.08), (sx, sy, rz + 0.22), 0.42, 0.03, 4, False, 0)
            add_cyl(bm5, (sx, sy, rz + 0.22), (sx, sy, rz + 0.30), 0.04, 0.01, 12, True, 1)
    # Three Central Ancestral Hall Pitched Roofs leaving the 9 skywells open!
    for idx, hy in enumerate((-0.34, 0.34, 0.88)):
        rz = 1.86 if idx == 1 else 1.68
        rw = 0.92 if idx == 1 else 0.80
        add_box(bm5, (0, hy - 0.12, rz), (rw, 0.28, 0.05), 0.003, 0, rot=(-0.32, 0, 0))
        add_box(bm5, (0, hy + 0.12, rz), (rw, 0.28, 0.05), 0.003, 0, rot=(0.32, 0, 0))
    finish_mesh(bm5, "YZ_Wei_05_FortressRoof", [mats["tile"], mats["brass"]])

    export_glb("arch_hakka_weiwu.glb")


# ---------------------------------------------------------------------------
# RENDER 06: 江右营造双绝 × 永修样式雷立体烫样拆解定妆照
# ---------------------------------------------------------------------------
def render_shot_06_jiangxi():
    reset_scene()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    cprefs = bpy.context.preferences.addons.get("cycles")
    if cprefs:
        cprefs.preferences.compute_device_type = "METAL"
        cprefs.preferences.get_devices()
        for d in cprefs.preferences.devices:
            d.use = (d.type == "METAL")
    s.cycles.device = "GPU"
    s.cycles.samples = 56
    s.cycles.use_adaptive_sampling = True
    s.cycles.use_denoising = True
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080

    world = bpy.data.worlds.new("W_JX")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.055, 0.070, 0.088, 1.0)
    bg.inputs["Strength"].default_value = 0.70
    s.world = world

    bpy.ops.mesh.primitive_plane_add(size=42.0, location=(0, 0, -0.40))
    fl = bpy.context.active_object
    mf = make_mat("M_ShowFloor", (0.032, 0.038, 0.045), roughness=0.26)
    fl.data.materials.append(mf)

    sun_d = bpy.data.lights.new("L_Sun", type='SUN')
    sun_d.energy = 7.2
    sun_d.color = (1.0, 0.89, 0.74)
    sun_d.angle = math.radians(1.3)
    sun_o = bpy.data.objects.new("L_Sun", sun_d)
    s.collection.objects.link(sun_o)
    sun_o.rotation_euler = (Vector((0, 0, 0)) - Vector((-5.8, -5.2, 5.5))).normalized().to_track_quat('-Z', 'Y').to_euler()

    fill_d = bpy.data.lights.new("L_Fill", type='AREA')
    fill_d.energy = 155.0
    fill_d.size = 7.5
    fill_d.color = (0.80, 0.89, 1.0)
    fill_o = bpy.data.objects.new("L_Fill", fill_d)
    s.collection.objects.link(fill_o)
    fill_o.location = (5.2, -6.8, 5.8)
    fill_o.rotation_euler = (Vector((0, 0, 1.1)) - fill_o.location).normalized().to_track_quat('-Z', 'Y').to_euler()

    def imp(fn, loc, rz, deltas):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT_DIR, fn))
        added = [o for o in bpy.data.objects if o not in before]
        grp = bpy.data.objects.new("G_" + fn, None)
        s.collection.objects.link(grp)
        for o in added:
            if o.parent is None:
                o.parent = grp
            for k, dz in deltas.items():
                if o.name.startswith(k):
                    o.location.z += dz
        grp.location = loc
        grp.rotation_euler = (0, 0, math.radians(rz))

    imp("arch_ganpai_skywell.glb", (-2.05, 0.25, 0.05), 18, {
        "YZ_Gan_01_RedstonePool": -0.28,
        "YZ_Gan_02_HallColumns": -0.02,
        "YZ_Gan_03_MelonBeams": 0.28,
        "YZ_Gan_04_WanghuoWall": 0.62,
        "YZ_Gan_05_InwardRoof": 1.02,
    })

    imp("arch_hakka_weiwu.glb", (2.05, 0.25, 0.05), -20, {
        "YZ_Wei_01_NineWellsBase": -0.28,
        "YZ_Wei_02_CornerBastions": -0.02,
        "YZ_Wei_03_InnerGalleries": 0.28,
        "YZ_Wei_04_CentralHalls": 0.60,
        "YZ_Wei_05_FortressRoof": 0.96,
    })

    cd = bpy.data.cameras.new("CamJX")
    cd.lens = 35.0
    cd.dof.use_dof = True
    cd.dof.focus_distance = 8.4
    cd.dof.aperture_fstop = 6.4
    co = bpy.data.objects.new("CamJX", cd)
    s.collection.objects.link(co)
    co.location = (0.0, -7.85, 4.25)
    co.rotation_euler = (Vector((0, 0.1, 1.35)) - co.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    s.camera = co

    out_png = os.path.join(RENDER_DIR, "render_06_jiangxi_yangshilei_showcase.png")
    s.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {out_png}!")


if __name__ == "__main__":
    build_ganpai_skywell()
    build_hakka_weiwu()
    render_shot_06_jiangxi()
