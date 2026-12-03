import math
import os
import random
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
        "obsidian": make_mat("M_Obsidian", (0.025, 0.03, 0.038), metallic=0.15, roughness=0.18, coat=0.7),
        "pool": make_mat("M_MirrorPool", (0.018, 0.048, 0.054), metallic=0.05, roughness=0.04, coat=0.92),
        "brass": make_mat("M_Brass", (0.78, 0.58, 0.27), metallic=0.92, roughness=0.25),
        "gold": make_mat("M_BrightGold", (0.94, 0.75, 0.38), metallic=0.96, roughness=0.14),
        "bronze": make_mat("M_PatinaBronze", (0.15, 0.22, 0.19), metallic=0.76, roughness=0.38),
        "cinnabar": make_mat("M_Cinnabar", (0.68, 0.13, 0.11), roughness=0.34, coat=0.3),
        "nanmu": make_mat("M_SongNanmu", (0.39, 0.24, 0.115), roughness=0.30, coat=0.36),
        "burl": make_mat("M_NanmuBurl", (0.46, 0.29, 0.14), roughness=0.26, coat=0.44),
        "tenon": make_mat("M_TenonRaw", (0.66, 0.47, 0.25), roughness=0.50),
        "huali": make_mat("M_Huanghuali", (0.43, 0.175, 0.08), roughness=0.25, coat=0.50),
        "walnut": make_mat("M_Walnut", (0.18, 0.105, 0.068), roughness=0.36, coat=0.24),
        "rattan": make_mat("M_Rattan", (0.72, 0.57, 0.32), roughness=0.60),
        "celadon": make_mat("M_RuCeladon", (0.56, 0.72, 0.69), roughness=0.12, coat=0.88),
        "silk": make_mat("M_XuanSilk", (0.92, 0.88, 0.80), roughness=0.68, alpha=0.90),
        "cyan_silk": make_mat("M_CyanSilk", (0.42, 0.55, 0.53), roughness=0.55),
        "linen": make_mat("M_Linen", (0.87, 0.84, 0.78), roughness=0.86),
        "stone": make_mat("M_Bluestone", (0.32, 0.35, 0.36), roughness=0.72),
        "tile_dark": make_mat("M_DaiwaTile", (0.14, 0.16, 0.18), roughness=0.48, coat=0.15),
        "bamboo_weave": make_mat("M_BambooWeave", (0.77, 0.59, 0.33), roughness=0.50),
        "warm_glow": make_mat("M_WarmGlow", (1.0, 0.80, 0.46), roughness=0.2, emission=(1.0, 0.72, 0.35), em_str=5.5),
        "pine_green": make_mat("M_PineFoliage", (0.16, 0.33, 0.16), roughness=0.62),
        "white_pot": make_mat("M_WhitePot", (0.88, 0.86, 0.82), roughness=0.32, coat=0.4),
        "lacquer_black": make_mat("M_HanLacquer", (0.06, 0.05, 0.05), roughness=0.22, coat=0.75),
    }


def add_box(bm, center, size, bevel=0.004, mat_idx=0, rot_euler=None):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=size, verts=tmp.verts)
    if bevel > 0.0005:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=2, profile=0.5, affect='EDGES')
    if rot_euler:
        bmesh.ops.rotate(tmp, matrix=Euler(rot_euler).to_matrix(), verts=tmp.verts)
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


def export_current_scene_glb(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        use_active_scene=True,
        export_yup=True,
        export_apply=False,
        export_materials='EXPORT',
    )
    kb = os.path.getsize(path) / 1024.0
    print(f"Exported {filename} ({kb:.1f} KB)")


