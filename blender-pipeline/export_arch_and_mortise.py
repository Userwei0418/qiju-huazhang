import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = "/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/frontend/public/models"
os.makedirs(OUT_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_homefile(use_empty=True)


def make_mat(name, color, metallic=0.0, roughness=0.42, coat=0.0, alpha=1.0, emission=None, em_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (color[0], color[1], color[2], alpha)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    if emission and em_str > 0:
        bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = em_str
    return m


def init_mats():
    return {
        "stone": make_mat("M_Bluestone", (0.31, 0.34, 0.36), roughness=0.70),
        "marble": make_mat("M_WhiteMarble", (0.86, 0.85, 0.82), roughness=0.45, coat=0.2),
        "white_wall": make_mat("M_WhiteWall", (0.93, 0.91, 0.87), roughness=0.84),
        "pool": make_mat("M_MirrorPool", (0.04, 0.14, 0.16), metallic=0.05, roughness=0.04, coat=0.95),
        "tile_dark": make_mat("M_DaiwaTile", (0.13, 0.15, 0.17), roughness=0.46, coat=0.18),
        "nanmu": make_mat("M_SongNanmu", (0.39, 0.24, 0.115), roughness=0.30, coat=0.36),
        "burl": make_mat("M_NanmuBurl", (0.46, 0.29, 0.14), roughness=0.26, coat=0.44),
        "tenon": make_mat("M_TenonRaw", (0.67, 0.48, 0.26), roughness=0.48),
        "huali": make_mat("M_Huanghuali", (0.43, 0.175, 0.08), roughness=0.25, coat=0.52),
        "walnut": make_mat("M_Walnut", (0.18, 0.105, 0.068), roughness=0.36, coat=0.24),
        "cinnabar": make_mat("M_Cinnabar", (0.66, 0.13, 0.11), roughness=0.34, coat=0.32),
        "jade_green": make_mat("M_ArchGreen", (0.16, 0.42, 0.32), roughness=0.38, coat=0.25),
        "imperial_blue": make_mat("M_ArchBlue", (0.13, 0.24, 0.44), roughness=0.40, coat=0.25),
        "brass": make_mat("M_Brass", (0.80, 0.60, 0.28), metallic=0.92, roughness=0.22),
        "baitong": make_mat("M_WhiteBrass", (0.82, 0.80, 0.74), metallic=0.90, roughness=0.20),
        "rattan": make_mat("M_Rattan", (0.72, 0.57, 0.32), roughness=0.60),
        "silk": make_mat("M_XuanSilk", (0.92, 0.88, 0.80), roughness=0.65, alpha=0.90),
        "linen": make_mat("M_Linen", (0.87, 0.83, 0.76), roughness=0.84),
        "bamboo": make_mat("M_BambooGreen", (0.23, 0.42, 0.19), roughness=0.34, coat=0.25),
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


def add_ring(bm, center, normal_axis, major_r, tube_w, tube_h, segs=40, mat_idx=0):
    # Rectangular-section ring around Z, Y, or X
    pts = []
    ri, ro = major_r - tube_w * 0.5, major_r + tube_w * 0.5
    z0, z1 = -tube_h * 0.5, tube_h * 0.5
    tmp = bmesh.new()
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        pts.append((
            tmp.verts.new((ri * ca, ri * sa, z0)),
            tmp.verts.new((ro * ca, ro * sa, z0)),
            tmp.verts.new((ro * ca, ro * sa, z1)),
            tmp.verts.new((ri * ca, ri * sa, z1)),
        ))
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1, a2, a3 = pts[i]
        b0, b1, b2, b3 = pts[j]
        for q, sm in (((a3, a2, b2, b3), False), ((a1, b1, b2, a2), True), ((b0, a0, a3, b3), True), ((b0, b1, a1, a0), False)):
            f = tmp.faces.new(q)
            f.material_index = mat_idx
            f.smooth = sm
    if normal_axis == 'Y':
        bmesh.ops.rotate(tmp, matrix=Euler((math.pi * 0.5, 0, 0)).to_matrix(), verts=tmp.verts)
    elif normal_axis == 'X':
        bmesh.ops.rotate(tmp, matrix=Euler((0, math.pi * 0.5, 0)).to_matrix(), verts=tmp.verts)
    bmesh.ops.translate(tmp, vec=center, verts=tmp.verts)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mat_idx
        nf.smooth = f.smooth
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
# A1. 徽派“四水归堂”马头墙天井五层剖面 (arch_huizhou_skywell.glb)
# ---------------------------------------------------------------------------
def build_huizhou_skywell():
    reset_scene()
    mats = init_mats()

    # 01: 青石天井水池基座 (2.8 x 2.8, sunken central skywell pool!)
    bm1 = bmesh.new()
    # Perimeter raised stone floor around skywell opening [-0.58, 0.58] x [-0.46, 0.46]
    add_box(bm1, (0, 0, 0.06), (2.78, 2.78, 0.12), 0.006, 0)
    add_box(bm1, (0, -0.92, 0.16), (2.72, 0.88, 0.10), 0.005, 0)
    add_box(bm1, (0, 0.92, 0.16), (2.72, 0.88, 0.10), 0.005, 0)
    add_box(bm1, (-0.98, 0, 0.16), (0.76, 0.98, 0.10), 0.005, 0)
    add_box(bm1, (0.98, 0, 0.16), (0.76, 0.98, 0.10), 0.005, 0)
    # Central mirror water basin (明堂蓄水池) + stone curb
    add_box(bm1, (0, 0, 0.13), (1.18, 0.94, 0.025), 0.002, 1)
    for sy in (-0.48, 0.48):
        add_box(bm1, (0, sy, 0.22), (1.24, 0.05, 0.04), 0.003, 0)
    for sx in (-0.60, 0.60):
        add_box(bm1, (sx, 0, 0.22), (0.05, 0.98, 0.04), 0.003, 0)
    finish_mesh(bm1, "YZ_Hui_01_SkywellPool", [mats["stone"], mats["pool"]])

    # 02: 堂屋穿斗柱网与太师壁隔扇 (z = 0.21..1.42)
    bm2 = bmesh.new()
    col_xy = [(-1.12, -1.12), (1.12, -1.12), (-1.12, 1.12), (1.12, 1.12),
              (-0.62, -0.52), (0.62, -0.52), (-0.62, 0.52), (0.62, 0.52)]
    for cx, cy in col_xy:
        add_cyl(bm2, (cx, cy, 0.21), (cx, cy, 1.42), 0.044, 0.040, 16, True, 0)
        add_cyl(bm2, (cx, cy, 0.21), (cx, cy, 0.26), 0.068, 0.052, 16, True, 2)
    # Back hall 太师壁木隔断 & lattice doors
    add_box(bm2, (0, 0.82, 0.82), (1.36, 0.032, 1.18), 0.003, 1)
    for k in range(4):
        gx = -0.48 + k * 0.32
        add_box(bm2, (gx, -0.52, 0.78), (0.28, 0.028, 1.08), 0.003, 1)
    finish_mesh(bm2, "YZ_Hui_02_HallFrame", [mats["walnut"], mats["nanmu"], mats["stone"]])

    # 03: 徽雕冬瓜梁与跑马楼雕花栏杆 (z = 1.42..2.15)
    bm3 = bmesh.new()
    # Plump curved 冬瓜月梁 beams + carved 牛腿 corbels
    for sx in (-0.62, 0.62):
        add_cyl(bm3, (sx, -1.12, 1.46), (sx, 1.12, 1.46), 0.065, 0.065, 16, True, 0)
        add_box(bm3, (sx, -0.52, 1.36), (0.048, 0.24, 0.14), 0.006, 1)
        add_box(bm3, (sx, 0.52, 1.36), (0.048, 0.24, 0.14), 0.006, 1)
    for sy in (-0.52, 0.52):
        add_cyl(bm3, (-1.12, sy, 1.46), (1.12, sy, 1.46), 0.062, 0.062, 16, True, 0)
    # 2F 跑马楼美人靠回廊栏杆 overlooking central skywell!
    for sy in (-0.54, 0.54):
        add_box(bm3, (0, sy, 1.72), (1.28, 0.032, 0.34), 0.003, 1)
        add_box(bm3, (0, sy, 1.91), (1.32, 0.045, 0.032), 0.003, 0)
    for sx in (-0.64, 0.64):
        add_box(bm3, (sx, 0, 1.72), (0.032, 1.08, 0.34), 0.003, 1)
        add_box(bm3, (sx, 0, 1.91), (0.045, 1.12, 0.032), 0.003, 0)
    for cx, cy in col_xy:
        add_cyl(bm3, (cx, cy, 1.48), (cx, cy, 2.15), 0.038, 0.036, 14, True, 0)
    finish_mesh(bm3, "YZ_Hui_03_CarvedBeam", [mats["walnut"], mats["nanmu"]])

    # 04: 五岳朝天阶梯封火马头墙 (Left, Right & Back iconic whitewashed stepped gables!)
    bm4 = bmesh.new()
    # Back white wall
    add_box(bm4, (0, 1.34, 1.35), (2.72, 0.11, 2.26), 0.004, 0)
    add_box(bm4, (0, 1.34, 2.52), (2.78, 0.16, 0.055), 0.003, 1)
    # Left & Right stepped 马头墙 (3 ascending tiers toward center + upturned horse-head finials!)
    for sx in (-1.34, 1.34):
        # Tier 1 front & back
        for sy, h_tier in ((-0.92, 2.24), (0.92, 2.24), (-0.36, 2.58), (0.36, 2.58), (0.0, 2.90)):
            w_seg = 0.72 if abs(sy) > 0.6 else (0.58 if abs(sy) > 0.1 else 0.56)
            add_box(bm4, (sx, sy, h_tier * 0.5 + 0.10), (0.11, w_seg, h_tier - 0.18), 0.003, 0)
            # Dark tile coping cap + upturned 马头翘角!
            add_box(bm4, (sx, sy, h_tier + 0.02), (0.16, w_seg + 0.06, 0.048), 0.003, 1)
            fin_y = sy - math.copysign(w_seg * 0.5 + 0.03, sy) if abs(sy) > 0.1 else sy - 0.30
            add_box(bm4, (sx, fin_y, h_tier + 0.075), (0.14, 0.08, 0.09), 0.004, 1, rot=(math.radians(22), 0, 0))
    finish_mesh(bm4, "YZ_Hui_04_MatouWall", [mats["white_wall"], mats["tile_dark"]])

    # 05: 四水归堂内倾黛瓦屋面 (4 inward-sloping roofs draining rainwater into the central skywell!)
    bm5 = bmesh.new()
    # Front & Back inward slopes
    add_box(bm5, (0, -0.92, 2.26), (2.60, 0.92, 0.055), 0.004, 0, rot=(math.radians(-19), 0, 0))
    add_box(bm5, (0, 0.92, 2.26), (2.60, 0.92, 0.055), 0.004, 0, rot=(math.radians(19), 0, 0))
    # Left & Right inward slopes
    add_box(bm5, (-0.96, 0, 2.28), (0.86, 1.92, 0.055), 0.004, 0, rot=(0, math.radians(19), 0))
    add_box(bm5, (0.96, 0, 2.28), (0.86, 1.92, 0.055), 0.004, 0, rot=(0, math.radians(-19), 0))
    # Inner skywell drip eave trim (滴水檐口框)
    for sy in (-0.48, 0.48):
        add_box(bm5, (0, sy, 2.11), (1.16, 0.045, 0.045), 0.002, 1)
    for sx in (-0.56, 0.56):
        add_box(bm5, (sx, 0, 2.11), (0.045, 1.00, 0.045), 0.002, 1)
    finish_mesh(bm5, "YZ_Hui_05_InwardRoof", [mats["tile_dark"], mats["nanmu"]])
    export_glb("arch_huizhou_skywell.glb")


# ---------------------------------------------------------------------------
# A2. 京派四合院“一殿一卷”垂花门五层剖面 (arch_siheyuan_chuihua.glb)
# ---------------------------------------------------------------------------
def build_siheyuan_chuihua():
    reset_scene()
    mats = init_mats()

    # 01: 青白石须弥座与抱鼓石 (Drum stones at front!)
    bm1 = bmesh.new()
    add_box(bm1, (0, 0, 0.12), (2.28, 1.86, 0.24), 0.006, 0)
    for st in range(3):
        add_box(bm1, (0, -1.04 - st * 0.15, 0.04 + (2 - st) * 0.07), (1.16, 0.18, 0.08), 0.004, 0)
    # Pair of carved 抱鼓石 (stone drums on pedestals) at front gate!
    for sx in (-0.64, 0.64):
        add_box(bm1, (sx, -0.78, 0.32), (0.20, 0.42, 0.16), 0.005, 1)
        add_cyl(bm1, (sx - 0.07, -0.78, 0.54), (sx + 0.07, -0.78, 0.54), 0.18, 0.18, 24, True, 1)
    finish_mesh(bm1, "YZ_Chui_01_DrumPlinth", [mats["stone"], mats["marble"]])

    # 02: 四柱朱漆与棋盘屏门 (4 main crimson columns + green inner screen doors + 4 门簪)
    bm2 = bmesh.new()
    for sx in (-0.64, 0.64):
        for sy in (-0.05, 0.58):
            add_cyl(bm2, (sx, sy, 0.24), (sx, sy, 1.88), 0.058, 0.054, 20, True, 0)
    # 4-leaf green 屏门 + high wooden threshold 槛框 + 4 hexagonal 门簪
    add_box(bm2, (0, -0.05, 0.30), (1.20, 0.08, 0.10), 0.003, 0)
    add_box(bm2, (0, -0.05, 1.72), (1.26, 0.09, 0.08), 0.003, 0)
    for k in range(4):
        px = -0.44 + k * 0.293
        add_box(bm2, (px, -0.05, 1.02), (0.27, 0.036, 1.32), 0.003, 1)
        add_cyl(bm2, (px, -0.14, 1.72), (px, 0.02, 1.72), 0.034, 0.034, 6, False, 2)
    finish_mesh(bm2, "YZ_Chui_02_GatePosts", [mats["cinnabar"], mats["jade_green"], mats["brass"]])

    # 03: 悬空双垂莲柱与雕花雀替 (Hanging crimson columns ending in carved golden lotus pendants!)
    bm3 = bmesh.new()
    for sx in (-0.64, 0.64):
        # Cantilevered tie beams (麻叶抱头梁) reaching forward from y=-0.05 to y=-0.62
        add_box(bm3, (sx, -0.34, 1.68), (0.075, 0.62, 0.095), 0.004, 1)
        add_box(bm3, (sx, -0.34, 1.82), (0.075, 0.62, 0.085), 0.004, 2)
        # Hanging 垂莲柱 (from z=1.92 down to z=1.22 — floating 1m above ground!)
        add_cyl(bm3, (sx, -0.62, 1.34), (sx, -0.62, 1.92), 0.052, 0.052, 20, True, 0)
        # Carved golden lotus petals & bead finial (垂莲珠)
        add_cyl(bm3, (sx, -0.62, 1.25), (sx, -0.62, 1.34), 0.042, 0.072, 18, True, 3)
        add_cyl(bm3, (sx, -0.62, 1.18), (sx, -0.62, 1.25), 0.015, 0.045, 16, True, 3)
    # Front carved openwork 雀替 & 挂落花罩 between the two lotus pendants!
    add_box(bm3, (0, -0.62, 1.80), (1.22, 0.032, 0.14), 0.003, 1)
    for sx in (-0.46, 0.46):
        add_box(bm3, (sx, -0.62, 1.66), (0.28, 0.028, 0.14), 0.004, 3)
    finish_mesh(bm3, "YZ_Chui_03_LotusPendants", [mats["cinnabar"], mats["jade_green"], mats["imperial_blue"], mats["brass"]])

    # 04: 苏式彩画额枋与麻叶斗拱层 (z = 1.88..2.22)
    bm4 = bmesh.new()
    for sy in (-0.62, -0.05, 0.58):
        add_box(bm4, (0, sy, 1.94), (1.48, 0.085, 0.11), 0.003, 0)
        add_box(bm4, (0, sy, 2.03), (1.56, 0.11, 0.045), 0.002, 1)
    for sx in (-0.64, 0.64):
        add_box(bm4, (sx, -0.02, 1.96), (0.085, 1.34, 0.11), 0.003, 0)
    # 6 painted Dougong sets
    for dx in (-0.64, 0.0, 0.64):
        for dy in (-0.62, 0.58):
            add_box(bm4, (dx, dy, 2.10), (0.14, 0.14, 0.065), 0.002, 2)
            add_box(bm4, (dx, dy, 2.17), (0.30, 0.065, 0.055), 0.002, 1)
            add_box(bm4, (dx, dy, 2.17), (0.065, 0.30, 0.055), 0.002, 1)
    finish_mesh(bm4, "YZ_Chui_04_PaintedBeam", [mats["imperial_blue"], mats["jade_green"], mats["cinnabar"]])

    # 05: 前卷棚后歇山勾连搭筒瓦双屋顶 (Twin coupled roofs: curved 卷棚 front + ridged 歇山 back!)
    bm5 = bmesh.new()
    # Front 卷棚顶 (rounded ridge at y=-0.34)
    add_box(bm5, (0, -0.58, 2.34), (2.18, 0.58, 0.055), 0.004, 0, rot=(math.radians(22), 0, 0))
    add_box(bm5, (0, -0.14, 2.34), (2.18, 0.52, 0.055), 0.004, 0, rot=(math.radians(-20), 0, 0))
    add_cyl(bm5, (-1.08, -0.35, 2.45), (1.08, -0.35, 2.45), 0.075, 0.075, 16, True, 0)
    # Rear 歇山殿顶 (higher main ridge at y=+0.28 with 鸱吻 ridge beasts!)
    add_box(bm5, (0, 0.04, 2.48), (2.28, 0.62, 0.058), 0.004, 0, rot=(math.radians(25), 0, 0))
    add_box(bm5, (0, 0.54, 2.48), (2.28, 0.68, 0.058), 0.004, 0, rot=(math.radians(-25), 0, 0))
    add_box(bm5, (0, 0.28, 2.66), (1.76, 0.09, 0.11), 0.004, 0)
    for sx in (-0.88, 0.88):
        add_box(bm5, (sx, 0.28, 2.75), (0.10, 0.11, 0.14), 0.005, 1)  # 鸱吻兽吻
    finish_mesh(bm5, "YZ_Chui_05_TwinRoof", [mats["tile_dark"], mats["brass"]])
    export_glb("arch_siheyuan_chuihua.glb")


# ---------------------------------------------------------------------------
# A3. 佛光寺盛唐“七铺作双抄双下昂”大木斗拱解剖 (arch_tang_dougong.glb)
# ---------------------------------------------------------------------------
def build_tang_dougong():
    reset_scene()
    mats = init_mats()

    # 01: 盛唐卷杀檐柱头、澜额普拍枋与大栌斗 (z = 0..0.92)
    bm1 = bmesh.new()
    add_cyl(bm1, (0, 0, 0.0), (0, 0, 0.08), 0.26, 0.20, 24, True, 2)  # 覆盆莲花柱础
    add_cyl(bm1, (0, 0, 0.08), (0, 0, 0.62), 0.145, 0.142, 24, True, 0)
    add_cyl(bm1, (0, 0, 0.62), (0, 0, 0.72), 0.142, 0.128, 24, True, 0)  # 唐制柱头卷杀!
    add_box(bm1, (0, 0, 0.58), (1.56, 0.13, 0.22), 0.004, 0)  # 阑额
    add_box(bm1, (0, 0, 0.73), (1.62, 0.22, 0.075), 0.004, 0)  # 普拍枋
    # Giant Tang 栌斗 (32cm wide!)
    add_box(bm1, (0, 0, 0.80), (0.28, 0.28, 0.07), 0.005, 1)  # 斗欹
    add_box(bm1, (0, 0, 0.88), (0.34, 0.34, 0.095), 0.004, 0)  # 斗耳平
    finish_mesh(bm1, "YZ_Dg_01_ColumnLudou", [mats["cinnabar"], mats["tenon"], mats["stone"]])

    # 02: 第一跳偷心华拱与泥道慢拱 (z = 0.90..1.14)
    bm2 = bmesh.new()
    add_box(bm2, (0, 0, 0.96), (0.095, 0.78, 0.14), 0.004, 0)  # 华拱第一跳 (Y出跳)
    add_box(bm2, (0, 0, 0.96), (0.78, 0.095, 0.14), 0.004, 0)  # 泥道拱 (X向)
    for d in (-0.34, 0.34):
        add_box(bm2, (0, d, 1.06), (0.13, 0.13, 0.075), 0.003, 1)  # 交互斗
        add_box(bm2, (d, 0, 1.06), (0.13, 0.13, 0.075), 0.003, 1)  # 散斗
    add_box(bm2, (0, 0, 1.12), (1.16, 0.092, 0.12), 0.004, 0)  # 泥道慢拱
    finish_mesh(bm2, "YZ_Dg_02_FirstHua", [mats["cinnabar"], mats["nanmu"]])

    # 03: 第二跳华拱与瓜子重拱 (z = 1.10..1.36)
    bm3 = bmesh.new()
    add_box(bm3, (0, 0, 1.16), (0.095, 1.24, 0.14), 0.004, 0)  # 第二跳华拱
    for sy in (-0.56, 0.56):
        add_box(bm3, (0, sy, 1.25), (0.13, 0.13, 0.07), 0.003, 1)
        add_box(bm3, (0, sy, 1.32), (0.68, 0.088, 0.11), 0.003, 0)  # 瓜子拱
        add_box(bm3, (0, sy, 1.41), (0.98, 0.088, 0.11), 0.003, 1)  # 瓜子慢拱
    finish_mesh(bm3, "YZ_Dg_03_SecondHua", [mats["cinnabar"], mats["nanmu"]])

    # 04: 斜穿双下昂与批竹昂嘴杠杆层 (Iconic Tang twin diagonal lever arms!)
    bm4 = bmesh.new()
    ang_tilt = math.radians(26.0)
    # Lower Ang 1 & Upper Ang 2 slanting down-forward toward -Y (front eave!)
    add_box(bm4, (0, -0.06, 1.42), (0.092, 1.68, 0.13), 0.004, 0, rot=(ang_tilt, 0, 0))
    add_box(bm4, (0, -0.14, 1.58), (0.092, 1.84, 0.13), 0.004, 1, rot=(ang_tilt, 0, 0))
    # Sharp 批竹昂嘴 bevel tips at front (-Y)
    add_box(bm4, (0, -0.86, 1.06), (0.088, 0.22, 0.065), 0.003, 1, rot=(ang_tilt, 0, 0))
    add_box(bm4, (0, -0.98, 1.19), (0.088, 0.22, 0.065), 0.003, 0, rot=(ang_tilt, 0, 0))
    # Rear indoor beam tail counterweight (乳栿/草栿梁尾压住昂尾)
    add_box(bm4, (0, 0.48, 1.66), (0.14, 0.92, 0.18), 0.005, 0)
    finish_mesh(bm4, "YZ_Dg_04_DoubleAng", [mats["cinnabar"], mats["tenon"]])

    # 05: 令拱耍头、撩檐槫与深挑檐椽飞子 (z = 1.48..2.18)
    bm5 = bmesh.new()
    add_box(bm5, (0, -0.96, 1.36), (0.86, 0.088, 0.11), 0.003, 0)  # 外转令拱
    add_box(bm5, (0, -0.15, 1.52), (0.088, 1.78, 0.10), 0.003, 1)  # 批竹耍头
    # Round 撩檐槫 (eave purlin) & 罗汉枋 + 9 deep Tang rafters (檐椽 + 飞子)
    add_cyl(bm5, (-0.98, -0.96, 1.48), (0.98, -0.96, 1.48), 0.068, 0.068, 20, True, 0)
    add_cyl(bm5, (-0.98, 0.0, 1.86), (0.98, 0.0, 1.86), 0.072, 0.072, 20, True, 0)
    for r in range(9):
        rx = -0.84 + r * 0.21
        add_cyl(bm5, (rx, 0.35, 2.02), (rx, -1.28, 1.32), 0.028, 0.026, 12, True, 1)
        add_box(bm5, (rx, -1.24, 1.37), (0.042, 0.38, 0.034), 0.002, 0, rot=(math.radians(21), 0, 0))  # 飞椽翘起
    # Roof eave tile strip
    add_box(bm5, (0, -0.48, 1.74), (1.96, 1.88, 0.052), 0.004, 2, rot=(math.radians(22), 0, 0))
    finish_mesh(bm5, "YZ_Dg_05_EavePurlin", [mats["cinnabar"], mats["nanmu"], mats["tile_dark"]])
    export_glb("arch_tang_dougong.glb")


# ---------------------------------------------------------------------------
# A4. 苏式云墙满月洞门借景四层剖面 (arch_moon_gate_wall.glb)
# ---------------------------------------------------------------------------
def build_moon_gate_wall():
    reset_scene()
    mats = init_mats()

    # 01: 青石须弥勒脚与花街铺地
    bm1 = bmesh.new()
    add_box(bm1, (0, 0, 0.07), (2.56, 1.28, 0.14), 0.006, 0)
    add_box(bm1, (0, 0, 0.17), (2.46, 0.34, 0.08), 0.004, 0)
    finish_mesh(bm1, "YZ_Moon_01_StoneBase", [mats["stone"]])

    # 02: 粉白云墙与砖璇满月圆门洞 (Center circular opening R=0.76m at z=1.08!)
    bm2 = bmesh.new()
    # Left & right white wall wings flanking the circular moon gate
    add_box(bm2, (-0.98, 0, 1.12), (0.48, 0.22, 1.86), 0.004, 0)
    add_box(bm2, (0.98, 0, 1.12), (0.48, 0.22, 1.86), 0.004, 0)
    # Spandrel arch blocks around circle center (0, 0, 1.06), R_hole = 0.72
    segs = 36
    r_in, r_out = 0.72, 0.81
    add_ring(bm2, (0, 0, 1.06), 'Y', (r_in + r_out) * 0.5, r_out - r_in, 0.25, segs=40, mat_idx=1)
    # Fill upper corners between circle R=0.80 and top wall z=2.05, x in [-0.75, 0.75]
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        x0, z0 = r_out * math.cos(a0), 1.06 + r_out * math.sin(a0)
        x1, z1 = r_out * math.cos(a1), 1.06 + r_out * math.sin(a1)
        if z0 > 1.05 and z1 > 1.05:
            cx = (x0 + x1) * 0.5
            top_h = 2.05 - max(z0, z1)
            if top_h > 0.02:
                add_box(bm2, (cx, 0, max(z0, z1) + top_h * 0.5), (abs(x1 - x0) + 0.03, 0.22, top_h), 0.001, 0)
    finish_mesh(bm2, "YZ_Moon_02_WhiteWall", [mats["white_wall"], mats["tile_dark"]])

    # 03: 起伏云墙黛瓦压顶花脊
    bm3 = bmesh.new()
    for i in range(17):
        t = i / 16
        px = -1.24 + t * 2.48
        pz = 2.08 + 0.14 * math.sin(t * math.pi)
        rot_y = -0.14 * math.pi * math.cos(t * math.pi) / 2.48
        add_box(bm3, (px, 0, pz), (0.18, 0.34, 0.065), 0.004, 0, rot=(0, rot_y, 0))
    for sx in (-1.26, 1.26):
        add_box(bm3, (sx, 0, 2.15), (0.10, 0.34, 0.12), 0.004, 0, rot=(0, math.radians(-22 if sx > 0 else 22), 0))
    finish_mesh(bm3, "YZ_Moon_03_TileCrest", [mats["tile_dark"]])

    # 04: 门后太湖瘦石与修竹借景层
    bm4 = bmesh.new()
    add_box(bm4, (-0.18, 0.42, 0.45), (0.28, 0.22, 0.62), 0.04, 0)
    add_box(bm4, (-0.06, 0.44, 0.78), (0.22, 0.18, 0.48), 0.04, 0)
    for bx, bz in ((0.18, 2.15), (0.30, 2.28), (0.06, 1.98)):
        add_cyl(bm4, (bx, 0.45, 0.14), (bx - 0.06, 0.42, bz), 0.020, 0.014, 10, True, 1)
        for lz in (1.15, 1.48, 1.82):
            add_box(bm4, (bx - 0.04, 0.42, lz), (0.26, 0.08, 0.028), 0.004, 1, rot=(0, 0.25, 0.4))
    finish_mesh(bm4, "YZ_Moon_04_BambooRock", [mats["stone"], mats["bamboo"]])
    export_glb("arch_moon_gate_wall.glb")


# ---------------------------------------------------------------------------
# B1. 明代江南千工拔步床 · 屋中之屋 6 层拆解 (mortise_babu_bed.glb)
# ---------------------------------------------------------------------------
def build_babu_bed():
    reset_scene()
    mats = init_mats()
    W, D = 2.16, 1.82  # Front corridor at -Y (+Z in Three), Inner bed at +Y (-Z in Three)

    # 01: 回纹滴水踏步地平底座 (z = 0..0.18)
    bm1 = bmesh.new()
    add_box(bm1, (0, 0, 0.09), (W, D, 0.18), 0.006, 0)
    add_box(bm1, (0, -D * 0.5 - 0.14, 0.045), (1.16, 0.28, 0.09), 0.004, 1)  # 踏步脚踏
    finish_mesh(bm1, "YZ_Babu_01_BasePlatform", [mats["huali"], mats["nanmu"]])

    # 02: 前廊碧纱橱围栏与廊侧小几 (y in [-0.90, -0.22])
    bm2 = bmesh.new()
    for sx in (-1.04, 1.04):
        add_cyl(bm2, (sx, -0.86, 0.18), (sx, -0.86, 1.98), 0.026, 0.024, 16, True, 0)
        # Side corridor railings
        add_box(bm2, (sx, -0.54, 0.48), (0.032, 0.64, 0.56), 0.003, 0)
    # Front entrance twin railings leaving central 1.05m doorway
    for sx in (-0.78, 0.78):
        add_box(bm2, (sx, -0.86, 0.48), (0.52, 0.034, 0.56), 0.003, 0)
    # Built-in corridor dressing/tea table on left side!
    add_box(bm2, (-0.82, -0.54, 0.68), (0.38, 0.48, 0.028), 0.003, 1)
    finish_mesh(bm2, "YZ_Babu_02_CorridorRail", [mats["huali"], mats["burl"]])

    # 03: 内室四柱攒边棕藤床榻 (y in [-0.20, +0.86])
    bm3 = bmesh.new()
    add_box(bm3, (0, 0.33, 0.48), (2.08, 1.06, 0.068), 0.005, 0)
    add_box(bm3, (0, 0.33, 0.53), (1.96, 0.96, 0.042), 0.010, 1)  # 软藤席与素麻褥
    add_cyl(bm3, (-0.72, 0.68, 0.59), (-0.25, 0.68, 0.59), 0.065, 0.065, 16, True, 2)  # 引枕
    for sx in (-1.02, 1.02):
        for sy in (-0.18, 0.84):
            add_cyl(bm3, (sx, sy, 0.18), (sx, sy, 1.98), 0.028, 0.026, 16, True, 0)
    finish_mesh(bm3, "YZ_Babu_03_BedFrame", [mats["huali"], mats["rattan"], mats["linen"]])

    # 04: 三面万字锦透雕围屏 (Back & Left/Right carved panels around bed)
    bm4 = bmesh.new()
    add_box(bm4, (0, 0.84, 0.86), (2.02, 0.032, 0.68), 0.004, 0)
    add_box(bm4, (0, 0.83, 0.86), (1.68, 0.042, 0.42), 0.004, 1)
    for sx in (-1.02, 1.02):
        add_box(bm4, (sx, 0.33, 0.78), (0.032, 1.00, 0.52), 0.004, 0)
    finish_mesh(bm4, "YZ_Babu_04_ScreenPanels", [mats["huali"], mats["brass"]])

    # 05: 镂空冰裂纹挂落花罩 (Front & Middle arched openwork friezes at z = 1.62..1.96)
    bm5 = bmesh.new()
    for gy in (-0.86, -0.18):
        add_box(bm5, (0, gy, 1.86), (2.06, 0.032, 0.20), 0.003, 0)
        for sx in (-0.84, 0.84):
            add_box(bm5, (sx, gy, 1.56), (0.38, 0.028, 0.42), 0.003, 1)
    finish_mesh(bm5, "YZ_Babu_05_GualuoFrieze", [mats["huali"], mats["nanmu"]])

    # 06: 盝顶承尘斗拱帐顶 (z = 1.98..2.18)
    bm6 = bmesh.new()
    add_box(bm6, (0, 0.0, 2.02), (2.20, 1.84, 0.065), 0.005, 0)
    add_box(bm6, (0, 0.0, 2.11), (1.88, 1.52, 0.095), 0.006, 1)
    finish_mesh(bm6, "YZ_Babu_06_CanopyTop", [mats["huali"], mats["burl"]])
    export_glb("mortise_babu_bed.glb")


# ---------------------------------------------------------------------------
# B2. 六根鲁班锁 · 十字暗榫心法标本 (mortise_luban_lock.glb)
# ---------------------------------------------------------------------------
def build_luban_lock():
    reset_scene()
    mats = init_mats()
    cz = 0.28  # Center at z=0.28 so bottom rests at z=0!
    L, B = 0.54, 0.088

    def make_notched_bar(name, axis, offset_pos, main_mat, has_notch=True):
        bm = bmesh.new()
        if axis == 'X':
            add_box(bm, (offset_pos[0], offset_pos[1], cz + offset_pos[2]), (L, B, B), 0.003, 0)
            if has_notch:
                add_box(bm, (0, offset_pos[1], cz + offset_pos[2] + 0.015), (B * 2.05, B * 1.02, B * 0.52), 0.001, 1)
        elif axis == 'Y':
            add_box(bm, (offset_pos[0], offset_pos[1], cz + offset_pos[2]), (B, L, B), 0.003, 0)
            if has_notch:
                add_box(bm, (offset_pos[0] + 0.015, 0, cz + offset_pos[2]), (B * 0.52, B * 2.05, B * 1.02), 0.001, 1)
        else:
            add_box(bm, (offset_pos[0], offset_pos[1], cz + offset_pos[2]), (B, B, L), 0.003, 0)
            if has_notch:
                add_box(bm, (offset_pos[0], offset_pos[1] + 0.015, cz), (B * 1.02, B * 0.52, B * 2.05), 0.001, 1)
        finish_mesh(bm, name, [main_mat, mats["tenon"]])

    make_notched_bar("YZ_Luban_01_PillarX1", 'X', (0, -B * 0.52, 0), mats["huali"], True)
    make_notched_bar("YZ_Luban_02_PillarX2", 'X', (0, B * 0.52, 0), mats["huali"], True)
    make_notched_bar("YZ_Luban_03_PillarY1", 'Y', (0, 0, B * 0.52), mats["nanmu"], True)
    make_notched_bar("YZ_Luban_04_PillarY2", 'Y', (0, 0, -B * 0.52), mats["nanmu"], True)
    make_notched_bar("YZ_Luban_05_PillarZ1", 'Z', (-B * 0.52, 0, 0), mats["walnut"], True)
    make_notched_bar("YZ_Luban_06_KeyPinZ2", 'Z', (B * 0.52, 0, 0), mats["cinnabar"], False)  # Solid locking key pin!
    export_glb("mortise_luban_lock.glb")


# ---------------------------------------------------------------------------
# B3. 明代黄花梨圆后背折叠交椅 (mortise_jiaoyi_chair.glb)
# ---------------------------------------------------------------------------
def build_jiaoyi_chair():
    reset_scene()
    mats = init_mats()

    # 01: 荷叶铜饰五接椅圈
    bm1 = bmesh.new()
    pts = []
    for i in range(41):
        u = (i / 40) * 2.0 - 1.0
        ang = u * math.radians(116)
        px = (0.31 + 0.03 * (u ** 2)) * math.sin(ang)
        py = 0.24 * math.cos(ang)
        pz = 0.96 - 0.26 * (abs(u) ** 1.5)
        pts.append(Vector((px, py, pz)))
    for i in range(40):
        um = ((i + 0.5) / 40) * 2.0 - 1.0
        brass_wrap = any(abs(abs(um) - j) < 0.045 for j in (0.0, 0.42, 0.78))
        add_cyl(bm1, pts[i], pts[i + 1], 0.019, 0.019, 14, True, 1 if brass_wrap else 0)
    finish_mesh(bm1, "YZ_Jiaoyi_01_CrestRail", [mats["huali"], mats["brass"]])

    # 02: 麒麟云纹三段攒框靠背与弯材后撑
    bm2 = bmesh.new()
    for k in range(14):
        t0, t1 = k / 14, (k + 1) / 14
        z0, z1 = 0.48 + t0 * 0.46, 0.48 + t1 * 0.46
        y0 = 0.20 - 0.025 * math.sin(t0 * math.pi)
        add_box(bm2, (0, y0, (z0 + z1) * 0.5), (0.125, 0.016, (z1 - z0) + 0.004), 0.002, 0)
    add_box(bm2, (0, 0.19, 0.74), (0.095, 0.022, 0.12), 0.005, 1)
    for sx in (-0.28, 0.28):
        add_cyl(bm2, (sx, -0.14, 0.48), (sx * 1.05, 0.02, 0.76), 0.014, 0.012, 12, True, 0)
    finish_mesh(bm2, "YZ_Jiaoyi_02_CarvedSplat", [mats["huali"], mats["brass"]])

    # 03: 丝绦编织软屉座面与前后横轴木
    bm3 = bmesh.new()
    add_cyl(bm3, (-0.30, -0.19, 0.48), (0.30, -0.19, 0.48), 0.024, 0.024, 16, True, 0)
    add_cyl(bm3, (-0.30, 0.19, 0.48), (0.30, 0.19, 0.48), 0.024, 0.024, 16, True, 0)
    add_box(bm3, (0, 0, 0.47), (0.54, 0.36, 0.018), 0.003, 1)
    finish_mesh(bm3, "YZ_Jiaoyi_03_WovenSeat", [mats["huali"], mats["linen"]])

    # 04: 黄铜轴钉前后 X 交叉折叠腿
    bm4 = bmesh.new()
    for sx in (-0.285, 0.285):
        add_cyl(bm4, (sx, -0.22, 0.04), (sx, 0.19, 0.48), 0.020, 0.020, 14, True, 0)
        add_cyl(bm4, (sx, 0.22, 0.04), (sx, -0.19, 0.48), 0.020, 0.020, 14, True, 0)
        # Brass axle rivet pin at X-intersection!
        add_cyl(bm4, (sx - 0.028, 0.0, 0.26), (sx + 0.028, 0.0, 0.26), 0.026, 0.026, 16, True, 1)
    finish_mesh(bm4, "YZ_Jiaoyi_04_CrossLegs", [mats["huali"], mats["brass"]])

    # 05: 活络铜包角脚踏托泥
    bm5 = bmesh.new()
    for sx in (-0.285, 0.285):
        add_box(bm5, (sx, 0.0, 0.022), (0.048, 0.52, 0.042), 0.004, 0)
    add_box(bm5, (0, 0.22, 0.022), (0.60, 0.045, 0.042), 0.004, 0)
    add_box(bm5, (0, -0.30, 0.026), (0.52, 0.18, 0.028), 0.004, 0)
    add_box(bm5, (0, -0.30, 0.042), (0.24, 0.12, 0.005), 0.001, 1)
    finish_mesh(bm5, "YZ_Jiaoyi_05_FootrestBase", [mats["huali"], mats["brass"]])
    export_glb("mortise_jiaoyi_chair.glb")


# ---------------------------------------------------------------------------
# B4. 明式黄花梨圆角柜 · 木轴门枢 5 层拆解 (mortise_guantou_cabinet.glb)
# ---------------------------------------------------------------------------
def build_guantou_cabinet():
    reset_scene()
    mats = init_mats()

    # 01: 喷出攒边柜帽顶盖 (Top overhanging cap with upper wooden pivot sockets!)
    bm1 = bmesh.new()
    add_box(bm1, (0, 0, 1.79), (0.96, 0.48, 0.044), 0.006, 0)
    for sx in (-0.43, 0.43):
        add_box(bm1, (sx, -0.19, 1.755), (0.045, 0.045, 0.032), 0.002, 1)  # 上门臼窝块
    finish_mesh(bm1, "YZ_Cab_01_TopCap", [mats["huali"], mats["tenon"]])

    # 02: 侧脚 A 字挓度四柱柜体与层板
    bm2 = bmesh.new()
    # Slight upward taper (A-frame 侧脚收分: bottom ±0.45, top ±0.42!)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_cyl(bm2, (sx * 0.45, sy * 0.21, 0.0), (sx * 0.42, sy * 0.195, 1.77), 0.024, 0.021, 16, True, 0)
        # Side panels
        add_box(bm2, (sx * 0.435, 0, 1.02), (0.018, 0.38, 1.46), 0.002, 1, rot=(0, math.radians(-sx * 0.95), 0))
    # Back panel + 2 interior shelves + drawer box
    add_box(bm2, (0, 0.20, 1.02), (0.86, 0.016, 1.46), 0.002, 1)
    for sz in (0.28, 0.78, 1.26):
        add_box(bm2, (0, 0.01, sz), (0.85, 0.38, 0.022), 0.002, 1)
    finish_mesh(bm2, "YZ_Cab_02_SplayedFrame", [mats["huali"], mats["burl"]])

    # 03: 上下木门枢自动微倾双开门扇 (Wooden-hinge pivot doors with exposed top & bottom wooden pins!)
    bm3 = bmesh.new()
    for sx in (-1.0, 1.0):
        dx = sx * 0.208
        add_box(bm3, (dx, -0.195, 1.02), (0.395, 0.024, 1.44), 0.003, 0)
        # Exposed integral wooden pivot pins (木门轴上下门枢!) at outer edge sx * 0.39
        add_cyl(bm3, (sx * 0.39, -0.195, 1.74), (sx * 0.39, -0.195, 1.785), 0.012, 0.012, 12, True, 1)
        add_cyl(bm3, (sx * 0.39, -0.195, 0.255), (sx * 0.39, -0.195, 0.30), 0.012, 0.012, 12, True, 1)
    finish_mesh(bm3, "YZ_Cab_03_PivotDoors", [mats["burl"], mats["tenon"]])

    # 04: 活动闩杆与白铜圆形面叶吊牌
    bm4 = bmesh.new()
    add_box(bm4, (0, -0.202, 1.02), (0.032, 0.028, 1.44), 0.002, 0)
    # 3 Circular Baitong (white brass) lockplates & pulls!
    for lx in (-0.055, 0.0, 0.055):
        add_cyl(bm4, (lx, -0.218, 1.04), (lx, -0.212, 1.04), 0.042, 0.042, 24, False, 1)
    add_box(bm4, (0, -0.222, 0.99), (0.014, 0.010, 0.065), 0.002, 1)
    finish_mesh(bm4, "YZ_Cab_04_CenterStile", [mats["huali"], mats["baitong"]])

    # 05: 下门臼底枨与壶门卷草牙条
    bm5 = bmesh.new()
    add_box(bm5, (0, -0.20, 0.27), (0.88, 0.042, 0.036), 0.003, 0)
    add_box(bm5, (0, -0.20, 0.215), (0.84, 0.022, 0.072), 0.004, 0)
    for sx in (-0.39, 0.39):
        add_box(bm5, (sx, -0.20, 0.285), (0.042, 0.042, 0.022), 0.002, 1)
    finish_mesh(bm5, "YZ_Cab_05_BaseApron", [mats["huali"], mats["tenon"]])
    export_glb("mortise_guantou_cabinet.glb")


# ---------------------------------------------------------------------------
# B5. 宋式高束腰霸王枨香花几 · 5 层拆解 (mortise_fangjiao_stand.glb)
# ---------------------------------------------------------------------------
def build_fangjiao_stand():
    reset_scene()
    mats = init_mats()

    # 01: 冰盘沿攒边打槽楠木几面 (z = 0.84..0.88)
    bm1 = bmesh.new()
    add_box(bm1, (0, 0, 0.86), (0.50, 0.50, 0.036), 0.004, 0)
    add_box(bm1, (0, 0, 0.862), (0.38, 0.38, 0.034), 0.002, 1)
    add_box(bm1, (0, 0, 0.835), (0.44, 0.44, 0.018), 0.002, 2)  # Underside mortise cleat
    finish_mesh(bm1, "YZ_Stand_01_TopFrame", [mats["huali"], mats["burl"], mats["tenon"]])

    # 02: 高束腰绦环板鱼门洞 (z = 0.72..0.84)
    bm2 = bmesh.new()
    for s in (-0.21, 0.21):
        add_box(bm2, (0, s, 0.78), (0.42, 0.018, 0.10), 0.002, 0)
        add_box(bm2, (s, 0, 0.78), (0.018, 0.42, 0.10), 0.002, 0)
    for sx in (-0.21, 0.21):
        for sy in (-0.21, 0.21):
            add_box(bm2, (sx, sy, 0.78), (0.028, 0.028, 0.12), 0.001, 1)
    finish_mesh(bm2, "YZ_Stand_02_HighWaist", [mats["huali"], mats["tenon"]])

    # 03: 四根 S 形霸王枨勾挂暗撑 (Curving from inner leg z=0.46 up to center underside z=0.83!)
    bm3 = bmesh.new()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            p0 = Vector((sx * 0.21, sy * 0.21, 0.48))
            pm = Vector((sx * 0.12, sy * 0.12, 0.68))
            p1 = Vector((sx * 0.05, sy * 0.05, 0.825))
            add_cyl(bm3, p0, pm, 0.012, 0.011, 12, True, 0)
            add_cyl(bm3, pm, p1, 0.011, 0.010, 12, True, 0)
            add_box(bm3, (p1.x, p1.y, p1.z + 0.012), (0.022, 0.022, 0.018), 0.001, 1)  # 勾挂销头!
    finish_mesh(bm3, "YZ_Stand_03_BawangStruts", [mats["huali"], mats["tenon"]])

    # 04: 抱肩榫三弯外翻马蹄腿
    bm4 = bmesh.new()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pts = [
                Vector((sx * 0.22, sy * 0.22, 0.04)),
                Vector((sx * 0.20, sy * 0.20, 0.28)),
                Vector((sx * 0.235, sy * 0.235, 0.60)),
                Vector((sx * 0.22, sy * 0.22, 0.73)),
            ]
            for k in range(3):
                add_cyl(bm4, pts[k], pts[k + 1], 0.020 + k * 0.003, 0.022 + k * 0.003, 14, True, 0)
            # 抱肩榫 triangular mitered shoulder +马蹄 hoof foot
            add_box(bm4, (sx * 0.22, sy * 0.22, 0.745), (0.042, 0.042, 0.045), 0.002, 1)
            add_box(bm4, (sx * 0.23, sy * 0.23, 0.06), (0.044, 0.044, 0.042), 0.005, 0)
    finish_mesh(bm4, "YZ_Stand_04_CabrioleLegs", [mats["huali"], mats["tenon"]])

    # 05: 落地格肩托泥框与龟足 (z = 0..0.05)
    bm5 = bmesh.new()
    for s in (-0.225, 0.225):
        add_box(bm5, (0, s, 0.032), (0.49, 0.038, 0.026), 0.003, 0)
        add_box(bm5, (s, 0, 0.032), (0.038, 0.49, 0.026), 0.003, 0)
    for sx in (-0.225, 0.225):
        for sy in (-0.225, 0.225):
            add_box(bm5, (sx, sy, 0.010), (0.044, 0.044, 0.020), 0.003, 0)
    finish_mesh(bm5, "YZ_Stand_05_BaseStretcher", [mats["huali"]])
    export_glb("mortise_fangjiao_stand.glb")


if __name__ == "__main__":
    build_huizhou_skywell()
    build_siheyuan_chuihua()
    build_tang_dougong()
    build_moon_gate_wall()
    build_babu_bed()
    build_luban_lock()
    build_jiaoyi_chair()
    build_guantou_cabinet()
    build_fangjiao_stand()
    print("BATCH 1 (9 NEW EXPLODABLE ARCH & MORTISE MASTERPIECES) EXPORTED!")
