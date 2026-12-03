import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = "/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/frontend/public/models"
os.makedirs(OUT_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_homefile(use_empty=True)


def make_mat(name, color, metallic=0.0, roughness=0.40, coat=0.0, alpha=1.0, emission=None, em_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (color[0], color[1], color[2], alpha)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.06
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
        "huali": make_mat("M_Huanghuali", (0.43, 0.175, 0.08), roughness=0.25, coat=0.52),
        "zitan": make_mat("M_ZitanWood", (0.13, 0.065, 0.068), roughness=0.24, coat=0.58),
        "nanmu": make_mat("M_SongNanmu", (0.39, 0.24, 0.115), roughness=0.30, coat=0.36),
        "walnut": make_mat("M_Walnut", (0.18, 0.105, 0.068), roughness=0.34, coat=0.28),
        "oak_light": make_mat("M_NaturalOak", (0.66, 0.50, 0.31), roughness=0.38, coat=0.18),
        "rattan": make_mat("M_Rattan", (0.74, 0.59, 0.34), roughness=0.64),
        "brass": make_mat("M_Brass", (0.82, 0.62, 0.28), metallic=0.92, roughness=0.20),
        "baitong": make_mat("M_WhiteBrass", (0.83, 0.81, 0.76), metallic=0.90, roughness=0.20),
        "bronze_tree": make_mat("M_SanxingBronze", (0.19, 0.34, 0.27), metallic=0.80, roughness=0.32),
        "cloisonne": make_mat("M_CloisonneBlue", (0.11, 0.36, 0.58), roughness=0.18, coat=0.85),
        "cinnabar": make_mat("M_Cinnabar", (0.72, 0.13, 0.11), roughness=0.32, coat=0.30),
        "lacquer_black": make_mat("M_BlackLacquer", (0.05, 0.05, 0.055), roughness=0.18, coat=0.85),
        "warm_glow": make_mat("M_WarmGlow", (1.0, 0.80, 0.46), roughness=0.20, emission=(1.0, 0.74, 0.36), em_str=5.8),
        "silk_warm": make_mat("M_SilkShade", (0.95, 0.90, 0.80), roughness=0.55, alpha=0.92, emission=(0.98, 0.88, 0.68), em_str=0.8),
        "zisha_clay": make_mat("M_YixingZisha", (0.36, 0.19, 0.15), roughness=0.48),
        "orchid_green": make_mat("M_OrchidLeaf", (0.17, 0.42, 0.18), roughness=0.44),
        "stone_dark": make_mat("M_BlackSlate", (0.16, 0.18, 0.19), roughness=0.42, coat=0.25),
        "pebble_white": make_mat("M_WhitePebble", (0.84, 0.83, 0.80), roughness=0.85),
        "mineral_blue": make_mat("M_QianliBlue", (0.15, 0.38, 0.48), roughness=0.48),
        "mineral_green": make_mat("M_QianliGreen", (0.20, 0.52, 0.36), roughness=0.48),
        "xuan_gold": make_mat("M_GoldFleckXuan", (0.88, 0.76, 0.52), roughness=0.62),
        "linen_oat": make_mat("M_OatLinen", (0.88, 0.85, 0.79), roughness=0.88),
        "cushion_celadon": make_mat("M_CeladonPillow", (0.50, 0.65, 0.62), roughness=0.78),
        "ink_mid": make_mat("M_InkWashMid", (0.42, 0.46, 0.48), roughness=0.90),
        "ink_deep": make_mat("M_InkWashDeep", (0.22, 0.26, 0.29), roughness=0.90),
        "porcelain_white": make_mat("M_PorcelainWhite", (0.95, 0.96, 0.97), roughness=0.08, coat=0.95),
        "cobalt_blue": make_mat("M_QinghuaBlue", (0.10, 0.24, 0.58), roughness=0.10, coat=0.92),
    }


def add_box(bm, center, size, bevel=0.003, mat_idx=0, rot=None):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=size, verts=tmp.verts)
    if bevel > 0.0004:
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