# 1. Plinth: 24 Solar Terms Sundial Plinth (unit R=3.8m, scalable dynamically)
def export_plinth():
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, -0.34), (0, 0, -0.16), 3.92, 3.84, segs=96, mat_idx=0)
    add_cyl(bm, (0, 0, -0.16), (0, 0, -0.01), 3.80, 3.74, segs=96, mat_idx=0)
    add_cyl(bm, (0, 0, -0.04), (0, 0, -0.012), 3.46, 3.46, segs=96, smooth=False, mat_idx=1)
    finish_mesh(bm, "YZ_Plinth_Base", [mats["obsidian"], mats["pool"]])

    bm_r = bmesh.new()
    segs = 120
    ri, ro, z0, z1 = 3.46, 3.73, -0.02, 0.032
    rv = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        rv.append((bm_r.verts.new((ri * ca, ri * sa, z0)), bm_r.verts.new((ro * ca, ro * sa, z0)),
                   bm_r.verts.new((ro * ca, ro * sa, z1)), bm_r.verts.new((ri * ca, ri * sa, z1))))
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1, a2, a3 = rv[i]
        b0, b1, b2, b3 = rv[j]
        for q, sm in (((a3, a2, b2, b3), False), ((a1, b1, b2, a2), True), ((b0, a0, a3, b3), True)):
            f = bm_r.faces.new(q)
            f.material_index = 0
            f.smooth = sm
    for k in range(72):
        ang = 2 * math.pi * k / 72
        term = (k % 3 == 0)
        card = (k % 18 == 0)
        ln = 0.20 if card else (0.14 if term else 0.07)
        wd = 0.030 if card else (0.016 if term else 0.008)
        ht = 0.020 if card else (0.012 if term else 0.006)
        rc = 3.49 + ln * 0.5
        add_box(bm_r, (rc * math.cos(ang), rc * math.sin(ang), z1 + ht * 0.45), (ln, wd, ht), bevel=0.001, mat_idx=1 if term else 0, rot_euler=(0, 0, ang))
    finish_mesh(bm_r, "YZ_Compass_OuterRing", [mats["brass"], mats["gold"]])

    bm_p = bmesh.new()
    sp = 96
    pri, pro, pz0, pz1 = 3.31, 3.44, -0.01, 0.042
    pv = []
    for i in range(sp):
        a = 2 * math.pi * i / sp
        ca, sa = math.cos(a), math.sin(a)
        pv.append((bm_p.verts.new((pri * ca, pri * sa, pz0)), bm_p.verts.new((pro * ca, pro * sa, pz0)),
                   bm_p.verts.new((pro * ca, pro * sa, pz1)), bm_p.verts.new((pri * ca, pri * sa, pz1))))
    for i in range(sp):
        j = (i + 1) % sp
        a0, a1, a2, a3 = pv[i]
        b0, b1, b2, b3 = pv[j]
        for q, sm in (((a3, a2, b2, b3), False), ((a1, b1, b2, a2), True), ((b0, a0, a3, b3), True)):
            f = bm_p.faces.new(q)
            f.material_index = 0
            f.smooth = sm
    for h in range(12):
        ang = 2 * math.pi * h / 12
        ln = 0.24 if h == 0 else 0.08
        wd = 0.044 if h == 0 else 0.020
        add_box(bm_p, (3.375 * math.cos(ang), 3.375 * math.sin(ang), pz1 + 0.012), (ln, wd, 0.022 if h == 0 else 0.012), bevel=0.002, mat_idx=1 if h == 0 else 2, rot_euler=(0, 0, ang))
    finish_mesh(bm_p, "YZ_Compass_PointerRing", [mats["bronze"], mats["cinnabar"], mats["gold"]])
    export_current_scene_glb("plinth_24_solar_terms.glb")


# 2. Mortise Song Table (5 sub-meshes centered at 0,0,0)
def export_song_table():
    reset_scene()
    mats = init_mats()
    W, D, H = 1.72, 0.72, 0.80
    fw, tz = 0.085, H - 0.021

    bm1 = bmesh.new()
    add_box(bm1, (0, -D * 0.5 + fw * 0.5, tz), (W, fw, 0.042), 0.004, 0)
    add_box(bm1, (0, D * 0.5 - fw * 0.5, tz), (W, fw, 0.042), 0.004, 0)
    add_box(bm1, (-W * 0.5 + fw * 0.5, 0, tz), (fw, D - fw * 2, 0.042), 0.003, 0)
    add_box(bm1, (W * 0.5 - fw * 0.5, 0, tz), (fw, D - fw * 2, 0.042), 0.003, 0)
    add_box(bm1, (0, 0, tz + 0.001), (W - fw * 2 + 0.004, D - fw * 2 + 0.004, 0.036), 0.002, 1)
    finish_mesh(bm1, "YZ_SongTable_01_TopPanel", [mats["nanmu"], mats["burl"]])

    bm2 = bmesh.new()
    for bx in (-0.48, 0.0, 0.48):
        add_box(bm2, (bx, 0, H - 0.062), (0.052, D - 0.14, 0.032), 0.002, 0)
        add_box(bm2, (bx, 0, H - 0.046), (0.036, D - 0.09, 0.016), 0.001, 1)
    finish_mesh(bm2, "YZ_SongTable_02_SupportBars", [mats["nanmu"], mats["tenon"]])

    bm3 = bmesh.new()
    for sy in (-0.255, 0.255):
        add_box(bm3, (0, sy, 0.722), (1.54, 0.020, 0.068), 0.002, 0)
        for sx in (-1.0, 1.0):
            add_box(bm3, (sx * 0.61, sy, 0.665), (0.19, 0.020, 0.058), 0.004, 0)
            add_box(bm3, (sx * 0.72, sy, 0.705), (0.085, 0.018, 0.092), 0.001, 1)
    finish_mesh(bm3, "YZ_SongTable_03_ApronSpandrels", [mats["nanmu"], mats["tenon"]])

    bm4 = bmesh.new()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_cyl(bm4, (sx * 0.748, sy * 0.272, 0.0), (sx * 0.72, sy * 0.255, 0.64), 0.029, 0.032, 18, True, 0)
            for cs in (-1.0, 1.0):
                cy = sy * 0.255 + cs * 0.021
                add_box(bm4, (sx * 0.72, cy, 0.700), (0.058, 0.018, 0.125), 0.002, 0)
                add_box(bm4, (sx * 0.72, cy, 0.782), (0.034, 0.014, 0.042), 0.001, 1)
    finish_mesh(bm4, "YZ_SongTable_04_SplitTopLegs", [mats["nanmu"], mats["tenon"]])

    bm5 = bmesh.new()
    for sx in (-1.0, 1.0):
        lx = sx * 0.736
        for sz in (0.24, 0.38):
            add_box(bm5, (lx, 0, sz), (0.026, 0.49, 0.030), 0.003, 0)
            for es in (-1.0, 1.0):
                add_box(bm5, (lx, es * 0.262, sz), (0.016, 0.044, 0.018), 0.001, 1)
        add_box(bm5, (lx, 0, 0.31), (0.022, 0.042, 0.115), 0.002, 0)
    finish_mesh(bm5, "YZ_SongTable_05_SideStretchers", [mats["nanmu"], mats["tenon"]])
    export_current_scene_glb("mortise_song_table.glb")


# 3. Mortise Ming Quanyi Horseshoe Chair (5 sub-meshes centered at 0,0,0 facing -Y -> +Z in Three.js)
def export_ming_chair():
    reset_scene()
    mats = init_mats()
    sw, sd, sz = 0.58, 0.46, 0.46

    bm1 = bmesh.new()
    n_pts = 40
    pts = []
    for i in range(n_pts + 1):
        u = (i / n_pts) * 2.0 - 1.0
        ang = u * math.radians(118.0)
        rx = 0.305 + 0.035 * (abs(u) ** 2.2)
        px, py = rx * math.sin(ang), 0.235 * math.cos(ang)
        pz = 0.955 - 0.270 * (abs(u) ** 1.55)
        if abs(u) > 0.88:
            fl = (abs(u) - 0.88) / 0.12
            px += math.copysign(0.038 * (fl ** 1.4), u)
            py -= 0.035 * fl
        pts.append(Vector((px, py, pz)))
    for i in range(n_pts):
        um = ((i + 0.5) / n_pts) * 2.0 - 1.0
        jt = any(abs(abs(um) - jp) < 0.03 for jp in (0.38, 0.74))
        add_cyl(bm1, pts[i], pts[i + 1], 0.0185, 0.0185, 14, True, 1 if jt else 0)
    finish_mesh(bm1, "YZ_MingChair_01_CrestRing", [mats["huali"], mats["tenon"]])

    bm2 = bmesh.new()
    for k in range(16):
        t0, t1 = k / 16, (k + 1) / 16
        z0 = sz + 0.01 + t0 * (0.94 - sz)
        z1 = sz + 0.01 + t1 * (0.94 - sz)
        y0 = 0.215 - 0.030 * math.sin(t0 * math.pi * 1.15) + 0.02 * (t0 ** 2)
        y1 = 0.215 - 0.030 * math.sin(t1 * math.pi * 1.15) + 0.02 * (t1 ** 2)
        add_box(bm2, (0, (y0 + y1) * 0.5, (z0 + z1) * 0.5), (0.104, 0.014, (z1 - z0) + 0.004), 0.002, 0)
    add_box(bm2, (0, 0.20, 0.77), (0.058, 0.018, 0.068), 0.006, 2)
    add_box(bm2, (0, 0.215, sz - 0.008), (0.05, 0.01, 0.03), 0.001, 1)
    add_box(bm2, (0, 0.232, 0.948), (0.048, 0.01, 0.026), 0.001, 1)
    finish_mesh(bm2, "YZ_MingChair_02_SBackSplat", [mats["huali"], mats["tenon"], mats["brass"]])

    bm3 = bmesh.new()
    for sx in (-1.0, 1.0):
        add_cyl(bm3, (sx * 0.235, 0.175, sz), (sx * 0.252, 0.182, 0.865), 0.016, 0.015, 14, True, 0)
        add_box(bm3, (sx * 0.252, 0.182, 0.880), (0.016, 0.016, 0.026), 0.001, 1)
        add_cyl(bm3, (sx * 0.265, -0.185, sz), (sx * 0.305, -0.140, 0.692), 0.015, 0.014, 14, True, 0)
        add_box(bm3, (sx * 0.305, -0.140, 0.706), (0.014, 0.014, 0.022), 0.001, 1)
        add_cyl(bm3, (sx * 0.275, 0.01, sz), (sx * 0.298, 0.02, 0.782), 0.011, 0.0095, 12, True, 0)
    finish_mesh(bm3, "YZ_MingChair_03_PostsAndSpindles", [mats["huali"], mats["tenon"]])

    bm4 = bmesh.new()
    fw = 0.056
    add_box(bm4, (0, -sd * 0.5 + fw * 0.5, sz), (sw, fw, 0.036), 0.003, 0)
    add_box(bm4, (0, sd * 0.5 - fw * 0.5, sz), (sw, fw, 0.036), 0.003, 0)
    add_box(bm4, (-sw * 0.5 + fw * 0.5, 0, sz), (fw, sd - fw * 2, 0.036), 0.003, 0)
    add_box(bm4, (sw * 0.5 - fw * 0.5, 0, sz), (fw, sd - fw * 2, 0.036), 0.003, 0)
    add_box(bm4, (0, 0, sz + 0.002), (sw - fw * 2 + 0.004, sd - fw * 2 + 0.004, 0.028), 0.002, 1)
    finish_mesh(bm4, "YZ_MingChair_04_MiteredSeat", [mats["huali"], mats["rattan"]])

    bm5 = bmesh.new()
    for (tx, ty), (bx, by) in (((-0.265, -0.195), (-0.278, -0.206)), ((0.265, -0.195), (0.278, -0.206)),
                               ((-0.240, 0.180), (-0.252, 0.192)), ((0.240, 0.180), (0.252, 0.192))):
        add_cyl(bm5, (bx, by, 0.0), (tx, ty, sz - 0.018), 0.0165, 0.018, 14, True, 0)
        add_box(bm5, (tx, ty, sz - 0.004), (0.018, 0.018, 0.026), 0.001, 1)
    add_box(bm5, (0, -0.195, sz - 0.042), (0.51, 0.014, 0.042), 0.002, 0)
    add_cyl(bm5, (-0.274, -0.203, 0.095), (0.274, -0.203, 0.095), 0.012, 0.012, 12, True, 0)
    add_box(bm5, (0, -0.203, 0.068), (0.46, 0.012, 0.030), 0.002, 0)
    for sx in (-1.0, 1.0):
        add_cyl(bm5, (sx * 0.270, -0.198, 0.155), (sx * 0.246, 0.186, 0.155), 0.0115, 0.0115, 12, True, 0)
    add_cyl(bm5, (-0.248, 0.188, 0.215), (0.248, 0.188, 0.215), 0.0115, 0.0115, 12, True, 0)
    finish_mesh(bm5, "YZ_MingChair_05_ApronAndStretchers", [mats["huali"], mats["tenon"]])
    export_current_scene_glb("mortise_ming_chair.glb")