def add_sphere(bm, center, rx, ry, rz, segs=18, mat_idx=0):
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=segs, v_segments=max(10, segs // 2), radius=1.0)
    bmesh.ops.scale(tmp, vec=(rx, ry, rz), verts=tmp.verts)
    bmesh.ops.translate(tmp, vec=center, verts=tmp.verts)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mat_idx
        nf.smooth = True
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
# 1. MING-QING MASTERPIECES (4 NEW)
# ---------------------------------------------------------------------------
def build_mingqing_furniture():
    # 1) ming_official_hat_chair.glb (明式黄花梨四出头官帽椅)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    sw, sd, sz = 0.58, 0.46, 0.48
    add_box(bm, (0, 0, sz), (sw, sd, 0.036), 0.004, 0)
    add_box(bm, (0, 0, sz + 0.003), (sw - 0.10, sd - 0.10, 0.030), 0.002, 1)
    # 4 legs + protruding top crest rail (搭脑四出头!) + S-curved armrests!
    for sx in (-0.26, 0.26):
        add_cyl(bm, (sx * 1.04, -0.21, 0.0), (sx, -0.19, 0.70), 0.017, 0.015, 14, True, 0)
        add_cyl(bm, (sx * 1.04, 0.21, 0.0), (sx, 0.19, 1.10), 0.018, 0.015, 14, True, 0)
        # Protruding curved armrest (扶手出头)
        add_cyl(bm, (sx * 1.08, -0.25, 0.69), (sx, 0.19, 0.71), 0.015, 0.015, 14, True, 0)
        add_cyl(bm, (sx, 0.0, sz), (sx, 0.01, 0.70), 0.010, 0.009, 12, True, 0)  # 联帮棍
    # Protruding winged official-hat top rail (搭脑两端微翘出头!)
    add_cyl(bm, (-0.34, 0.19, 1.11), (-0.15, 0.19, 1.09), 0.016, 0.018, 14, True, 0)
    add_cyl(bm, (-0.15, 0.19, 1.09), (0.15, 0.19, 1.09), 0.018, 0.018, 14, True, 0)
    add_cyl(bm, (0.15, 0.19, 1.09), (0.34, 0.19, 1.11), 0.018, 0.016, 14, True, 0)
    # S-curved back splat
    for k in range(14):
        t0, t1 = k / 14, (k + 1) / 14
        z0, z1 = sz + t0 * (1.09 - sz), sz + t1 * (1.09 - sz)
        yy = 0.19 - 0.028 * math.sin(t0 * math.pi)
        add_box(bm, (0, yy, (z0 + z1) * 0.5), (0.105, 0.013, (z1 - z0) + 0.004), 0.002, 0)
    # 步步高赶枨
    add_cyl(bm, (-0.27, -0.205, 0.10), (0.27, -0.205, 0.10), 0.012, 0.012, 12, True, 0)
    for sx in (-0.265, 0.265):
        add_cyl(bm, (sx, -0.20, 0.16), (sx, 0.20, 0.16), 0.011, 0.011, 12, True, 0)
    add_cyl(bm, (-0.265, 0.205, 0.22), (0.265, 0.205, 0.22), 0.011, 0.011, 12, True, 0)
    finish_mesh(bm, "YZ_Ming_OfficialHatChair", [mats["huali"], mats["rattan"]])
    export_glb("ming_official_hat_chair.glb")

    # 2) ming_drum_stool.glb (明清紫檀海棠开光坐鼓绣墩)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    prof = [(0.145, 0.0), (0.175, 0.08), (0.198, 0.24), (0.175, 0.40), (0.150, 0.48)]
    for k in range(len(prof) - 1):
        add_cyl(bm, (0, 0, prof[k][1]), (0, 0, prof[k + 1][1]), prof[k][0], prof[k + 1][0], 28, True, 0)
    # Brass boss drum-nails (鼓钉弦纹) at z=0.07 & z=0.41!
    for ring_z in (0.07, 0.41):
        for n in range(18):
            a = 2 * math.pi * n / 18
            add_sphere(bm, (0.176 * math.cos(a), 0.176 * math.sin(a), ring_z), 0.008, 0.008, 0.008, 10, 1)
    add_cyl(bm, (0, 0, 0.475), (0, 0, 0.485), 0.135, 0.135, 24, True, 2)
    finish_mesh(bm, "YZ_Ming_DrumStool", [mats["zitan"], mats["brass"], mats["rattan"]])
    export_glb("ming_drum_stool.glb")

    # 3) ming_painting_cabinet.glb (明式万字纹亮格藏书立柜)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    W, D, H = 0.96, 0.42, 1.88
    for sx in (-0.46, 0.46):
        for sy in (-0.19, 0.19):
            add_cyl(bm, (sx, sy, 0.0), (sx, sy, H), 0.022, 0.020, 16, True, 0)
    for sz in (0.14, 0.78, 1.32, H - 0.02):
        add_box(bm, (0, 0, sz), (W, D, 0.026), 0.003, 0)
    # Lower closed double cabinet doors + circular Baitong lockplate
    add_box(bm, (-0.225, -0.185, 0.46), (0.43, 0.022, 0.61), 0.003, 0)
    add_box(bm, (0.225, -0.185, 0.46), (0.43, 0.022, 0.61), 0.003, 0)
    add_box(bm, (0, 0.19, 0.46), (W - 0.04, 0.016, 0.61), 0.002, 0)
    for sx in (-0.46, 0.46):
        add_box(bm, (sx, 0, 0.46), (0.018, D - 0.04, 0.61), 0.002, 0)
    add_cyl(bm, (0, -0.20, 0.48), (0, -0.194, 0.48), 0.045, 0.045, 24, False, 1)
    # Upper open gallery railings + ancient books & scroll stacks!
    for sx in (-0.46, 0.46):
        add_box(bm, (sx, 0, 0.88), (0.016, D - 0.04, 0.16), 0.002, 0)
        add_box(bm, (sx, 0, 1.42), (0.016, D - 0.04, 0.16), 0.002, 0)
    for bk in range(5):
        add_box(bm, (-0.22, 0.02, 0.81 + bk * 0.028), (0.28, 0.20, 0.024), 0.002, 2)
    add_cyl(bm, (0.20, 0, 1.34), (0.20, 0, 1.56), 0.045, 0.072, 20, True, 3)
    finish_mesh(bm, "YZ_Ming_PaintingCabinet", [mats["huali"], mats["baitong"], mats["xuan_gold"], mats["cloisonne"]])
    export_glb("ming_painting_cabinet.glb")

    # 4) qing_zitan_throne_screen.glb (京作紫檀嵌掐丝珐琅三折座屏)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Heavy Zitan drum-pedestal shoes + Central tall panel + Two angled side wings!
    for sx in (-0.68, 0.0, 0.68):
        add_box(bm, (sx, 0, 0.06), (0.14, 0.36, 0.12), 0.008, 0)
    # Center grand panel (W=0.78, H=1.60)
    add_box(bm, (0, 0, 0.86), (0.78, 0.042, 1.44), 0.004, 0)
    add_box(bm, (0, 0, 0.94), (0.64, 0.052, 0.96), 0.003, 1)  # Cloisonne enamel painting heart!
    add_box(bm, (0, 0, 1.58), (0.86, 0.055, 0.10), 0.006, 2)  # Gilded cloud crest 毗卢帽!
    # Left & right slightly forward-angled wings
    for sx in (-1.0, 1.0):
        ang = math.radians(sx * -16)
        add_box(bm, (sx * 0.60, -0.06, 0.78), (0.44, 0.036, 1.28), 0.004, 0, rot=(0, 0, ang))
        add_box(bm, (sx * 0.60, -0.06, 0.85), (0.34, 0.046, 0.82), 0.003, 1, rot=(0, 0, ang))
    finish_mesh(bm, "YZ_Qing_ZitanScreen", [mats["zitan"], mats["cloisonne"], mats["brass"]])
    export_glb("qing_zitan_throne_screen.glb")


# ---------------------------------------------------------------------------
# 2. LANTERNS, BONSAI PLANTS & WALL-MOUNTED SCROLLS/PLAQUES (6 NEW)
# ---------------------------------------------------------------------------
def build_lamps_plants_wallart():
    # 1) lamp_palace_hex.glb (明清朱穗六角流苏羊角高架宫灯)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.03), (0.38, 0.38, 0.055), 0.006, 0)
    add_cyl(bm, (0, 0, 0.05), (0, 0.14, 1.72), 0.018, 0.014, 14, True, 0)
    add_box(bm, (0, -0.02, 1.70), (0.028, 0.36, 0.028), 0.003, 0)  # Cantilever arm
    # Hexagonal palace lantern suspended at (0, -0.14, 1.18..1.64)
    ly = -0.14
    add_cyl(bm, (0, ly, 1.56), (0, ly, 1.66), 0.21, 0.03, 6, False, 0)  # 6-sided eave cap
    add_cyl(bm, (0, ly, 1.24), (0, ly, 1.56), 0.13, 0.16, 6, False, 1)  # Warm glowing silk body
    add_cyl(bm, (0, ly, 1.18), (0, ly, 1.24), 0.05, 0.14, 6, False, 0)
    # 6 crimson silk tassels hanging from the 6 corners + central bottom tassel!
    for k in range(6):
        a = 2 * math.pi * k / 6
        tx, ty = 0.19 * math.cos(a), ly + 0.19 * math.sin(a)
        add_cyl(bm, (tx, ty, 1.42), (tx, ty, 1.56), 0.006, 0.004, 8, True, 2)
    add_cyl(bm, (0, ly, 0.98), (0, ly, 1.18), 0.012, 0.008, 10, True, 2)
    finish_mesh(bm, "YZ_Lamp_PalaceHex", [mats["zitan"], mats["warm_glow"], mats["cinnabar"]])
    export_glb("lamp_palace_hex.glb")

    # 2) lamp_suzhou_silk.glb (苏绣团扇竹影护眼案头台灯)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.022), (0.22, 0.14, 0.042), 0.006, 0)
    # Circular Suzhou silk fan frame at z=0.25, R=0.145
    for s in range(36):
        a0, a1 = 2 * math.pi * s / 36, 2 * math.pi * (s + 1) / 36
        add_cyl(bm, (0.145 * math.cos(a0), 0, 0.26 + 0.145 * math.sin(a0)),
                (0.145 * math.cos(a1), 0, 0.26 + 0.145 * math.sin(a1)), 0.010, 0.010, 10, True, 0)
    add_cyl(bm, (0, -0.008, 0.26), (0, 0.008, 0.26), 0.138, 0.138, 36, False, 1)
    add_cyl(bm, (0, 0, 0.04), (0, 0, 0.12), 0.012, 0.012, 12, True, 2)
    finish_mesh(bm, "YZ_Lamp_SuzhouSilk", [mats["huali"], mats["silk_warm"], mats["brass"]])
    export_glb("lamp_suzhou_silk.glb")

    # 3) plant_orchid_rock.glb (宜兴紫砂盆幽兰拳石案头清供)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.095), 0.105, 0.135, 6, False, 0)  # Hexagonal Yixing Zisha pot
    add_sphere(bm, (0.04, 0.01, 0.14), 0.048, 0.042, 0.065, 12, 2)  # Scholar rock
    # Graceful arching orchid blades!
    blades = [(-0.02, 0, 0.38, -0.14, 0.04), (-0.01, 0.02, 0.42, 0.12, 0.08),
              (-0.03, -0.02, 0.34, -0.10, -0.10), (0.01, -0.01, 0.36, 0.14, -0.06),
              (-0.02, 0.01, 0.30, -0.04, 0.14)]
    for bx, by, peak_z, tip_x, tip_y in blades:
        p0 = Vector((bx, by, 0.09))
        pm = Vector(((bx + tip_x) * 0.45, (by + tip_y) * 0.45, peak_z))
        p1 = Vector((tip_x, tip_y, peak_z - 0.10))
        add_cyl(bm, p0, pm, 0.007, 0.006, 6, True, 1)
        add_cyl(bm, pm, p1, 0.006, 0.002, 6, True, 1)
    finish_mesh(bm, "YZ_Plant_OrchidRock", [mats["zisha_clay"], mats["orchid_green"], mats["stone_dark"]])
    export_glb("plant_orchid_rock.glb")

    # 4) plant_bamboo_trough.glb (室内青石水钵菖蒲与潇湘竹景槽)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.09), (1.12, 0.34, 0.18), 0.006, 0)
    add_box(bm, (0, 0, 0.175), (1.04, 0.26, 0.02), 0.002, 1)
    add_cyl(bm, (0.32, 0, 0.18), (0.32, 0, 0.30), 0.09, 0.12, 24, True, 0)  # Stone water basin
    for bx, by, top_z in ((-0.36, 0.02, 1.82), (-0.22, -0.04, 1.65), (-0.08, 0.04, 1.76), (0.06, -0.02, 1.48)):
        add_cyl(bm, (bx, by, 0.18), (bx * 1.05, by, top_z), 0.018, 0.012, 10, True, 2)
        for lz in (0.85, 1.22, 1.55):
            if lz < top_z:
                add_box(bm, (bx, by, lz), (0.24, 0.08, 0.024), 0.004, 2, rot=(0.2, 0.3, 0.5))
    finish_mesh(bm, "YZ_Plant_BambooTrough", [mats["stone_dark"], mats["pebble_white"], mats["orchid_green"]])
    export_glb("plant_bamboo_trough.glb")

    # 5) wall_landscape_scroll.glb (北宋《千里江山图》青绿横披画卷 · Wall-mounted centered at 0,0,0 facing +Z!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Silk brocade backing (W=1.54, H=0.62, Y thickness=0.024)
    add_box(bm, (0, 0, 0), (1.54, 0.016, 0.62), 0.002, 0)
    add_box(bm, (0, -0.006, 0), (1.32, 0.010, 0.48), 0.001, 1)  # Golden silk canvas
    # Layered mineral blue & malachite green mountain peaks relief across the scroll!
    peaks = [(-0.42, -0.04, 0.34, 0.28, 2), (-0.12, -0.06, 0.42, 0.34, 3),
             (0.22, -0.05, 0.38, 0.30, 2), (0.46, -0.08, 0.28, 0.22, 3)]
    for px, pz, pw, ph, midx in peaks:
        add_box(bm, (px, -0.012, pz), (pw, 0.008, ph), 0.004, midx)
    # Left & Right Zitan scroll rollers
    for sx in (-0.78, 0.78):
        add_cyl(bm, (sx, -0.01, -0.34), (sx, -0.01, 0.34), 0.016, 0.016, 16, True, 4)
    finish_mesh(bm, "YZ_Wall_QianliScroll", [mats["cushion_celadon"], mats["xuan_gold"], mats["mineral_blue"], mats["mineral_green"], mats["zitan"]])
    export_glb("wall_landscape_scroll.glb")

    # 6) wall_calligraphy_plaque.glb (明代文徵明“室雅何须大”漆金匾联 · Centered at 0,0,0 facing +Z!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Upper Horizontal Black-Lacquer & Gold Plaque (匾额 at z = +0.44)
    add_box(bm, (0, 0, 0.44), (1.12, 0.036, 0.34), 0.004, 0)
    add_box(bm, (0, -0.016, 0.44), (1.02, 0.012, 0.25), 0.002, 1)
    for k in range(5):
        add_box(bm, (-0.34 + k * 0.17, -0.022, 0.44), (0.085, 0.008, 0.11), 0.002, 2)  # 5 gold characters relief
    # Flanking Vertical Couplet Scrolls (楹联对联 at x = ±0.62, z = -0.12)
    for sx in (-0.62, 0.62):
        add_box(bm, (sx, 0, -0.10), (0.20, 0.016, 1.06), 0.002, 2)
        add_box(bm, (sx, -0.010, -0.10), (0.15, 0.008, 0.88), 0.001, 3)  # Cinnabar/Gold paper
        add_cyl(bm, (sx - 0.12, -0.01, -0.64), (sx + 0.12, -0.01, -0.64), 0.014, 0.014, 14, True, 0)
    finish_mesh(bm, "YZ_Wall_PlaqueCouplet", [mats["lacquer_black"], mats["zitan"], mats["brass"], mats["cinnabar"]])
    export_glb("wall_calligraphy_plaque.glb")


# ---------------------------------------------------------------------------
# 3. CONTEMPORARY NEW-CHINESE & AI CULTURAL CRAFT INNOVATIONS (6 NEW)
# ---------------------------------------------------------------------------
def build_modern_and_aicrafts():
    # 1) modern_cloud_sofa.glb (当代“云岫”燕麦棉麻三人主沙发)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.12), (2.14, 0.88, 0.06), 0.008, 1)  # Walnut plinth frame
    for sx in (-0.96, 0.0, 0.96):
        for sy in (-0.36, 0.36):
            add_cyl(bm, (sx, sy, 0.0), (sx, sy, 0.10), 0.026, 0.030, 14, True, 1)
    # 3 plump cloud seat cushions + continuous low rounded backrest & bolsters!
    for cx in (-0.66, 0.0, 0.66):
        add_box(bm, (cx, -0.04, 0.27), (0.65, 0.78, 0.24), 0.055, 0)
    add_box(bm, (0, 0.34, 0.52), (2.12, 0.20, 0.44), 0.065, 0)
    for sx in (-0.98, 0.98):
        add_box(bm, (sx, -0.02, 0.44), (0.18, 0.84, 0.34), 0.055, 0)
    # Oriental celadon & cinnabar accent throw pillows!
    add_box(bm, (-0.72, 0.16, 0.48), (0.34, 0.12, 0.32), 0.04, 2, rot=(0.2, 0, 0.25))
    add_box(bm, (0.74, 0.16, 0.46), (0.30, 0.12, 0.28), 0.04, 3, rot=(0.2, 0, -0.22))
    finish_mesh(bm, "YZ_Modern_CloudSofa", [mats["linen_oat"], mats["walnut"], mats["cushion_celadon"], mats["cinnabar"]])
    export_glb("modern_cloud_sofa.glb")

    # 2) modern_tea_island.glb (当代青石岩板配黑胡桃整木功夫茶桌)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.72), (1.82, 0.78, 0.052), 0.008, 0)  # Live-edge walnut slab
    add_box(bm, (0.22, 0, 0.742), (0.68, 0.36, 0.018), 0.004, 1)  # Sunken black-slate drainage tea tray!
    for sx in (-0.68, 0.68):
        add_box(bm, (sx, 0, 0.35), (0.08, 0.56, 0.70), 0.006, 1)  # Architectural slate slab legs
    # Cast-iron teapot + 4 celadon teacups on top!
    add_sphere(bm, (0.08, 0, 0.80), 0.065, 0.065, 0.052, 18, 1)
    for k in range(4):
        add_cyl(bm, (0.28 + k * 0.075, -0.05, 0.752), (0.28 + k * 0.075, -0.05, 0.785), 0.018, 0.024, 16, True, 2)
    finish_mesh(bm, "YZ_Modern_TeaIsland", [mats["walnut"], mats["stone_dark"], mats["cushion_celadon"]])
    export_glb("modern_tea_island.glb")

    # 3) modern_floor_rug_ink.glb (水墨远山渐变羊毛编织大圆毯)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.010), 1.10, 1.10, 64, False, 0)
    add_cyl(bm, (-0.12, 0.08, 0.003), (-0.12, 0.08, 0.013), 0.72, 0.72, 48, False, 1)
    add_cyl(bm, (0.18, -0.14, 0.005), (0.18, -0.14, 0.015), 0.42, 0.42, 40, False, 2)
    finish_mesh(bm, "YZ_Modern_InkRug", [mats["linen_oat"], mats["ink_mid"], mats["ink_deep"]])
    export_glb("modern_floor_rug_ink.glb")

    # 4) ai_sanxingdui_lamp.glb (AI文创·三星堆青铜神树分形氛围灯!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Sacred 3-legged bronze mountain base + tall central trunk + 3 tiers of 3 curved branches holding glowing Sun-Orb bulbs!
    for k in range(3):
        a = 2 * math.pi * k / 3
        add_cyl(bm, (0.18 * math.cos(a), 0.18 * math.sin(a), 0.0), (0, 0, 0.18), 0.032, 0.045, 14, True, 0)
    add_cyl(bm, (0, 0, 0.14), (0, 0, 1.32), 0.022, 0.012, 16, True, 0)
    for tier, tz in enumerate((0.52, 0.86, 1.18)):
        rad = 0.22 - tier * 0.03
        for b in range(3):
            ang = 2 * math.pi * b / 3 + tier * 0.55
            ca, sa = math.cos(ang), math.sin(ang)
            p0 = Vector((0, 0, tz))
            pm = Vector((rad * 0.65 * ca, rad * 0.65 * sa, tz + 0.09))
            p1 = Vector((rad * ca, rad * sa, tz + 0.04))
            add_cyl(bm, p0, pm, 0.009, 0.007, 10, True, 0)
            add_cyl(bm, pm, p1, 0.007, 0.006, 10, True, 1)
            # Glowing Golden Sun-Bird Orb!
            add_sphere(bm, p1 + Vector((0, 0, 0.032)), 0.032, 0.032, 0.032, 16, 2)
    add_sphere(bm, (0, 0, 1.36), 0.042, 0.042, 0.042, 18, 2)
    finish_mesh(bm, "YZ_AI_SanxingduiLamp", [mats["bronze_tree"], mats["brass"], mats["warm_glow"]])
    export_glb("ai_sanxingdui_lamp.glb")

    # 5) ai_bluewhite_speaker.glb (AI文创·元青花缠枝莲陶瓷声学音箱)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.03), 0.11, 0.10, 28, True, 2)  # Walnut base
    prof = [(0.095, 0.03, 0), (0.145, 0.14, 1), (0.152, 0.24, 0), (0.115, 0.34, 1), (0.088, 0.39, 0)]
    for k in range(len(prof) - 1):
        add_cyl(bm, (0, 0, prof[k][1]), (0, 0, prof[k + 1][1]), prof[k][0], prof[k + 1][0], 32, True, prof[k][2])
    # Top omnidirectional brass acoustic dispersion cone & warm halo ring!
    add_cyl(bm, (0, 0, 0.385), (0, 0, 0.405), 0.085, 0.085, 32, True, 3)
    add_cyl(bm, (0, 0, 0.425), (0, 0, 0.395), 0.082, 0.015, 32, True, 4)
    finish_mesh(bm, "YZ_AI_BlueWhiteSpeaker", [mats["porcelain_white"], mats["cobalt_blue"], mats["walnut"], mats["warm_glow"], mats["brass"]])
    export_glb("ai_bluewhite_speaker.glb")

    # 6) ai_mortise_cat_tree.glb (AI文创·鲁班斗拱榫卯原木猫爬架!!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Cross-mortised heavy oak base + cozy lower cube cat house + sisal scratching column + 3 cantilevered Dougong cat perches!
    add_box(bm, (0, 0, 0.03), (0.72, 0.64, 0.06), 0.008, 0)
    # Lower mortised wooden cat condo box with round moon-door entrance!
    add_box(bm, (-0.14, 0.04, 0.24), (0.38, 0.38, 0.36), 0.008, 0)
    add_cyl(bm, (-0.14, -0.155, 0.24), (-0.14, -0.145, 0.24), 0.11, 0.11, 24, False, 3)
    # Central sisal-wrapped scratching trunk!
    add_cyl(bm, (0.08, 0, 0.06), (0.08, 0, 1.44), 0.055, 0.052, 24, True, 1)
    # 3 Song-style Dougong bracket arms cantilevering outward at 120 deg intervals holding cushioned perches!
    perches = [(0.68, 0.0, 0.24), (1.06, 2.1, 0.24), (1.44, 4.2, 0.26)]
    for pz, ang, pr in perches:
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = 0.08 + 0.22 * ca, 0.22 * sa
        # Stepped Dougong bracket corbel under each cat perch!
        add_box(bm, (0.08 + 0.10 * ca, 0.10 * sa, pz - 0.08), (0.24, 0.08, 0.055), 0.004, 2, rot=(0, 0, ang))
        add_box(bm, (px, py, pz - 0.03), (0.34, 0.09, 0.052), 0.004, 0, rot=(0, 0, ang))
        # Circular cushioned perch / bowl!
        add_cyl(bm, (px, py, pz), (px, py, pz + 0.035), pr, pr * 1.04, 28, True, 0)
        add_cyl(bm, (px, py, pz + 0.035), (px, py, pz + 0.06), pr * 0.88, pr * 0.86, 28, True, 3)
    # Dangling toy pom-pom ball!
    add_cyl(bm, (0.28, -0.12, 1.24), (0.28, -0.12, 1.44), 0.003, 0.003, 6, False, 1)
    add_sphere(bm, (0.28, -0.12, 1.22), 0.026, 0.026, 0.026, 14, 2)
    finish_mesh(bm, "YZ_AI_MortiseCatTree", [mats["oak_light"], mats["rattan"], mats["cinnabar"], mats["linen_oat"]])
    export_glb("ai_mortise_cat_tree.glb")


if __name__ == "__main__":
    build_mingqing_furniture()
    build_lamps_plants_wallart()
    build_modern_and_aicrafts()
    print("BATCH 3 (16 NEW MING-QING, LAMPS/SCROLLS & AI CRAFTS) EXPORTED!")