# 4. Jiangnan Pavilion 4-Layer Architectural Section (江南歇山亭榭四层剖面)
def export_pavilion_section():
    reset_scene()
    mats = init_mats()

    # Layer 1: 青石须弥台基与覆盆柱础 (z = 0..0.34)
    bm1 = bmesh.new()
    add_box(bm1, (0, 0, 0.09), (2.36, 2.36, 0.18), 0.008, 0)
    add_box(bm1, (0, 0, 0.24), (2.10, 2.10, 0.14), 0.006, 0)
    for sx in (-0.82, 0.82):
        for sy in (-0.82, 0.82):
            add_cyl(bm1, (sx, sy, 0.31), (sx, sy, 0.37), 0.105, 0.075, 20, True, 0)
    # Front stone steps
    for st in range(3):
        add_box(bm1, (0, -1.24 - st * 0.14, 0.05 + (2 - st) * 0.08), (0.86, 0.18, 0.09), 0.004, 0)
    finish_mesh(bm1, "YZ_Pav_01_Plinth", [mats["stone"]])

    # Layer 2: 四檐柱与吴王靠美人靠坐槛 (z = 0.37..1.72)
    bm2 = bmesh.new()
    for sx in (-0.82, 0.82):
        for sy in (-0.82, 0.82):
            add_cyl(bm2, (sx, sy, 0.37), (sx * 0.985, sy * 0.985, 1.72), 0.058, 0.052, 20, True, 0)
    # Meirenkao curved backrest benches on Left, Right, Back sides
    for side in ("left", "right", "back"):
        if side == "back":
            add_box(bm2, (0, 0.82, 0.62), (1.56, 0.22, 0.042), 0.004, 1)
            add_box(bm2, (0, 0.92, 0.86), (1.56, 0.036, 0.065), 0.004, 0)
            for k in range(7):
                bx = -0.66 + k * 0.22
                add_cyl(bm2, (bx, 0.84, 0.64), (bx, 0.92, 0.85), 0.012, 0.012, 10, True, 1)
        else:
            sgn = -1.0 if side == "left" else 1.0
            add_box(bm2, (sgn * 0.82, 0, 0.62), (0.22, 1.56, 0.042), 0.004, 1)
            add_box(bm2, (sgn * 0.92, 0, 0.86), (0.036, 1.56, 0.065), 0.004, 0)
            for k in range(7):
                by = -0.66 + k * 0.22
                add_cyl(bm2, (sgn * 0.84, by, 0.64), (sgn * 0.92, by, 0.85), 0.012, 0.012, 10, True, 1)
    finish_mesh(bm2, "YZ_Pav_02_Columns", [mats["walnut"], mats["nanmu"]])

    # Layer 3: 宋制铺作斗拱与额枋梁架层 (z = 1.72..2.12)
    bm3 = bmesh.new()
    # Perimeter阑额 & 普拍枋
    for sy in (-0.81, 0.81):
        add_box(bm3, (0, sy, 1.74), (1.76, 0.075, 0.095), 0.003, 0)
        add_box(bm3, (0, sy, 1.81), (1.82, 0.11, 0.042), 0.003, 0)
    for sx in (-0.81, 0.81):
        add_box(bm3, (sx, 0, 1.74), (0.075, 1.76, 0.095), 0.003, 0)
        add_box(bm3, (sx, 0, 1.81), (0.11, 1.82, 0.042), 0.003, 0)
    # 8 Dougong bracket clusters (4 corners + 4 mid-span补间铺作)
    dg_locs = [(-0.81, -0.81), (0.81, -0.81), (-0.81, 0.81), (0.81, 0.81),
               (0, -0.81), (0, 0.81), (-0.81, 0), (0.81, 0)]
    for dx, dy in dg_locs:
        add_box(bm3, (dx, dy, 1.86), (0.15, 0.15, 0.065), 0.003, 1)  # 栌斗
        add_box(bm3, (dx, dy, 1.93), (0.34, 0.07, 0.055), 0.002, 0)   # 华拱 X
        add_box(bm3, (dx, dy, 1.93), (0.07, 0.34, 0.055), 0.002, 0)   # 华拱 Y
        add_box(bm3, (dx, dy, 2.00), (0.46, 0.065, 0.052), 0.002, 1)  # 耍头/令拱
        add_box(bm3, (dx, dy, 2.00), (0.065, 0.46, 0.052), 0.002, 1)
    # Eave purlin ring (撩檐槫)
    for sy in (-0.98, 0.98):
        add_box(bm3, (0, sy, 2.06), (2.06, 0.07, 0.07), 0.003, 0)
    for sx in (-0.98, 0.98):
        add_box(bm3, (sx, 0, 2.06), (0.07, 2.06, 0.07), 0.003, 0)
    finish_mesh(bm3, "YZ_Pav_03_Dougong", [mats["nanmu"], mats["tenon"]])

    # Layer 4: 黛瓦举折四角攒尖/歇山飞檐屋顶层 (z = 2.08..2.92)
    bm4 = bmesh.new()
    tiers = 8
    for t in range(tiers):
        f0, f1 = t / tiers, (t + 1) / tiers
        # Concave 举折 curve + upturned corner flare
        r0 = 1.38 * (1.0 - f0 * 0.94)
        r1 = 1.38 * (1.0 - f1 * 0.94)
        z0 = 2.06 + 0.78 * (f0 ** 1.38)
        z1 = 2.06 + 0.78 * (f1 ** 1.38)
        add_cyl(bm4, (0, 0, z0), (0, 0, z1), r0 * 1.25, max(0.03, r1 * 1.25), segs=4, smooth=False, mat_idx=0)
    # Upturned flying corner eaves (戗脊飞檐翘角)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_cyl(bm4, (sx * 0.85, sy * 0.85, 2.15), (sx * 1.36, sy * 1.36, 2.26), 0.038, 0.015, 8, True, 1)
    # Brass roof finial宝顶
    add_cyl(bm4, (0, 0, 2.82), (0, 0, 2.98), 0.065, 0.012, 16, True, 1)
    finish_mesh(bm4, "YZ_Pav_04_Roof", [mats["tile_dark"], mats["brass"]])
    export_current_scene_glb("arch_pavilion_section.glb")


# 5. Three Interchangeable Windows (Width along X, Height along Z, Thickness along Y -> faces +Z in Three.js!)
def clip_poly(poly, nx, ny, d):
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        da, db = nx * a[0] + ny * a[1] - d, nx * b[0] + ny * b[1] - d
        if da <= 1e-9:
            out.append(a)
            if db > 1e-9:
                t = da / (da - db)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        elif db <= 1e-9:
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    cl = []
    for p in out:
        if not cl or math.hypot(p[0] - cl[-1][0], p[1] - cl[-1][1]) > 1e-5:
            cl.append(p)
    if len(cl) > 1 and math.hypot(cl[0][0] - cl[-1][0], cl[0][1] - cl[-1][1]) <= 1e-5:
        cl.pop()
    return cl


def poly_centroid(poly):
    if len(poly) < 3:
        return 0.0, (0.0, 0.0)
    a2, cx, cy = 0.0, 0.0, 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        cr = x0 * y1 - x1 * y0
        a2 += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    if abs(a2) < 1e-9:
        return 0.0, poly[0]
    return 0.5 * abs(a2), (cx / (3 * a2), cy / (3 * a2))


def export_windows():
    hu, hv = 0.96, 0.78
    iu, iv = hu - 0.035, hv - 0.035

    # A. win_icecrack.glb (X=width, Z=height, Y=thickness)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    for pos, sz in (((0, 0, -hv + 0.02), (hu * 2, 0.046, 0.04)), ((0, 0, hv - 0.02), (hu * 2, 0.046, 0.04)),
                    ((-hu + 0.02, 0, 0), (0.04, 0.046, hv * 2)), ((hu - 0.02, 0, 0), (0.04, 0.046, hv * 2))):
        add_box(bm, pos, sz, 0.002, 0)
    rng = random.Random(2026)
    seeds = []
    for r in range(6):
        for c in range(7):
            su = max(-iu + 0.08, min(iu - 0.08, -iu + (c + 0.5 + rng.uniform(-0.32, 0.32)) * (2 * iu / 7)))
            sv = max(-iv + 0.08, min(iv - 0.08, -iv + (r + 0.5 + rng.uniform(-0.32, 0.32)) * (2 * iv / 6)))
            seeds.append((su, sv))
    rect = [(-iu, -iv), (iu, -iv), (iu, iv), (-iu, iv)]
    for idx, (su, sv) in enumerate(seeds):
        cell = list(rect)
        for jdx, (qu, qv) in enumerate(seeds):
            if idx == jdx:
                continue
            nx, ny = qu - su, qv - sv
            ln = math.hypot(nx, ny)
            if ln > 1e-6:
                nx /= ln
                ny /= ln
                cell = clip_poly(cell, nx, ny, nx * 0.5 * (su + qu) + ny * 0.5 * (sv + qv))
        if len(cell) < 3:
            continue
        # Muntin bars along cell edges (clean beveled 3D wood strips!)
        for k in range(len(cell)):
            u0, v0 = cell[k]
            u1, v1 = cell[(k + 1) % len(cell)]
            if idx < len(seeds):
                # Draw half-width or deduplicated bar along edge
                add_cyl(bm, (u0, 0, v0), (u1, 0, v1), 0.012, 0.012, 6, False, 0)
    finish_mesh(bm, "YZ_Win_IceCrack", [mats["walnut"]])
    export_current_scene_glb("win_icecrack.glb")

    # B. win_begonia.glb
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    for pos, sz in (((0, 0, -hv + 0.02), (hu * 2, 0.046, 0.04)), ((0, 0, hv - 0.02), (hu * 2, 0.046, 0.04)),
                    ((-hu + 0.02, 0, 0), (0.04, 0.046, hv * 2)), ((hu - 0.02, 0, 0), (0.04, 0.046, hv * 2))):
        add_box(bm, pos, sz, 0.002, 0)
    bpts = [((0.36 + 0.085 * math.cos(4 * 2 * math.pi * s / 64)) * 1.12 * math.cos(2 * math.pi * s / 64),
             (0.36 + 0.085 * math.cos(4 * 2 * math.pi * s / 64)) * math.sin(2 * math.pi * s / 64)) for s in range(64)]
    for s in range(64):
        u0, v0 = bpts[s]
        u1, v1 = bpts[(s + 1) % 64]
        add_cyl(bm, (u0, 0, v0), (u1, 0, v1), 0.016, 0.016, 8, False, 0)
    for (u0, v0), (u1, v1) in (((-iu, 0), (-0.46, 0)), ((0.46, 0), (iu, 0)), ((0, -iv), (0, -0.44)), ((0, 0.44), (0, iv)),
                               ((-0.62, -iv), (-0.62, -0.26)), ((-iu, -0.26), (-0.34, -0.26)), ((0.62, -iv), (0.62, -0.26)), ((0.34, -0.26), (iu, -0.26)),
                               ((-0.62, 0.26), (-0.62, iv)), ((-iu, 0.26), (-0.34, 0.26)), ((0.62, 0.26), (0.62, iv)), ((0.34, 0.26), (iu, 0.26))):
        add_box(bm, ((u0 + u1) * 0.5, 0, (v0 + v1) * 0.5), (abs(u1 - u0) + 0.024, 0.032, abs(v1 - v0) + 0.024), 0.002, 0)
    finish_mesh(bm, "YZ_Win_Begonia", [mats["walnut"]])
    export_current_scene_glb("win_begonia.glb")

    # C. win_song_lattice.glb
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    for pos, sz in (((0, 0, -hv + 0.02), (hu * 2, 0.046, 0.04)), ((0, 0, hv - 0.02), (hu * 2, 0.046, 0.04)),
                    ((-hu + 0.02, 0, 0), (0.04, 0.046, hv * 2)), ((hu - 0.02, 0, 0), (0.04, 0.046, hv * 2)),
                    ((0, 0, 0.14), (hu * 2, 0.046, 0.038))):
        add_box(bm, pos, sz, 0.002, 0)
    for b in range(25):
        bu = -iu + (b + 0.5) * (2 * iu / 25)
        add_box(bm, (bu, 0, (-iv + 0.14) * 0.5), (0.015, 0.026, 0.14 + iv), 0.001, 0)
        add_box(bm, (bu, 0.10, (0.14 + iv) * 0.5), (0.014, 0.020, iv - 0.14), 0.001, 0, rot_euler=(math.radians(-24), 0, 0))
    finish_mesh(bm, "YZ_Win_SongLattice", [mats["walnut"]])
    export_current_scene_glb("win_song_lattice.glb")


# 6. Modular Furniture, Heritage Decor & Pre-warmed AI Craft GLBs
def export_furniture_and_decor():
    # qiaotou_table.glb (明式翘头长条案)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.81), (1.50, 0.42, 0.036), 0.004, 0)
    for sx in (-0.76, 0.76):
        add_box(bm, (sx, 0, 0.835), (0.055, 0.42, 0.048), 0.005, 0, rot_euler=(0, math.radians(-18 if sx > 0 else 18), 0))
    add_box(bm, (0, 0, 0.75), (1.34, 0.024, 0.075), 0.002, 0)
    for sx in (-0.62, 0.62):
        for sy in (-0.15, 0.15):
            add_box(bm, (sx, sy, 0.39), (0.036, 0.036, 0.78), 0.003, 0)
        add_box(bm, (sx, 0, 0.18), (0.032, 0.34, 0.032), 0.002, 0)
        add_box(bm, (sx, 0, 0.62), (0.028, 0.26, 0.18), 0.004, 1)
    finish_mesh(bm, "YZ_Qiaotou_Table", [mats["huali"], mats["brass"]])
    export_current_scene_glb("qiaotou_table.glb")

    # luohan_bed.glb (宋韵三屏风罗汉床)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.42), (1.92, 0.92, 0.075), 0.006, 0)
    add_box(bm, (0, 0, 0.48), (1.84, 0.84, 0.055), 0.015, 1)  # Linen mat
    for sx in (-0.90, 0.90):
        for sy in (-0.40, 0.40):
            add_box(bm, (sx, sy, 0.20), (0.068, 0.068, 0.40), 0.006, 0)
    # Stepped 3-panel railings (Back tall, Left/Right medium)
    add_box(bm, (0, 0.43, 0.66), (1.86, 0.036, 0.38), 0.005, 0)
    for sx in (-0.91, 0.91):
        add_box(bm, (sx, 0, 0.59), (0.036, 0.86, 0.25), 0.005, 0)
    # Small Kang table in middle of Luohan bed
    add_box(bm, (0, 0, 0.62), (0.58, 0.36, 0.028), 0.003, 2)
    for sx in (-0.25, 0.25):
        for sy in (-0.14, 0.14):
            add_box(bm, (sx, sy, 0.56), (0.024, 0.024, 0.11), 0.002, 2)
    finish_mesh(bm, "YZ_Luohan_Bed", [mats["huali"], mats["linen"], mats["nanmu"]])
    export_current_scene_glb("luohan_bed.glb")

    # duobaoge_shelf.glb (错落博古多宝格)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    gw, gd, gh = 1.08, 0.30, 1.96
    for sx in (-0.52, 0.52):
        for sy in (-0.135, 0.135):
            add_box(bm, (sx, sy, gh * 0.5), (0.028, 0.028, gh), 0.002, 0)
    for sz in (0.10, 0.54, 1.02, 1.46, gh - 0.015):
        add_box(bm, (0, 0, sz), (gw, gd, 0.022), 0.002, 0)
    add_box(bm, (-0.26, -0.12, 0.32), (0.50, 0.02, 0.40), 0.003, 1)
    add_box(bm, (0.26, -0.12, 0.32), (0.50, 0.02, 0.40), 0.003, 1)
    for dx, z0, z1 in ((-0.12, 0.54, 1.02), (0.18, 1.02, 1.46), (-0.20, 1.46, gh - 0.015)):
        add_box(bm, (dx, 0, (z0 + z1) * 0.5), (0.020, gd - 0.02, z1 - z0), 0.002, 0)
    add_cyl(bm, (-0.32, 0, 1.03), (-0.32, 0, 1.14), 0.045, 0.092, 20, True, 2)
    for bk in range(4):
        add_box(bm, (0.22, 0, 0.57 + bk * 0.03), (0.24, 0.17, 0.026), 0.002, 3)
    finish_mesh(bm, "YZ_Duobaoge_Shelf", [mats["walnut"], mats["nanmu"], mats["celadon"], mats["cyan_silk"]])
    export_current_scene_glb("duobaoge_shelf.glb")

    # screen_silk.glb (三扇素绢折屏)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    pw, ph, st = 0.45, 1.76, 0.028
    for idx_p, (px, py, rz) in enumerate(((-0.43, 0.06, 0.32), (0.0, 0.0, -0.16), (0.43, 0.05, 0.35))):
        tmp = bmesh.new()
        add_box(tmp, (-pw * 0.5 + st * 0.5, 0, ph * 0.5), (st, 0.026, ph), 0.002, 0)
        add_box(tmp, (pw * 0.5 - st * 0.5, 0, ph * 0.5), (st, 0.026, ph), 0.002, 0)
        add_box(tmp, (0, 0, ph - st * 0.5), (pw - st * 2, 0.026, st), 0.002, 0)
        add_box(tmp, (0, 0, 0.22), (pw - st * 2, 0.018, 0.28), 0.002, 2)
        add_box(tmp, (0, 0, 1.05), (pw - st * 2 + 0.004, 0.008, 1.34), 0.001, 1)
        add_box(tmp, (0, -0.005, 0.52 + idx_p * 0.05), (pw - st * 2 - 0.02, 0.003, 0.28 + idx_p * 0.06), 0.001, 3)
        bmesh.ops.rotate(tmp, matrix=Euler((0, 0, rz)).to_matrix(), verts=tmp.verts)
        bmesh.ops.translate(tmp, vec=(px, py, 0), verts=tmp.verts)
        vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = f.material_index
        tmp.free()
    finish_mesh(bm, "YZ_Screen_Silk", [mats["walnut"], mats["silk"], mats["nanmu"], mats["cyan_silk"]])
    export_current_scene_glb("screen_silk.glb")

    # lantern_bamboo.glb (非遗竹编落地宫灯)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    for k in range(3):
        a = 2 * math.pi * k / 3
        add_cyl(bm, (0.18 * math.cos(a), 0.18 * math.sin(a), 0.0), (0.05 * math.cos(a), 0.05 * math.sin(a), 1.02), 0.013, 0.010, 10, True, 0)
    add_cyl(bm, (0, 0, 1.05), (0, 0, 1.47), 0.085, 0.082, 20, True, 2)
    for r_i in range(18):
        a = 2 * math.pi * r_i / 18
        ca, sa = math.cos(a), math.sin(a)
        for s in range(7):
            t0, t1 = s / 7, (s + 1) / 7
            r0 = 0.105 + 0.065 * math.sin(t0 * math.pi)
            r1 = 0.105 + 0.065 * math.sin(t1 * math.pi)
            add_cyl(bm, (r0 * ca, r0 * sa, 1.04 + t0 * 0.44), (r1 * ca, r1 * sa, 1.04 + t1 * 0.44), 0.0042, 0.0042, 6, True, 1)
    finish_mesh(bm, "YZ_Lantern_Bamboo", [mats["walnut"], mats["bamboo_weave"], mats["warm_glow"]])
    export_current_scene_glb("lantern_bamboo.glb")

    # celadon_vase.glb (汝窑天青胆瓶斜梅)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    prof = [(0.042, 0.0), (0.078, 0.085), (0.066, 0.155), (0.028, 0.23), (0.032, 0.305)]
    for k in range(len(prof) - 1):
        add_cyl(bm, (0, 0, prof[k][1]), (0, 0, prof[k + 1][1]), prof[k][0], prof[k + 1][0], 22, True, 0)
    bpts = [(0, 0, 0.28), (0.05, -0.02, 0.39), (0.16, -0.04, 0.47), (0.24, -0.01, 0.51)]
    for k in range(len(bpts) - 1):
        add_cyl(bm, bpts[k], bpts[k + 1], 0.0055, 0.004, 8, True, 1)
    for bp in (bpts[2], bpts[3], (0.11, 0.02, 0.44)):
        add_box(bm, bp, (0.024, 0.024, 0.024), 0.008, 2)
    finish_mesh(bm, "YZ_Celadon_Vase", [mats["celadon"], mats["walnut"], mats["linen"]])
    export_current_scene_glb("celadon_vase.glb")

    # taihu_bonsai.glb (太湖瘦石文人松盆景)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.045), (0.46, 0.32, 0.075), 0.008, 0)
    add_box(bm, (-0.11, 0.02, 0.22), (0.14, 0.12, 0.30), 0.025, 1)
    tpts = [(0.05, 0, 0.08), (0.09, -0.02, 0.24), (-0.02, 0.02, 0.38), (-0.14, 0, 0.46)]
    for k in range(len(tpts) - 1):
        add_cyl(bm, tpts[k], tpts[k + 1], 0.022 - k * 0.004, 0.018 - k * 0.004, 10, True, 2)
    for cx, cy, cz, cw in ((-0.14, 0, 0.48, 0.24), (0.06, -0.03, 0.36, 0.20), (-0.03, 0.04, 0.54, 0.18)):
        add_cyl(bm, (cx, cy, cz - 0.025), (cx, cy, cz + 0.025), cw * 0.55, cw * 0.45, 14, True, 3)
    finish_mesh(bm, "YZ_Taihu_Bonsai", [mats["white_pot"], mats["stone"], mats["walnut"], mats["pine_green"]])
    export_current_scene_glb("taihu_bonsai.glb")

    # modern_lounge.glb (现代极简亚麻休闲椅 + 茶几)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.34), (0.68, 0.64, 0.13), 0.032, 0)
    add_box(bm, (0, 0.24, 0.60), (0.66, 0.14, 0.40), 0.035, 0)
    add_box(bm, (0, 0, 0.24), (0.70, 0.66, 0.045), 0.008, 1)
    for sx in (-0.30, 0.30):
        for sy in (-0.27, 0.27):
            add_cyl(bm, (sx, sy, 0.0), (sx * 0.96, sy * 0.96, 0.24), 0.020, 0.024, 12, True, 1)
    finish_mesh(bm, "YZ_Modern_Lounge", [mats["linen"], mats["nanmu"]])
    export_current_scene_glb("modern_lounge.glb")

    # ai_dunhuang_lamp.glb (AI文创·敦煌藻井流光落地灯)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.035), 0.19, 0.17, 32, True, 0)
    add_cyl(bm, (0, 0, 0.035), (0, 0, 1.16), 0.016, 0.014, 16, True, 1)
    # Octagonal Dunhuang Caisson Shade (八角斗四藻井灯罩)
    add_cyl(bm, (0, 0, 1.16), (0, 0, 1.44), 0.20, 0.15, 8, False, 2)
    add_cyl(bm, (0, 0, 1.18), (0, 0, 1.42), 0.12, 0.10, 16, True, 3)
    add_cyl(bm, (0, 0, 1.44), (0, 0, 1.50), 0.16, 0.03, 8, False, 1)
    finish_mesh(bm, "YZ_AI_Dunhuang_Lamp", [mats["walnut"], mats["brass"], mats["cyan_silk"], mats["warm_glow"]])
    export_current_scene_glb("ai_dunhuang_lamp.glb")

    # ai_bronze_table.glb (AI文创·青铜云雷纹胡桃木边几)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.50), (0, 0, 0.54), 0.26, 0.26, 36, True, 0)
    add_cyl(bm, (0, 0, 0.45), (0, 0, 0.50), 0.245, 0.245, 24, False, 1)  # Brass fretwork waist ring
    for k in range(3):
        a = 2 * math.pi * k / 3
        add_cyl(bm, (0.20 * math.cos(a), 0.20 * math.sin(a), 0.0), (0.16 * math.cos(a), 0.16 * math.sin(a), 0.46), 0.016, 0.020, 12, True, 0)
    add_cyl(bm, (0, 0, 0.08), (0, 0, 0.10), 0.18, 0.18, 24, True, 1)
    finish_mesh(bm, "YZ_AI_Bronze_Table", [mats["walnut"], mats["brass"]])
    export_current_scene_glb("ai_bronze_table.glb")

    # era_han_low_mat.glb (秦汉席居筵席 + 朱黑大漆矮几 + 博山炉)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.012), (1.65, 1.15, 0.020), 0.003, 0)  # Woven sitting mat 筵席
    add_box(bm, (0, -0.10, 0.30), (1.08, 0.42, 0.032), 0.004, 1)  # Han black-red lacquer low table 漆案
    add_box(bm, (0, -0.10, 0.318), (0.98, 0.34, 0.006), 0.001, 2)
    for sx in (-0.42, 0.42):
        add_box(bm, (sx, -0.10, 0.16), (0.045, 0.34, 0.28), 0.004, 1)
    add_cyl(bm, (0.22, -0.10, 0.32), (0.22, -0.10, 0.44), 0.055, 0.012, 16, True, 3)  # Boshan burner
    finish_mesh(bm, "YZ_Era_Han_LowMat", [mats["rattan"], mats["lacquer_black"], mats["cinnabar"], mats["bronze"]])
    export_current_scene_glb("era_han_low_mat.glb")


if __name__ == "__main__":
    export_plinth()
    export_song_table()
    export_ming_chair()
    export_pavilion_section()
    export_windows()
    export_furniture_and_decor()
    print("ALL 17 STANDARDIZED GLB MODELS EXPORTED SUCCESSFULLY!")
