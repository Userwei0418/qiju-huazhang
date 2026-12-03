import math
import os
import random
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCENE_NAME = "YINGZAO | 古器今居·节气书斋样板岛"
OUT_GLB = "/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/web-demo/assets/yingzao_study_island.glb"
OUT_BLEND = "/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/blender/Yingzao_SolarTerm_Study_Island.blend"

SOLAR_TERMS = [
    "立春", "雨水", "惊蛰", "春分", "清明", "谷雨",
    "立夏", "小满", "芒种", "夏至", "小暑", "大暑",
    "立秋", "处暑", "白露", "秋分", "寒露", "霜降",
    "立冬", "小雪", "大雪", "冬至", "小寒", "大寒"
]


def cleanup_previous_yz():
    if SCENE_NAME in bpy.data.scenes:
        old_scene = bpy.data.scenes[SCENE_NAME]
        others = [s for s in bpy.data.scenes if s != old_scene]
        if bpy.context.window and bpy.context.window.scene == old_scene and others:
            bpy.context.window.scene = others[0]
        for obj in list(old_scene.objects):
            if obj.name.startswith("YZ_") or len(obj.users_scene) <= 1:
                bpy.data.objects.remove(obj, do_unlink=True)
        for coll in list(old_scene.collection.children):
            for sub in list(coll.children):
                bpy.data.collections.remove(sub)
            bpy.data.collections.remove(coll)
        bpy.data.scenes.remove(old_scene)

    for datablock_coll in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for item in list(datablock_coll):
            if item.name.startswith("YZ_"):
                datablock_coll.remove(item)


def make_pbr_mat(name, color, metallic=0.0, roughness=0.45, coat=0.0, coat_rough=0.08,
                 alpha=1.0, emission=None, emission_strength=0.0, sheen=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (color[0], color[1], color[2], alpha)
    if alpha < 0.999:
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if "Sheen Weight" in bsdf.inputs and sheen > 0:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def create_material_library():
    mats = {}
    # Plinth & Sundial
    mats["obsidian"] = make_pbr_mat("YZ_Mat_ObsidianBase", (0.022, 0.026, 0.032), metallic=0.15, roughness=0.16, coat=0.75, coat_rough=0.04)
    mats["water_mirror"] = make_pbr_mat("YZ_Mat_MirrorPool", (0.015, 0.042, 0.048), metallic=0.05, roughness=0.03, coat=0.95, coat_rough=0.01)
    mats["brass_brushed"] = make_pbr_mat("YZ_Mat_AntiqueBrass", (0.76, 0.56, 0.26), metallic=0.92, roughness=0.26, coat=0.2)
    mats["brass_bright"] = make_pbr_mat("YZ_Mat_BrightGold", (0.92, 0.73, 0.36), metallic=0.96, roughness=0.14)
    mats["bronze_dark"] = make_pbr_mat("YZ_Mat_PatinaBronze", (0.14, 0.19, 0.17), metallic=0.78, roughness=0.38)

    # Architecture (Default: 宋韵天青 Song Ru-Celadon & Xuan Paper)
    mats["wall_primary"] = make_pbr_mat("YZ_Mat_WallPrimary", (0.68, 0.76, 0.74), roughness=0.82)
    mats["wall_secondary"] = make_pbr_mat("YZ_Mat_WallSecondary", (0.91, 0.89, 0.84), roughness=0.85)
    mats["wall_cap"] = make_pbr_mat("YZ_Mat_WallCutCap", (0.23, 0.17, 0.13), roughness=0.55)
    mats["floor_nanmu"] = make_pbr_mat("YZ_Mat_FloorWood", (0.34, 0.22, 0.13), roughness=0.36, coat=0.28, coat_rough=0.12)
    mats["trim_walnut"] = make_pbr_mat("YZ_Mat_TrimWalnut", (0.17, 0.10, 0.065), roughness=0.38, coat=0.22)

    # Classic Furniture Woods & Joinery
    mats["wood_song_nanmu"] = make_pbr_mat("YZ_Mat_SongNanmu", (0.38, 0.23, 0.11), roughness=0.30, coat=0.38, coat_rough=0.10)
    mats["wood_song_burl"] = make_pbr_mat("YZ_Mat_SongBurlPanel", (0.45, 0.28, 0.13), roughness=0.26, coat=0.45, coat_rough=0.08)
    mats["wood_tenon_raw"] = make_pbr_mat("YZ_Mat_TenonRawWood", (0.64, 0.45, 0.24), roughness=0.52)
    mats["wood_huanghuali"] = make_pbr_mat("YZ_Mat_MingHuanghuali", (0.42, 0.17, 0.075), roughness=0.25, coat=0.52, coat_rough=0.07)
    mats["rattan_seat"] = make_pbr_mat("YZ_Mat_WovenRattan", (0.71, 0.56, 0.31), roughness=0.62, sheen=0.25)

    # Courtyard Bamboo, Rock & Gravel
    mats["white_gravel"] = make_pbr_mat("YZ_Mat_CourtyardGravel", (0.83, 0.82, 0.79), roughness=0.92)
    mats["taihu_rock"] = make_pbr_mat("YZ_Mat_TaihuRock", (0.31, 0.34, 0.35), roughness=0.72)
    mats["bamboo_culm"] = make_pbr_mat("YZ_Mat_BambooCulm", (0.24, 0.42, 0.20), roughness=0.32, coat=0.3)
    mats["bamboo_leaf"] = make_pbr_mat("YZ_Mat_BambooLeaf", (0.20, 0.38, 0.17), roughness=0.48)

    # Scholarly Props, Celadon, Silk Screen, Lantern & Contemporary Lounge
    mats["ru_celadon"] = make_pbr_mat("YZ_Mat_RuCeladon", (0.56, 0.71, 0.68), roughness=0.12, coat=0.88, coat_rough=0.03)
    mats["plum_branch"] = make_pbr_mat("YZ_Mat_PlumBranch", (0.16, 0.10, 0.07), roughness=0.68)
    mats["plum_blossom"] = make_pbr_mat("YZ_Mat_PlumBlossom", (0.96, 0.88, 0.86), roughness=0.45, emission=(0.98, 0.90, 0.88), emission_strength=0.15)
    mats["xuan_scroll"] = make_pbr_mat("YZ_Mat_XuanScroll", (0.93, 0.89, 0.80), roughness=0.78)
    mats["silk_cyan"] = make_pbr_mat("YZ_Mat_ScrollSilkBorder", (0.42, 0.54, 0.52), roughness=0.55, sheen=0.4)
    mats["inkstone"] = make_pbr_mat("YZ_Mat_DuanInkstone", (0.11, 0.10, 0.12), roughness=0.28, coat=0.3)
    mats["cinnabar"] = make_pbr_mat("YZ_Mat_CinnabarSeal", (0.68, 0.13, 0.11), roughness=0.35, coat=0.3)
    mats["screen_silk"] = make_pbr_mat("YZ_Mat_TranslucentSilk", (0.92, 0.88, 0.79), roughness=0.65, alpha=0.88, emission=(0.95, 0.88, 0.75), emission_strength=0.08)
    mats["bamboo_weave"] = make_pbr_mat("YZ_Mat_BambooWeave", (0.76, 0.58, 0.32), roughness=0.52)
    mats["lantern_core"] = make_pbr_mat("YZ_Mat_LanternWarmCore", (1.0, 0.78, 0.45), roughness=0.2, emission=(1.0, 0.72, 0.34), emission_strength=6.5)
    mats["linen_fabric"] = make_pbr_mat("YZ_Mat_ModernLinen", (0.86, 0.83, 0.77), roughness=0.88, sheen=0.55)
    mats["rug_woven"] = make_pbr_mat("YZ_Mat_SisalRug", (0.78, 0.73, 0.64), roughness=0.92, sheen=0.35)
    mats["cyclorama"] = make_pbr_mat("YZ_Mat_StudioCyc", (0.055, 0.068, 0.078), roughness=0.9)
    return mats


def link_obj(name, mesh, coll, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    obj.scale = scale
    if parent:
        obj.parent = parent
    if mat is not None and hasattr(mesh, "materials") and len(mesh.materials) == 0:
        mesh.materials.append(mat)
    return obj


def add_bevel_box_bm(bm, center, size, bevel=0.006, mat_idx=0):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=size, verts=tmp.verts)
    if bevel > 0.0005:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=2, profile=0.5, affect='EDGES')
    bmesh.ops.translate(tmp, vec=center, verts=tmp.verts)
    vmap = {}
    for v in tmp.verts:
        nv = bm.verts.new(v.co)
        vmap[v] = nv
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mat_idx
        nf.smooth = False
    tmp.free()


def add_cylinder_bm(bm, p0, p1, r0, r1=None, segs=24, smooth=True, mat_idx=0, cap_ends=True):
    if r1 is None:
        r1 = r0
    p0 = Vector(p0)
    p1 = Vector(p1)
    vec = p1 - p0
    length = vec.length
    if length < 1e-6:
        return
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=cap_ends, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=length)
    quat = Vector((0, 0, 1)).rotation_difference(vec.normalized())
    mid = (p0 + p1) * 0.5
    bmesh.ops.rotate(tmp, matrix=quat.to_matrix(), verts=tmp.verts)
    bmesh.ops.translate(tmp, vec=mid, verts=tmp.verts)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    axis_n = vec.normalized()
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mat_idx
        nf.smooth = smooth and (abs(f.normal.dot(axis_n)) < 0.85)
    tmp.free()


# ---------------------------------------------------------------------------
# 1. 24 SOLAR TERMS BRASS & OBSIDIAN SUNDIAL PLINTH
# ---------------------------------------------------------------------------
def build_sundial_plinth(coll, mats):
    root = bpy.data.objects.new("YZ_Plinth_Root", None)
    coll.objects.link(root)

    # Obsidian stepped museum base
    bm = bmesh.new()
    # Lower tier: R=3.88..3.96, z=-0.36..-0.18
    add_cylinder_bm(bm, (0, 0, -0.36), (0, 0, -0.18), 3.96, 3.88, segs=96, smooth=True, mat_idx=0)
    # Upper tier rim: R=3.78, z=-0.18..-0.02
    add_cylinder_bm(bm, (0, 0, -0.18), (0, 0, -0.02), 3.82, 3.76, segs=96, smooth=True, mat_idx=0)
    m_base = bpy.data.meshes.new("YZ_Plinth_Obsidian_M")
    bm.to_mesh(m_base)
    bm.free()
    link_obj("YZ_Plinth_Obsidian", m_base, coll, mats["obsidian"], parent=root)

    # Mirror dark-jade water pool disc at z=-0.018
    bm_w = bmesh.new()
    add_cylinder_bm(bm_w, (0, 0, -0.045), (0, 0, -0.018), 3.48, 3.48, segs=96, smooth=False, mat_idx=0)
    m_w = bpy.data.meshes.new("YZ_Plinth_MirrorPool_M")
    bm_w.to_mesh(m_w)
    bm_w.free()
    link_obj("YZ_Plinth_MirrorPool", m_w, coll, mats["water_mirror"], parent=root)

    # Outer 24 Solar Terms Brass Bezel Ring (R=3.50..3.76, z=-0.03..0.035)
    bm_ring = bmesh.new()
    segs = 144
    r_in, r_out, z0, z1 = 3.48, 3.75, -0.03, 0.032
    ring_verts = []
    for i in range(segs):
        ang = 2 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        v0 = bm_ring.verts.new((r_in * ca, r_in * sa, z0))
        v1 = bm_ring.verts.new((r_out * ca, r_out * sa, z0))
        v2 = bm_ring.verts.new((r_out * ca, r_out * sa, z1))
        v3 = bm_ring.verts.new((r_in * ca, r_in * sa, z1))
        ring_verts.append((v0, v1, v2, v3))
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1, a2, a3 = ring_verts[i]
        b0, b1, b2, b3 = ring_verts[j]
        for quad, sm in (((a3, a2, b2, b3), False), ((a1, b1, b2, a2), True), ((b0, a0, a3, b3), True), ((b0, b1, a1, a0), False)):
            f = bm_ring.faces.new(quad)
            f.material_index = 0
            f.smooth = sm

    # 72 pentad micro-ticks + 24 solar-term raised gold lugs
    for k in range(72):
        ang = 2 * math.pi * k / 72
        is_term = (k % 3 == 0)
        is_cardinal = (k % 18 == 0)
        tick_len = 0.21 if is_cardinal else (0.15 if is_term else 0.075)
        tick_w = 0.032 if is_cardinal else (0.018 if is_term else 0.008)
        tick_h = 0.022 if is_cardinal else (0.014 if is_term else 0.007)
        rc = 3.51 + tick_len * 0.5
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(tick_len, tick_w, tick_h), verts=tmp.verts)
        bmesh.ops.rotate(tmp, matrix=Euler((0, 0, ang)).to_matrix(), verts=tmp.verts)
        bmesh.ops.translate(tmp, vec=(rc * math.cos(ang), rc * math.sin(ang), z1 + tick_h * 0.45), verts=tmp.verts)
        vmap = {v: bm_ring.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm_ring.faces.new([vmap[v] for v in f.verts])
            nf.material_index = 1 if is_term else 0
            nf.smooth = False
        tmp.free()

    bmesh.ops.recalc_face_normals(bm_ring, faces=bm_ring.faces)
    m_ring = bpy.data.meshes.new("YZ_Compass_OuterRing_M")
    bm_ring.to_mesh(m_ring)
    bm_ring.free()
    m_ring.materials.append(mats["brass_brushed"])
    m_ring.materials.append(mats["brass_bright"])
    link_obj("YZ_Compass_OuterRing", m_ring, coll, parent=root)

    # Inner Rotating Sundial Hour Pointer Ring (rotates dynamically in Three.js!)
    bm_ptr = bmesh.new()
    segs_p = 96
    ri, ro, pz0, pz1 = 3.32, 3.45, -0.015, 0.042
    pverts = []
    for i in range(segs_p):
        ang = 2 * math.pi * i / segs_p
        ca, sa = math.cos(ang), math.sin(ang)
        pverts.append((
            bm_ptr.verts.new((ri * ca, ri * sa, pz0)),
            bm_ptr.verts.new((ro * ca, ro * sa, pz0)),
            bm_ptr.verts.new((ro * ca, ro * sa, pz1)),
            bm_ptr.verts.new((ri * ca, ri * sa, pz1)),
        ))
    for i in range(segs_p):
        j = (i + 1) % segs_p
        a0, a1, a2, a3 = pverts[i]
        b0, b1, b2, b3 = pverts[j]
        for quad, sm in (((a3, a2, b2, b3), False), ((a1, b1, b2, a2), True), ((b0, a0, a3, b3), True)):
            f = bm_ptr.faces.new(quad)
            f.material_index = 0
            f.smooth = sm
    # 12 Earthly-Branch studs + prominent Solar Gnomon Needle at +X
    for h in range(12):
        ang = 2 * math.pi * h / 12
        is_needle = (h == 0)
        ln = 0.26 if is_needle else 0.08
        wd = 0.048 if is_needle else 0.024
        ht = 0.032 if is_needle else 0.014
        rc = 3.385
        add_bevel_box_bm(bm_ptr, (0, 0, 0), (ln, wd, ht), bevel=0.003, mat_idx=1 if is_needle else 0)
        # Rotate last added verts
        recent = list(bm_ptr.verts)[-24:]
    # Clean rebuild for pointer studs
    bm_ptr.free()

    bm_ptr = bmesh.new()
    pverts = []
    for i in range(segs_p):
        ang = 2 * math.pi * i / segs_p
        ca, sa = math.cos(ang), math.sin(ang)
        pverts.append((
            bm_ptr.verts.new((ri * ca, ri * sa, pz0)),
            bm_ptr.verts.new((ro * ca, ro * sa, pz0)),
            bm_ptr.verts.new((ro * ca, ro * sa, pz1)),
            bm_ptr.verts.new((ri * ca, ri * sa, pz1)),
        ))
    for i in range(segs_p):
        j = (i + 1) % segs_p
        a0, a1, a2, a3 = pverts[i]
        b0, b1, b2, b3 = pverts[j]
        for quad, sm in (((a3, a2, b2, b3), False), ((a1, b1, b2, a2), True), ((b0, a0, a3, b3), True), ((b0, b1, a1, a0), False)):
            f = bm_ptr.faces.new(quad)
            f.material_index = 0
            f.smooth = sm
    for h in range(12):
        ang = 2 * math.pi * h / 12
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        if h == 0:
            # Sun gnomon pointer wedge
            bmesh.ops.scale(tmp, vec=(0.24, 0.045, 0.026), verts=tmp.verts)
        else:
            bmesh.ops.scale(tmp, vec=(0.08, 0.022, 0.014), verts=tmp.verts)
        bmesh.ops.rotate(tmp, matrix=Euler((0, 0, ang)).to_matrix(), verts=tmp.verts)
        bmesh.ops.translate(tmp, vec=(3.385 * math.cos(ang), 3.385 * math.sin(ang), pz1 + 0.012), verts=tmp.verts)
        vmap = {v: bm_ptr.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm_ptr.faces.new([vmap[v] for v in f.verts])
            nf.material_index = 1 if h == 0 else 2
        tmp.free()

    bmesh.ops.recalc_face_normals(bm_ptr, faces=bm_ptr.faces)
    m_ptr = bpy.data.meshes.new("YZ_Compass_PointerRing_M")
    bm_ptr.to_mesh(m_ptr)
    bm_ptr.free()
    m_ptr.materials.append(mats["bronze_dark"])
    m_ptr.materials.append(mats["cinnabar"])
    m_ptr.materials.append(mats["brass_bright"])
    link_obj("YZ_Compass_PointerRing", m_ptr, coll, parent=root)


# ---------------------------------------------------------------------------
# 2. CUTAWAY STUDY ARCHITECTURE & COURTYARD BORROWED SCENERY (咫尺借景)
# ---------------------------------------------------------------------------
def build_cutaway_architecture(coll, mats):
    root = bpy.data.objects.new("YZ_Arch_Root", None)
    coll.objects.link(root)

    # Timber & stone plinth slab for the study room: x in [-2.25, +2.15], y in [-2.05, +2.15], z in [-0.02, 0.08]
    bm_fl = bmesh.new()
    # Stone foundation curb
    add_bevel_box_bm(bm_fl, (-0.05, 0.05, 0.015), (4.52, 4.32, 0.07), bevel=0.008, mat_idx=1)
    # Hardwood planked floor deck (top at z = 0.08)
    plank_w = 0.22
    y_min, y_max = -2.02, 2.12
    x_min, x_max = -2.22, 2.12
    nx = int((x_max - x_min) / plank_w)
    pw = (x_max - x_min) / nx
    for ix in range(nx):
        px = x_min + (ix + 0.5) * pw
        add_bevel_box_bm(bm_fl, (px, 0.05, 0.062), (pw - 0.003, y_max - y_min, 0.036), bevel=0.002, mat_idx=0)
    m_fl = bpy.data.meshes.new("YZ_Floor_Deck_M")
    bm_fl.to_mesh(m_fl)
    bm_fl.free()
    m_fl.materials.append(mats["floor_nanmu"])
    m_fl.materials.append(mats["taihu_rock"])
    link_obj("YZ_Floor_Deck", m_fl, coll, parent=root)

    # Floor z-top = 0.08. All interior furniture sits on z = 0.08!
    fz = 0.08
    wall_h = 2.92  # top at z = 3.00

    # North Back Wall (y in [2.04, 2.22], x in [-2.32, 2.15], z in [0.08, 3.00])
    # Primary accent painted wall (theme color switches this!)
    bm_nw = bmesh.new()
    add_bevel_box_bm(bm_nw, (-0.085, 2.13, fz + wall_h * 0.5), (4.47, 0.18, wall_h), bevel=0.005, mat_idx=0)
    # Top cutaway wood cap strip
    add_bevel_box_bm(bm_nw, (-0.085, 2.13, fz + wall_h + 0.015), (4.49, 0.20, 0.03), bevel=0.003, mat_idx=1)
    # Baseboard skirting
    add_bevel_box_bm(bm_nw, (-0.085, 2.032, fz + 0.055), (4.44, 0.022, 0.11), bevel=0.002, mat_idx=2)
    m_nw = bpy.data.meshes.new("YZ_Wall_North_M")
    bm_nw.to_mesh(m_nw)
    bm_nw.free()
    m_nw.materials.append(mats["wall_primary"])
    m_nw.materials.append(mats["wall_cap"])
    m_nw.materials.append(mats["trim_walnut"])
    link_obj("YZ_Wall_North", m_nw, coll, parent=root)

    # West Window Wall (x in [-2.32, -2.14], y in [-2.05, 2.04], z in [0.08, 3.00])
    # Window clear frame opening: y in [-1.15, 0.85] (width=2.00m, center y=-0.15), z in [0.76, 2.40] (height=1.64m, center z=1.58)
    bm_ww = bmesh.new()
    # Bottom wall below sill (z: 0.08..0.76 -> h=0.68)
    add_bevel_box_bm(bm_ww, (-2.23, -0.15, 0.08 + 0.34), (0.18, 2.00, 0.68), bevel=0.004, mat_idx=0)
    # Top lintel wall (z: 2.40..3.00 -> h=0.60)
    add_bevel_box_bm(bm_ww, (-2.23, -0.15, 2.40 + 0.30), (0.18, 2.00, 0.60), bevel=0.004, mat_idx=0)
    # South pier (y: -2.05..-1.15 -> len=0.90)
    add_bevel_box_bm(bm_ww, (-2.23, -1.60, fz + wall_h * 0.5), (0.18, 0.90, wall_h), bevel=0.004, mat_idx=0)
    # North pier (y: 0.85..2.04 -> len=1.19)
    add_bevel_box_bm(bm_ww, (-2.23, 1.445, fz + wall_h * 0.5), (0.18, 1.19, wall_h), bevel=0.004, mat_idx=0)
    # Top cutaway cap & baseboard
    add_bevel_box_bm(bm_ww, (-2.23, -0.005, fz + wall_h + 0.015), (0.20, 4.11, 0.03), bevel=0.003, mat_idx=1)
    add_bevel_box_bm(bm_ww, (-2.132, -0.005, fz + 0.055), (0.022, 4.08, 0.11), bevel=0.002, mat_idx=2)
    # Rich Walnut Window Casing & Sill around opening (y in [-1.15, 0.85], z in [0.76, 2.40])
    add_bevel_box_bm(bm_ww, (-2.23, -0.15, 0.775), (0.24, 2.08, 0.038), bevel=0.004, mat_idx=2)  # sill
    add_bevel_box_bm(bm_ww, (-2.23, -0.15, 2.385), (0.22, 2.06, 0.034), bevel=0.003, mat_idx=2)  # head jamb
    add_bevel_box_bm(bm_ww, (-2.23, -1.132, 1.58), (0.22, 0.036, 1.60), bevel=0.003, mat_idx=2)  # south jamb
    add_bevel_box_bm(bm_ww, (-2.23, 0.832, 1.58), (0.22, 0.036, 1.60), bevel=0.003, mat_idx=2)   # north jamb

    m_ww = bpy.data.meshes.new("YZ_Wall_West_M")
    bm_ww.to_mesh(m_ww)
    bm_ww.free()
    m_ww.materials.append(mats["wall_secondary"])
    m_ww.materials.append(mats["wall_cap"])
    m_ww.materials.append(mats["trim_walnut"])
    link_obj("YZ_Wall_West", m_ww, coll, parent=root)

    # Exterior Suzhou Courtyard Pocket outside West Window (x in [-3.15, -2.33], y in [-1.55, 1.35])
    # Borrowed Scenery (借景：白砂石槽、太湖奇石、潇湘翠竹)
    bm_cy = bmesh.new()
    add_bevel_box_bm(bm_cy, (-2.74, -0.10, 0.02), (0.82, 2.90, 0.08), bevel=0.006, mat_idx=1)
    add_bevel_box_bm(bm_cy, (-2.74, -0.10, 0.065), (0.72, 2.76, 0.02), bevel=0.003, mat_idx=0)
    # Sculptural Taihu Scholar Rock
    rng = random.Random(42)
    rock_pts = [(-2.78, -0.68, 0.32, 0.22), (-2.72, -0.52, 0.58, 0.19), (-2.80, -0.78, 0.65, 0.16), (-2.68, -0.62, 0.88, 0.14)]
    for rx, ry, rz, rr in rock_pts:
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=rr)
        for v in tmp.verts:
            v.co.x *= 0.72
            v.co.z *= 1.35
            v.co += Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02)))
        bmesh.ops.translate(tmp, vec=(rx, ry, rz), verts=tmp.verts)
        vmap = {v: bm_cy.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm_cy.faces.new([vmap[v] for v in f.verts])
            nf.material_index = 1
            nf.smooth = False
        tmp.free()

    # 4 Slender Bamboo Culms + Graceful Leaf Sprays right outside window to cast poetic shadows!
    culms = [
        (-2.72, 0.35, 0.04, -0.05, 2.85),
        (-2.85, 0.08, -0.03, 0.04, 2.95),
        (-2.68, -0.18, 0.02, -0.03, 2.65),
        (-2.82, 0.62, -0.02, 0.05, 2.55),
    ]
    for bx, by, lean_x, lean_y, top_z in culms:
        segs_b = 7
        pts = []
        for s in range(segs_b + 1):
            t = s / segs_b
            pts.append(Vector((
                bx + lean_x * (t ** 1.6) * 2.2,
                by + lean_y * (t ** 1.5) * 2.2,
                0.06 + (top_z - 0.06) * t
            )))
        for s in range(segs_b):
            r0 = 0.022 * (1.0 - 0.32 * (s / segs_b))
            r1 = 0.022 * (1.0 - 0.32 * ((s + 1) / segs_b))
            add_cylinder_bm(bm_cy, pts[s], pts[s + 1], r0, r1, segs=10, smooth=True, mat_idx=2)
            # Bamboo node ring
            if s > 0:
                add_cylinder_bm(bm_cy, pts[s] - Vector((0, 0, 0.006)), pts[s] + Vector((0, 0, 0.006)), r0 * 1.18, r0 * 1.18, segs=10, smooth=True, mat_idx=2)
            # Bamboo leaf clusters in window height band (z = 1.0..2.5)
            if 2 <= s <= 6:
                for lf in range(5):
                    ang_y = rng.uniform(0, 2 * math.pi)
                    tilt = rng.uniform(-0.45, 0.25)
                    l_len = rng.uniform(0.18, 0.28)
                    l_w = 0.026
                    base_p = pts[s] + Vector((0, 0, rng.uniform(-0.08, 0.12)))
                    dir_v = Vector((math.cos(ang_y) * 0.6, math.sin(ang_y), tilt)).normalized()
                    side_v = dir_v.cross(Vector((0, 0, 1))).normalized() * l_w
                    tip_p = base_p + dir_v * l_len
                    mid_p = base_p + dir_v * (l_len * 0.45)
                    v0 = bm_cy.verts.new(base_p)
                    v1 = bm_cy.verts.new(mid_p + side_v)
                    v2 = bm_cy.verts.new(tip_p)
                    v3 = bm_cy.verts.new(mid_p - side_v)
                    f1 = bm_cy.faces.new((v0, v1, v2, v3))
                    f1.material_index = 3
                    f1.smooth = False

    bmesh.ops.recalc_face_normals(bm_cy, faces=bm_cy.faces)
    m_cy = bpy.data.meshes.new("YZ_Courtyard_Bamboo_M")
    bm_cy.to_mesh(m_cy)
    bm_cy.free()
    m_cy.materials.append(mats["white_gravel"])
    m_cy.materials.append(mats["taihu_rock"])
    m_cy.materials.append(mats["bamboo_culm"])
    m_cy.materials.append(mats["bamboo_leaf"])
    link_obj("YZ_Courtyard_Bamboo", m_cy, coll, parent=root)


# ---------------------------------------------------------------------------
# 3. THREE INTERCHANGEABLE TRADITIONAL LATTICE WINDOWS (冰裂纹 / 海棠纹 / 宋直棂)
# ---------------------------------------------------------------------------
def clip_poly_halfplane(poly, nx, ny, d):
    """Keep points (u, v) where nx*u + ny*v <= d."""
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        da = nx * a[0] + ny * a[1] - d
        db = nx * b[0] + ny * b[1] - d
        if da <= 1e-9:
            out.append(a)
            if db > 1e-9:
                t = da / (da - db)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        elif db <= 1e-9:
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    # Deduplicate near-coincident vertices
    cleaned = []
    for p in out:
        if not cleaned or math.hypot(p[0] - cleaned[-1][0], p[1] - cleaned[-1][1]) > 1e-5:
            cleaned.append(p)
    if len(cleaned) > 1 and math.hypot(cleaned[0][0] - cleaned[-1][0], cleaned[0][1] - cleaned[-1][1]) <= 1e-5:
        cleaned.pop()
    return cleaned


def poly_area_and_centroid(poly):
    if len(poly) < 3:
        return 0.0, (0.0, 0.0)
    area2 = 0.0
    cx, cy = 0.0, 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        cross = x0 * y1 - x1 * y0
        area2 += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    if abs(area2) < 1e-9:
        return 0.0, poly[0]
    return 0.5 * abs(area2), (cx / (3.0 * area2), cy / (3.0 * area2))


def add_annulus_3d_cell(bm, outer_2d, hole_2d, half_x):
    """Extrude 2D convex cell minus convex hole along X in [-half_x, +half_x]."""
    _, (gu, gv) = poly_area_and_centroid(hole_2d)

    def sort_ccw(pts):
        return sorted(pts, key=lambda p: math.atan2(p[1] - gv, p[0] - gu))

    C = sort_ccw(outer_2d)
    H = sort_ccw(hole_2d)
    nc, nh = len(C), len(H)
    if nc < 3 or nh < 3:
        return

    # Front (+half_x) and Back (-half_x) vertices
    Cf = [bm.verts.new((half_x, u, v)) for (u, v) in C]
    Cb = [bm.verts.new((-half_x, u, v)) for (u, v) in C]
    Hf = [bm.verts.new((half_x, u, v)) for (u, v) in H]
    Hb = [bm.verts.new((-half_x, u, v)) for (u, v) in H]

    angC = [math.atan2(p[1] - gv, p[0] - gu) for p in C]
    angH = [math.atan2(p[1] - gv, p[0] - gu) for p in H]

    def pos_delta(a_from, a_to):
        d = a_to - a_from
        while d <= 0:
            d += 2 * math.pi
        while d > 2 * math.pi:
            d -= 2 * math.pi
        return d

    # Find closest starting pair
    i = 0
    j = min(range(nh), key=lambda k: abs(((angH[k] - angC[0] + math.pi) % (2 * math.pi)) - math.pi))
    steps_c, steps_h = 0, 0
    while steps_c < nc or steps_h < nh:
        if steps_c >= nc:
            adv_c = False
        elif steps_h >= nh:
            adv_c = True
        else:
            dc = pos_delta(angC[i], angC[(i + 1) % nc])
            dh = pos_delta(angC[i], angH[(j + 1) % nh])
            adv_c = (dc <= dh)

        if adv_c:
            ni = (i + 1) % nc
            bm.faces.new((Cf[i], Cf[ni], Hf[j]))
            bm.faces.new((Cb[ni], Cb[i], Hb[j]))
            i = ni
            steps_c += 1
        else:
            nj = (j + 1) % nh
            bm.faces.new((Cf[i], Hf[nj], Hf[j]))
            bm.faces.new((Cb[i], Hb[j], Hb[nj]))
            j = nj
            steps_h += 1

    # Inner hole perimeter walls
    for k in range(nh):
        nk = (k + 1) % nh
        bm.faces.new((Hf[k], Hf[nk], Hb[nk], Hb[k]))


def build_lattice_windows(coll, mats):
    # Opening clear inside jambs: center=(-2.23, -0.15, 1.58), W=1.928 (y), H=1.568 (z)
    win_center = (-2.23, -0.15, 1.58)
    half_u = 0.964
    half_v = 0.784

    # 1. YZ_Win_IceCrack: Authentic Voronoi Suzhou Ice-Crack Lattice (苏式冰裂纹漏窗)
    bm_ice = bmesh.new()
    # Outer sash frame
    add_bevel_box_bm(bm_ice, (0, 0, -half_v + 0.018), (0.042, half_u * 2, 0.036), bevel=0.002)
    add_bevel_box_bm(bm_ice, (0, 0, half_v - 0.018), (0.042, half_u * 2, 0.036), bevel=0.002)
    add_bevel_box_bm(bm_ice, (0, -half_u + 0.018, 0), (0.042, 0.036, half_v * 2), bevel=0.002)
    add_bevel_box_bm(bm_ice, (0, half_u - 0.018, 0), (0.042, 0.036, half_v * 2), bevel=0.002)

    iu, iv = half_u - 0.032, half_v - 0.032
    rng = random.Random(2026)
    seeds = []
    cols, rows = 7, 6
    for r in range(rows):
        for c in range(cols):
            su = -iu + (c + 0.5 + rng.uniform(-0.32, 0.32)) * (2 * iu / cols)
            sv = -iv + (r + 0.5 + rng.uniform(-0.32, 0.32)) * (2 * iv / rows)
            su = max(-iu + 0.08, min(iu - 0.08, su))
            sv = max(-iv + 0.08, min(iv - 0.08, sv))
            seeds.append((su, sv))

    base_rect = [(-iu, -iv), (iu, -iv), (iu, iv), (-iu, iv)]
    bar_half = 0.0115  # 23mm crisp muntin bars!
    for idx, (si_u, si_v) in enumerate(seeds):
        cell = list(base_rect)
        for jdx, (sj_u, sj_v) in enumerate(seeds):
            if idx == jdx:
                continue
            nx = sj_u - si_u
            ny = sj_v - si_v
            ln = math.hypot(nx, ny)
            if ln < 1e-6:
                continue
            nx /= ln
            ny /= ln
            mid_u = 0.5 * (si_u + sj_u)
            mid_v = 0.5 * (si_v + sj_v)
            d = nx * mid_u + ny * mid_v
            cell = clip_poly_halfplane(cell, nx, ny, d)
            if len(cell) < 3:
                break
        if len(cell) < 3:
            continue
        # Inset every edge of cell inward by bar_half
        hole = list(cell)
        nc = len(cell)
        for k in range(nc):
            x0, y0 = cell[k]
            x1, y1 = cell[(k + 1) % nc]
            ex, ey = x1 - x0, y1 - y0
            el = math.hypot(ex, ey)
            if el < 1e-6:
                continue
            # Outward normal for CCW polygon is (ey/el, -ex/el)
            onx, ony = ey / el, -ex / el
            d_edge = onx * x0 + ony * y0
            hole = clip_poly_halfplane(hole, onx, ony, d_edge - bar_half)
        area_h, _ = poly_area_and_centroid(hole)
        if len(hole) >= 3 and area_h > 0.0012:
            add_annulus_3d_cell(bm_ice, cell, hole, half_x=0.016)
        else:
            # Tiny sliver becomes solid wood knot
            Cf = [bm_ice.verts.new((0.016, u, v)) for (u, v) in cell]
            Cb = [bm_ice.verts.new((-0.016, u, v)) for (u, v) in cell]
            bm_ice.faces.new(Cf)
            bm_ice.faces.new(list(reversed(Cb)))

    bmesh.ops.recalc_face_normals(bm_ice, faces=bm_ice.faces)
    m_ice = bpy.data.meshes.new("YZ_Win_IceCrack_M")
    bm_ice.to_mesh(m_ice)
    bm_ice.free()
    obj_ice = link_obj("YZ_Win_IceCrack", m_ice, coll, mats["trim_walnut"], loc=win_center)

    # 2. YZ_Win_Begonia: 江南海棠步步锦漏窗
    bm_beg = bmesh.new()
    for pos, sz in (((0, 0, -half_v + 0.018), (0.042, half_u * 2, 0.036)),
                    ((0, 0, half_v - 0.018), (0.042, half_u * 2, 0.036)),
                    ((0, -half_u + 0.018, 0), (0.042, 0.036, half_v * 2)),
                    ((0, half_u - 0.018, 0), (0.042, 0.036, half_v * 2))):
        add_bevel_box_bm(bm_beg, pos, sz, bevel=0.002)
    # Central quatrefoil Begonia blossom ring (海棠四瓣花心)
    lobe_centers = [(0, 0.16), (0, -0.16), (0.20, 0), (-0.20, 0)]
    beg_pts = []
    for s in range(64):
        ang = 2 * math.pi * s / 64
        # 4-lobed begonia polar curve
        r = 0.36 + 0.085 * math.cos(4 * ang)
        beg_pts.append((r * 1.12 * math.cos(ang), r * math.sin(ang)))
    for s in range(64):
        u0, v0 = beg_pts[s]
        u1, v1 = beg_pts[(s + 1) % 64]
        add_cylinder_bm(bm_beg, (0, u0, v0), (0, u1, v1), 0.016, 0.016, segs=8, smooth=False)
    # 步步锦 orthogonal stepped lattice bars
    bars = [
        # Cardinal ties from outer frame to begonia medallion
        ((0, -iu, 0), (0, -0.46, 0)), ((0, 0.46, 0), (0, iu, 0)),
        ((0, 0, -iv), (0, 0, -0.44)), ((0, 0, 0.44), (0, 0, iv)),
        # Stepped corner fretwork (步步锦)
        ((0, -0.62, -iv), (0, -0.62, -0.26)), ((0, -iu, -0.26), (0, -0.34, -0.26)), ((0, -0.34, -0.26), (0, -0.34, -0.52)),
        ((0, 0.62, -iv), (0, 0.62, -0.26)), ((0, 0.34, -0.26), (0, iu, -0.26)), ((0, 0.34, -0.26), (0, 0.34, -0.52)),
        ((0, -0.62, 0.26), (0, -0.62, iv)), ((0, -iu, 0.26), (0, -0.34, 0.26)), ((0, -0.34, 0.26), (0, -0.34, 0.52)),
        ((0, 0.62, 0.26), (0, 0.62, iv)), ((0, 0.34, 0.26), (0, iu, 0.26)), ((0, 0.34, 0.26), (0, 0.34, 0.52)),
        # Secondary outer frame rectangles
        ((0, -0.80, -0.52), (0, -0.34, -0.52)), ((0, 0.34, -0.52), (0, 0.80, -0.52)),
        ((0, -0.80, 0.52), (0, -0.34, 0.52)), ((0, 0.34, 0.52), (0, 0.80, 0.52)),
        ((0, -0.80, -0.52), (0, -0.80, -0.26)), ((0, 0.80, -0.52), (0, 0.80, -0.26)),
        ((0, -0.80, 0.26), (0, -0.80, 0.52)), ((0, 0.80, 0.26), (0, 0.80, 0.52)),
    ]
    for p0, p1 in bars:
        mid = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5)
        du = abs(p1[1] - p0[1]) + 0.024
        dv = abs(p1[2] - p0[2]) + 0.024
        add_bevel_box_bm(bm_beg, mid, (0.032, du, dv), bevel=0.002)
    bmesh.ops.recalc_face_normals(bm_beg, faces=bm_beg.faces)
    m_beg = bpy.data.meshes.new("YZ_Win_Begonia_M")
    bm_beg.to_mesh(m_beg)
    bm_beg.free()
    obj_beg = link_obj("YZ_Win_Begonia", m_beg, coll, mats["trim_walnut"], loc=win_center)

    # 3. YZ_Win_SongLattice: 宋式直棂支摘窗 (Dense vertical mullions + propped upper awning sash!)
    bm_song = bmesh.new()
    for pos, sz in (((0, 0, -half_v + 0.018), (0.042, half_u * 2, 0.036)),
                    ((0, 0, half_v - 0.018), (0.042, half_u * 2, 0.036)),
                    ((0, -half_u + 0.018, 0), (0.042, 0.036, half_v * 2)),
                    ((0, half_u - 0.018, 0), (0.042, 0.036, half_v * 2)),
                    ((0, 0, 0.14), (0.042, half_u * 2, 0.038)),   # 腰串 horizontal transom
                    ((0, 0, -half_v * 0.42), (0.024, half_u * 2, 0.018))):
        add_bevel_box_bm(bm_song, pos, sz, bevel=0.002)
    # Lower fixed dense Song vertical mullions (直棂)
    n_bars = 25
    for b in range(n_bars):
        bu = -iu + (b + 0.5) * (2 * iu / n_bars)
        add_bevel_box_bm(bm_song, (0, bu, (-iv + 0.14) * 0.5), (0.026, 0.015, 0.14 - (-iv)), bevel=0.0015)
    # Upper propped-open 支窗 sash (hinged at top v = iv, tilted outward toward -X by 26 degrees!)
    tmp_top = bmesh.new()
    top_h = iv - 0.16
    add_bevel_box_bm(tmp_top, (0, 0, -top_h * 0.5), (0.030, iu * 1.96, 0.028), bevel=0.002)
    add_bevel_box_bm(tmp_top, (0, 0, -top_h + 0.015), (0.030, iu * 1.96, 0.028), bevel=0.002)
    for b in range(n_bars):
        bu = -iu + (b + 0.5) * (2 * iu / n_bars)
        add_bevel_box_bm(tmp_top, (0, bu, -top_h * 0.5), (0.020, 0.013, top_h), bevel=0.001)
    bmesh.ops.rotate(tmp_top, matrix=Euler((0, math.radians(26), 0)).to_matrix(), verts=tmp_top.verts)
    bmesh.ops.translate(tmp_top, vec=(0, 0, iv), verts=tmp_top.verts)
    vmap = {v: bm_song.verts.new(v.co) for v in tmp_top.verts}
    for f in tmp_top.faces:
        bm_song.faces.new([vmap[v] for v in f.verts])
    tmp_top.free()
    # Two slender prop rods (支竿)
    for sy in (-0.65, 0.65):
        add_cylinder_bm(bm_song, (0, sy, 0.16), (-0.26, sy, 0.24), 0.008, 0.008, segs=8, smooth=True)
    bmesh.ops.recalc_face_normals(bm_song, faces=bm_song.faces)
    m_song = bpy.data.meshes.new("YZ_Win_SongLattice_M")
    bm_song.to_mesh(m_song)
    bm_song.free()
    obj_song = link_obj("YZ_Win_SongLattice", m_song, coll, mats["trim_walnut"], loc=win_center)

    return obj_ice, obj_beg, obj_song


# ---------------------------------------------------------------------------
# 4. SONG DYNASTY PINGTOUAN PAINTING TABLE (宋式夹头榫平头画案 · 5 Explodable Sub-Meshes)
# ---------------------------------------------------------------------------
def build_song_table(coll, mats):
    fz = 0.08
    root = bpy.data.objects.new("YZ_SongTable_Root", None)
    coll.objects.link(root)
    root.location = (-0.42, 0.12, fz)

    W, D, H = 1.72, 0.72, 0.80

    # Part 01: 攒边打槽平头案面 (Mitered Frame + Floating Burl Center Panel)
    bm1 = bmesh.new()
    frame_w = 0.085
    top_z = H - 0.021
    # Front & Back long rails (大边)
    add_bevel_box_bm(bm1, (0, -D * 0.5 + frame_w * 0.5, top_z), (W, frame_w, 0.042), bevel=0.004, mat_idx=0)
    add_bevel_box_bm(bm1, (0, D * 0.5 - frame_w * 0.5, top_z), (W, frame_w, 0.042), bevel=0.004, mat_idx=0)
    # Left & Right end cleats (抹头) with exposed tenon nubs
    add_bevel_box_bm(bm1, (-W * 0.5 + frame_w * 0.5, 0, top_z), (frame_w, D - frame_w * 2, 0.042), bevel=0.003, mat_idx=0)
    add_bevel_box_bm(bm1, (W * 0.5 - frame_w * 0.5, 0, top_z), (frame_w, D - frame_w * 2, 0.042), bevel=0.003, mat_idx=0)
    # Subtle stepped 冰盘沿 underside molding
    add_bevel_box_bm(bm1, (0, 0, H - 0.044), (W - 0.018, D - 0.018, 0.010), bevel=0.003, mat_idx=0)
    # Floating golden-nanmu burl center panel (面心独板)
    add_bevel_box_bm(bm1, (0, 0, top_z + 0.001), (W - frame_w * 2 + 0.004, D - frame_w * 2 + 0.004, 0.036), bevel=0.002, mat_idx=1)
    m1 = bpy.data.meshes.new("YZ_SongTable_01_TopPanel_M")
    bm1.to_mesh(m1)
    bm1.free()
    m1.materials.append(mats["wood_song_nanmu"])
    m1.materials.append(mats["wood_song_burl"])
    link_obj("YZ_SongTable_01_TopPanel", m1, coll, parent=root)

    # Part 02: 鸠尾穿带与托角榫木 (3 Transverse Dovetail Battens under tabletop)
    bm2 = bmesh.new()
    for bx in (-0.48, 0.0, 0.48):
        add_bevel_box_bm(bm2, (bx, 0, H - 0.062), (0.052, D - 0.14, 0.032), bevel=0.002, mat_idx=0)
        # Exposed dovetail tenon ends
        add_bevel_box_bm(bm2, (bx, 0, H - 0.048), (0.036, D - 0.09, 0.016), bevel=0.001, mat_idx=1)
    m2 = bpy.data.meshes.new("YZ_SongTable_02_SupportBars_M")
    bm2.to_mesh(m2)
    bm2.free()
    m2.materials.append(mats["wood_song_nanmu"])
    m2.materials.append(mats["wood_tenon_raw"])
    link_obj("YZ_SongTable_02_SupportBars", m2, coll, parent=root)

    # Part 03: 卷云刀牙板与牙头 (Front & Back Cloud-Carved Apron Boards that slot into Split Legs!)
    bm3 = bmesh.new()
    for sy in (-0.255, 0.255):
        # Main upper apron beam (牙条: x in [-0.76, +0.76], z in [0.685, 0.755])
        add_bevel_box_bm(bm3, (0, sy, 0.722), (1.54, 0.020, 0.068), bevel=0.002, mat_idx=0)
        # Carved 刀牙头 cloud spandrels flanking each leg at x = ±0.69
        for sx in (-1.0, 1.0):
            # Outer & inner cusped spandrel wings
            add_bevel_box_bm(bm3, (sx * 0.61, sy, 0.665), (0.19, 0.020, 0.058), bevel=0.004, mat_idx=0)
            add_bevel_box_bm(bm3, (sx * 0.56, sy, 0.635), (0.09, 0.018, 0.036), bevel=0.004, mat_idx=0)
            # Tenon tongue where apron passes right through the leg's split slot (夹头榫嵌槽段)
            add_bevel_box_bm(bm3, (sx * 0.72, sy, 0.705), (0.085, 0.018, 0.092), bevel=0.001, mat_idx=1)
    m3 = bpy.data.meshes.new("YZ_SongTable_03_ApronSpandrels_M")
    bm3.to_mesh(m3)
    bm3.free()
    m3.materials.append(mats["wood_song_nanmu"])
    m3.materials.append(mats["wood_tenon_raw"])
    link_obj("YZ_SongTable_03_ApronSpandrels", m3, coll, parent=root)

    # Part 04: 四根侧脚圆材夹头榫腿足 (4 Splayed Legs with REAL Split-Top Slots & Twin Tenon Tongues!)
    bm4 = bmesh.new()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            top_pt = Vector((sx * 0.72, sy * 0.255, 0.64))
            bot_pt = Vector((sx * 0.748, sy * 0.272, 0.0))  # Authentic Song 侧脚 outward splay!
            add_cylinder_bm(bm4, bot_pt, top_pt, 0.029, 0.032, segs=20, smooth=True, mat_idx=0)
            # Subtle brass foot ferrule pad
            add_cylinder_bm(bm4, bot_pt, bot_pt + Vector((0, 0, 0.022)), 0.030, 0.030, segs=20, smooth=True, mat_idx=0)
            # Split-top cheeks (夹头双颊 leaving an open 20mm Y-slot in the middle for the apron!)
            for cheek_s in (-1.0, 1.0):
                cy = sy * 0.255 + cheek_s * 0.021
                add_bevel_box_bm(bm4, (sx * 0.72, cy, 0.700), (0.058, 0.018, 0.125), bevel=0.002, mat_idx=0)
                # Protruding twin mortise tenon pins (长短双榫舌 plugging into underside of TopPanel!)
                add_bevel_box_bm(bm4, (sx * 0.72, cy, 0.782), (0.034, 0.014, 0.042), bevel=0.001, mat_idx=1)
    m4 = bpy.data.meshes.new("YZ_SongTable_04_SplitTopLegs_M")
    bm4.to_mesh(m4)
    bm4.free()
    m4.materials.append(mats["wood_song_nanmu"])
    m4.materials.append(mats["wood_tenon_raw"])
    link_obj("YZ_SongTable_04_SplitTopLegs", m4, coll, parent=root)

    # Part 05: 椭圆直榫双横枨 (Side Double Stretchers + Vertical 矮老 Struts with Exposed Tenon Ends)
    bm5 = bmesh.new()
    for sx in (-1.0, 1.0):
        lx = sx * 0.736
        for sz in (0.24, 0.38):
            add_bevel_box_bm(bm5, (lx, 0, sz), (0.026, 0.49, 0.030), bevel=0.004, mat_idx=0)
            # Exposed straight tenon tongues at front & back ends (直榫榫舌)
            for end_s in (-1.0, 1.0):
                add_bevel_box_bm(bm5, (lx, end_s * 0.262, sz), (0.016, 0.044, 0.018), bevel=0.001, mat_idx=1)
        # Central short vertical strut (卡子花 / 双环矮老) between the two stretchers
        add_bevel_box_bm(bm5, (lx, 0, 0.31), (0.022, 0.042, 0.115), bevel=0.003, mat_idx=0)
    m5 = bpy.data.meshes.new("YZ_SongTable_05_SideStretchers_M")
    bm5.to_mesh(m5)
    bm5.free()
    m5.materials.append(mats["wood_song_nanmu"])
    m5.materials.append(mats["wood_tenon_raw"])
    link_obj("YZ_SongTable_05_SideStretchers", m5, coll, parent=root)

    return root


# ---------------------------------------------------------------------------
# 5. MING DYNASTY HUANGHUALI QUANYI HORSESHOE CHAIR (明式黄花梨圈椅 · 5 Sub-Meshes)
# ---------------------------------------------------------------------------
def build_ming_chair(coll, mats):
    fz = 0.08
    root = bpy.data.objects.new("YZ_MingChair_Root", None)
    coll.objects.link(root)
    # Placed slightly pulled out & angled beside/behind the Song table so its full silhouette shines and explodes cleanly!
    root.location = (0.36, 0.78, fz)
    root.rotation_euler = (0, 0, math.radians(-28.0))

    seat_w, seat_d, seat_z = 0.58, 0.46, 0.46

    # Part 01: 五接楔钉榫椅圈 · “天圆” (Continuous Sweeping Horseshoe Crest Rail + Out-turned Hooks)
    bm1 = bmesh.new()
    n_pts = 44
    crest_pts = []
    for i in range(n_pts + 1):
        # Angle from front-left (-198 deg) around back (+90 deg) to front-right (-342 / +18 deg)
        # In chair local: +Y is BACK of chair, -Y is FRONT of chair!
        u = (i / n_pts) * 2.0 - 1.0  # -1 (left armrest tip) -> 0 (back apex) -> +1 (right armrest tip)
        ang = u * math.radians(118.0)  # 0 at +Y back!
        rx = 0.305 + 0.035 * (abs(u) ** 2.2)
        ry = 0.235
        px = rx * math.sin(ang)
        py = ry * math.cos(ang)
        # Height slopes gracefully from z=0.95 at back (u=0) down to z=0.685 at front armrests (|u|=1)
        pz = 0.955 - 0.270 * (abs(u) ** 1.55)
        # Flared out-turned 明式出头扶手回钩 at tips!
        if abs(u) > 0.88:
            flare = (abs(u) - 0.88) / 0.12
            px += math.copysign(0.038 * (flare ** 1.4), u)
            py -= 0.035 * flare
            pz -= 0.012 * flare
        crest_pts.append(Vector((px, py, pz)))

    for i in range(n_pts):
        # 楔钉榫 scarf joint brass/raw-wood seam bands at u ≈ ±0.38, ±0.74
        u_mid = ((i + 0.5) / n_pts) * 2.0 - 1.0
        is_joint = any(abs(abs(u_mid) - jpos) < 0.025 for jpos in (0.38, 0.74))
        add_cylinder_bm(bm1, crest_pts[i], crest_pts[i + 1], 0.0185, 0.0185, segs=16, smooth=True, mat_idx=1 if is_joint else 0)
    # Rounded end caps
    for end_pt in (crest_pts[0], crest_pts[-1]):
        tmp = bmesh.new()
        bmesh.ops.create_uvsphere(tmp, u_segments=12, v_segments=8, radius=0.019)
        bmesh.ops.translate(tmp, vec=end_pt, verts=tmp.verts)
        vmap = {v: bm1.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm1.faces.new([vmap[v] for v in f.verts])
            nf.material_index = 0
            nf.smooth = True
        tmp.free()

    m1 = bpy.data.meshes.new("YZ_MingChair_01_CrestRing_M")
    bm1.to_mesh(m1)
    bm1.free()
    m1.materials.append(mats["wood_huanghuali"])
    m1.materials.append(mats["wood_tenon_raw"])
    link_obj("YZ_MingChair_01_CrestRing", m1, coll, parent=root)

    # Part 02: S形三弯如意云头靠背独板 (Ergonomic S-Curved Back Splat with Tenon Ends)
    bm2 = bmesh.new()
    segs_s = 18
    splat_w = 0.106
    splat_t = 0.013
    s_rings = []
    for k in range(segs_s + 1):
        t = k / segs_s
        zz = seat_z + 0.01 + t * (0.945 - seat_z - 0.01)
        # S-curve along Y: curves forward at lumbar, then gently back at shoulders
        yy = 0.215 - 0.032 * math.sin(t * math.pi * 1.15) + 0.020 * (t ** 2)
        ww = splat_w * (1.0 - 0.08 * math.sin(t * math.pi))
        row = [
            bm2.verts.new((-ww * 0.5, yy - splat_t * 0.5, zz)),
            bm2.verts.new((ww * 0.5, yy - splat_t * 0.5, zz)),
            bm2.verts.new((ww * 0.5, yy + splat_t * 0.5, zz)),
            bm2.verts.new((-ww * 0.5, yy + splat_t * 0.5, zz)),
        ]
        s_rings.append(row)
    for k in range(segs_s):
        a, b = s_rings[k], s_rings[k + 1]
        for q in ((a[0], a[1], b[1], b[0]), (a[1], a[2], b[2], b[1]), (a[2], a[3], b[3], b[2]), (a[3], a[0], b[0], b[3])):
            f = bm2.faces.new(q)
            f.material_index = 0
            f.smooth = True
    # Carved 如意云头 medallion plaque at upper-middle back splat
    add_bevel_box_bm(bm2, (0, 0.200, 0.78), (0.062, 0.018, 0.075), bevel=0.008, mat_idx=2)
    # Bottom & top exposed tenon tongues (上下榫舌)
    add_bevel_box_bm(bm2, (0, 0.215, seat_z - 0.008), (0.052, 0.010, 0.032), bevel=0.001, mat_idx=1)
    add_bevel_box_bm(bm2, (0, 0.232, 0.950), (0.048, 0.010, 0.026), bevel=0.001, mat_idx=1)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    m2 = bpy.data.meshes.new("YZ_MingChair_02_SBackSplat_M")
    bm2.to_mesh(m2)
    bm2.free()
    m2.materials.append(mats["wood_huanghuali"])
    m2.materials.append(mats["wood_tenon_raw"])
    m2.materials.append(mats["brass_brushed"])
    link_obj("YZ_MingChair_02_SBackSplat", m2, coll, parent=root)

    # Part 03: 鹅脖、镰刀把联帮棍与后上立柱 (Upper Posts & Spindles with Top/Bottom Tenons)
    bm3 = bmesh.new()
    for sx in (-1.0, 1.0):
        # Rear upper posts (后立柱上段: z = seat_z .. 0.875)
        add_cylinder_bm(bm3, (sx * 0.235, 0.175, seat_z), (sx * 0.252, 0.182, 0.865), 0.016, 0.015, segs=16, smooth=True, mat_idx=0)
        add_bevel_box_bm(bm3, (sx * 0.252, 0.182, 0.880), (0.016, 0.016, 0.028), bevel=0.001, mat_idx=1)
        # Front S-curved 鹅脖 gooseneck posts (z = seat_z .. 0.695)
        gn0 = Vector((sx * 0.265, -0.185, seat_z))
        gn1 = Vector((sx * 0.292, -0.165, 0.57))
        gn2 = Vector((sx * 0.305, -0.140, 0.692))
        add_cylinder_bm(bm3, gn0, gn1, 0.015, 0.0145, segs=14, smooth=True, mat_idx=0)
        add_cylinder_bm(bm3, gn1, gn2, 0.0145, 0.014, segs=14, smooth=True, mat_idx=0)
        add_bevel_box_bm(bm3, (gn2.x, gn2.y, gn2.z + 0.015), (0.014, 0.014, 0.024), bevel=0.001, mat_idx=1)
        # Side tapered 联帮棍 spindles (z = seat_z .. 0.785)
        sp0 = Vector((sx * 0.275, 0.01, seat_z))
        sp1 = Vector((sx * 0.298, 0.02, 0.782))
        add_cylinder_bm(bm3, sp0, sp1, 0.011, 0.0095, segs=12, smooth=True, mat_idx=0)
        add_bevel_box_bm(bm3, (sp0.x, sp0.y, seat_z - 0.012), (0.011, 0.011, 0.022), bevel=0.001, mat_idx=1)
    m3 = bpy.data.meshes.new("YZ_MingChair_03_PostsAndSpindles_M")
    bm3.to_mesh(m3)
    bm3.free()
    m3.materials.append(mats["wood_huanghuali"])
    m3.materials.append(mats["wood_tenon_raw"])
    link_obj("YZ_MingChair_03_PostsAndSpindles", m3, coll, parent=root)

    # Part 04: 攒边打槽软藤席心座面 · “地方” (Mitered Hardwood Seat Frame + Woven Rattan Mat)
    bm4 = bmesh.new()
    fw = 0.058
    add_bevel_box_bm(bm4, (0, -seat_d * 0.5 + fw * 0.5, seat_z), (seat_w, fw, 0.036), bevel=0.004, mat_idx=0)
    add_bevel_box_bm(bm4, (0, seat_d * 0.5 - fw * 0.5, seat_z), (seat_w, fw, 0.036), bevel=0.004, mat_idx=0)
    add_bevel_box_bm(bm4, (-seat_w * 0.5 + fw * 0.5, 0, seat_z), (fw, seat_d - fw * 2, 0.036), bevel=0.004, mat_idx=0)
    add_bevel_box_bm(bm4, (seat_w * 0.5 - fw * 0.5, 0, seat_z), (fw, seat_d - fw * 2, 0.036), bevel=0.004, mat_idx=0)
    # Woven golden rattan center panel + crisp dark cane trim strip (压藤条)
    add_bevel_box_bm(bm4, (0, 0, seat_z + 0.002), (seat_w - fw * 2 + 0.004, seat_d - fw * 2 + 0.004, 0.028), bevel=0.002, mat_idx=1)
    m4 = bpy.data.meshes.new("YZ_MingChair_04_MiteredSeat_M")
    bm4.to_mesh(m4)
    bm4.free()
    m4.materials.append(mats["wood_huanghuali"])
    m4.materials.append(mats["rattan_seat"])
    link_obj("YZ_MingChair_04_MiteredSeat", m4, coll, parent=root)

    # Part 05: 券口牙子与步步高赶枨下架 (4 Splayed Lower Legs + Shaped Aprons + Stepped Footrest Stretchers!)
    bm5 = bmesh.new()
    legs = [
        ((-0.265, -0.195), (-0.278, -0.206)),
        ((0.265, -0.195), (0.278, -0.206)),
        ((-0.240, 0.180), (-0.252, 0.192)),
        ((0.240, 0.180), (0.252, 0.192)),
    ]
    for (tx, ty), (bx, by) in legs:
        add_cylinder_bm(bm5, (bx, by, 0.0), (tx, ty, seat_z - 0.018), 0.0165, 0.018, segs=16, smooth=True, mat_idx=0)
        # Exposed top leg tenon plugging into seat frame
        add_bevel_box_bm(bm5, (tx, ty, seat_z - 0.004), (0.018, 0.018, 0.028), bevel=0.001, mat_idx=1)

    # 券口牙子 shaped aprons on Front & Sides
    add_bevel_box_bm(bm5, (0, -0.195, seat_z - 0.042), (0.51, 0.014, 0.042), bevel=0.003, mat_idx=0)
    for sx in (-1.0, 1.0):
        add_bevel_box_bm(bm5, (sx * 0.252, -0.195, seat_z - 0.082), (0.048, 0.014, 0.055), bevel=0.003, mat_idx=0)
        add_bevel_box_bm(bm5, (sx * 0.252, -0.008, seat_z - 0.040), (0.014, 0.36, 0.038), bevel=0.003, mat_idx=0)
    add_bevel_box_bm(bm5, (0, 0.180, seat_z - 0.038), (0.47, 0.014, 0.034), bevel=0.002, mat_idx=0)

    # Authentic 步步高赶枨 (Front z=0.095 + Footrest Apron, Sides z=0.155, Back z=0.215!)
    add_cylinder_bm(bm5, (-0.274, -0.203, 0.095), (0.274, -0.203, 0.095), 0.012, 0.012, segs=12, smooth=True, mat_idx=0)
    add_bevel_box_bm(bm5, (0, -0.203, 0.068), (0.46, 0.012, 0.032), bevel=0.002, mat_idx=0)  # 踏脚牙条
    for sx in (-1.0, 1.0):
        add_cylinder_bm(bm5, (sx * 0.270, -0.198, 0.155), (sx * 0.246, 0.186, 0.155), 0.0115, 0.0115, segs=12, smooth=True, mat_idx=0)
    add_cylinder_bm(bm5, (-0.248, 0.188, 0.215), (0.248, 0.188, 0.215), 0.0115, 0.0115, segs=12, smooth=True, mat_idx=0)

    m5 = bpy.data.meshes.new("YZ_MingChair_05_ApronAndStretchers_M")
    bm5.to_mesh(m5)
    bm5.free()
    m5.materials.append(mats["wood_huanghuali"])
    m5.materials.append(mats["wood_tenon_raw"])
    link_obj("YZ_MingChair_05_ApronAndStretchers", m5, coll, parent=root)

    return root


# ---------------------------------------------------------------------------
# 6. SCHOLAR STUDIO PROPS, FOLDING SCREEN, BAMBOO LANTERN & MODERN LOUNGE
# ---------------------------------------------------------------------------
def build_studio_props(coll, mats):
    fz = 0.08
    table_top_z = fz + 0.80

    # A. Tabletop Scholarly Four Treasures & Ru-Kiln Celadon Plum Vase (案头文房清供)
    bm_tp = bmesh.new()
    # 1. Ru-Kiln Celadon Vase (汝窑天青胆瓶) at (-0.98, 0.16, table_top_z)
    vx, vy = -0.96, 0.16
    vase_prof = [(0.042, 0.0), (0.048, 0.015), (0.078, 0.085), (0.068, 0.155), (0.030, 0.225), (0.026, 0.285), (0.033, 0.305)]
    for k in range(len(vase_prof) - 1):
        r0, z0 = vase_prof[k]
        r1, z1 = vase_prof[k + 1]
        add_cylinder_bm(bm_tp, (vx, vy, table_top_z + z0), (vx, vy, table_top_z + z1), r0, r1, segs=24, smooth=True, mat_idx=0)
    # Sculptural crooked plum branch & white blossoms
    b_pts = [
        Vector((vx, vy, table_top_z + 0.28)),
        Vector((vx + 0.05, vy - 0.02, table_top_z + 0.38)),
        Vector((vx + 0.16, vy - 0.05, table_top_z + 0.45)),
        Vector((vx + 0.26, vy - 0.02, table_top_z + 0.49)),
    ]
    for k in range(len(b_pts) - 1):
        add_cylinder_bm(bm_tp, b_pts[k], b_pts[k + 1], 0.006 - k * 0.0012, 0.005 - k * 0.0012, segs=8, smooth=True, mat_idx=1)
    twig = [b_pts[1], Vector((vx - 0.04, vy + 0.04, table_top_z + 0.46)), Vector((vx - 0.10, vy + 0.06, table_top_z + 0.52))]
    for k in range(len(twig) - 1):
        add_cylinder_bm(bm_tp, twig[k], twig[k + 1], 0.004, 0.003, segs=8, smooth=True, mat_idx=1)
    for bl_pt in (b_pts[2], b_pts[3], twig[1], twig[2], b_pts[2] + Vector((0.04, 0.02, 0.025))):
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=0.014)
        bmesh.ops.translate(tmp, vec=bl_pt, verts=tmp.verts)
        vmap = {v: bm_tp.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm_tp.faces.new([vmap[v] for v in f.verts])
            nf.material_index = 2
            nf.smooth = True
        tmp.free()

    # 2. Unrolled Xuan-Paper Handscroll (宣纸青绿手卷) + Brass Paperweight + Duan Inkstone + Cinnabar Seal
    sx, sy = -0.34, 0.06
    add_bevel_box_bm(bm_tp, (sx, sy, table_top_z + 0.003), (0.64, 0.30, 0.004), bevel=0.0008, mat_idx=4)  # Silk brocade mount
    add_bevel_box_bm(bm_tp, (sx, sy, table_top_z + 0.0055), (0.54, 0.25, 0.003), bevel=0.0005, mat_idx=3)  # Xuan paper
    add_cylinder_bm(bm_tp, (sx - 0.33, sy - 0.16, table_top_z + 0.014), (sx - 0.33, sy + 0.16, table_top_z + 0.014), 0.014, 0.014, segs=16, smooth=True, mat_idx=3)
    add_cylinder_bm(bm_tp, (sx + 0.32, sy - 0.16, table_top_z + 0.009), (sx + 0.32, sy + 0.16, table_top_z + 0.009), 0.009, 0.009, segs=16, smooth=True, mat_idx=1)
    # Brass鎮纸 paperweight & Cinnabar 印章
    add_bevel_box_bm(bm_tp, (sx + 0.16, sy + 0.06, table_top_z + 0.013), (0.024, 0.16, 0.012), bevel=0.002, mat_idx=5)
    add_bevel_box_bm(bm_tp, (sx - 0.18, sy - 0.06, table_top_z + 0.024), (0.028, 0.028, 0.036), bevel=0.003, mat_idx=7)
    # Duan Inkstone (端砚) + Bronze Boshan Incense Burner (博山炉)
    add_bevel_box_bm(bm_tp, (0.14, 0.04, table_top_z + 0.014), (0.13, 0.18, 0.024), bevel=0.005, mat_idx=6)
    add_cylinder_bm(bm_tp, (0.26, 0.22, table_top_z), (0.26, 0.22, table_top_z + 0.065), 0.040, 0.046, segs=18, smooth=True, mat_idx=5)
    add_cylinder_bm(bm_tp, (0.26, 0.22, table_top_z + 0.065), (0.26, 0.22, table_top_z + 0.115), 0.044, 0.008, segs=18, smooth=True, mat_idx=5)

    m_tp = bpy.data.meshes.new("YZ_TableDecor_Props_M")
    bm_tp.to_mesh(m_tp)
    bm_tp.free()
    for mk in ("ru_celadon", "plum_branch", "plum_blossom", "xuan_scroll", "silk_cyan", "brass_brushed", "inkstone", "cinnabar"):
        m_tp.materials.append(mats[mk])
    link_obj("YZ_TableDecor_Props", m_tp, coll)

    # B. Song-Ming Asymmetrical Duobaoge Curio Shelf (博古多宝格) against North Wall (x = -1.32, y = 1.86)
    bm_bg = bmesh.new()
    gx, gy = -1.32, 1.86
    gw, gd, gh = 1.08, 0.30, 1.96
    post_t = 0.028
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            add_bevel_box_bm(bm_bg, (gx + sx * (gw * 0.5 - post_t * 0.5), gy + sy * (gd * 0.5 - post_t * 0.5), fz + gh * 0.5), (post_t, post_t, gh), bevel=0.002, mat_idx=0)
    # Horizontal stepped shelves & asymmetrical vertical dividers (错落博古格)
    for sz in (0.12, 0.56, 1.04, 1.48, gh - 0.015):
        add_bevel_box_bm(bm_bg, (gx, gy, fz + sz), (gw, gd, 0.022), bevel=0.002, mat_idx=0)
    # Bottom cabinet doors
    add_bevel_box_bm(bm_bg, (gx - 0.26, gy - gd * 0.42, fz + 0.34), (0.50, 0.018, 0.41), bevel=0.003, mat_idx=1)
    add_bevel_box_bm(bm_bg, (gx + 0.26, gy - gd * 0.42, fz + 0.34), (0.50, 0.018, 0.41), bevel=0.003, mat_idx=1)
    add_cylinder_bm(bm_bg, (gx, gy - gd * 0.44, fz + 0.34), (gx, gy - gd * 0.45, fz + 0.34), 0.036, 0.036, segs=20, smooth=False, mat_idx=2)
    # Asymmetrical dividers
    for dx, z0, z1 in ((-0.12, 0.56, 1.04), (0.18, 1.04, 1.48), (-0.20, 1.48, gh - 0.015)):
        add_bevel_box_bm(bm_bg, (gx + dx, gy, fz + (z0 + z1) * 0.5), (0.020, gd - 0.02, z1 - z0), bevel=0.002, mat_idx=0)
    # Curio artifacts on shelves: Celadon bowl, stack of ancient 《长物志》 thread-bound books, jade bi-disc
    add_cylinder_bm(bm_bg, (gx - 0.32, gy, fz + 1.05), (gx - 0.32, gy, fz + 1.15), 0.045, 0.095, segs=20, smooth=True, mat_idx=3)
    for bk in range(4):
        add_bevel_box_bm(bm_bg, (gx + 0.22, gy, fz + 0.585 + bk * 0.030), (0.24, 0.17, 0.026), bevel=0.002, mat_idx=4)
    # Jade Bi disc on stand
    add_bevel_box_bm(bm_bg, (gx - 0.10, gy, fz + 1.505), (0.14, 0.06, 0.028), bevel=0.002, mat_idx=0)
    add_cylinder_bm(bm_bg, (gx - 0.10, gy - 0.01, fz + 1.63), (gx - 0.10, gy + 0.01, fz + 1.63), 0.105, 0.105, segs=28, smooth=True, mat_idx=3)

    m_bg = bpy.data.meshes.new("YZ_Duobaoge_Shelf_M")
    bm_bg.to_mesh(m_bg)
    bm_bg.free()
    for mk in ("trim_walnut", "wood_song_nanmu", "brass_brushed", "ru_celadon", "silk_cyan"):
        m_bg.materials.append(mats[mk])
    link_obj("YZ_Duobaoge_Shelf", m_bg, coll)

    # C. Hanging Classical Landscape Scroll Painting on North Wall (x = -0.05, y = 2.02, z = 1.82)
    bm_sc = bmesh.new()
    add_bevel_box_bm(bm_sc, (-0.05, 2.025, 1.82), (0.68, 0.012, 1.24), bevel=0.002, mat_idx=0)
    add_bevel_box_bm(bm_sc, (-0.05, 2.018, 1.84), (0.54, 0.008, 0.92), bevel=0.001, mat_idx=1)
    add_bevel_box_bm(bm_sc, (0.16, 2.013, 1.50), (0.036, 0.004, 0.036), bevel=0.001, mat_idx=2)  # Red seal
    add_cylinder_bm(bm_sc, (-0.43, 2.018, 1.19), (0.33, 2.018, 1.19), 0.016, 0.016, segs=16, smooth=True, mat_idx=3)
    m_sc = bpy.data.meshes.new("YZ_Hanging_Scroll_M")
    bm_sc.to_mesh(m_sc)
    bm_sc.free()
    for mk in ("silk_cyan", "xuan_scroll", "cinnabar", "trim_walnut"):
        m_sc.materials.append(mats[mk])
    link_obj("YZ_Hanging_Scroll", m_sc, coll)

    # D. Three-Panel Translucent Silk Folding Screen (三扇素绢山水折屏 · Hollow Frame + Exposed Silk!)
    bm_scr = bmesh.new()
    panel_w, panel_h = 0.46, 1.78
    st_w = 0.028
    panel_configs = [
        (-panel_w + 0.015, 0.07, math.radians(20)),
        (0.0, 0.0, math.radians(-10)),
        (panel_w - 0.015, 0.06, math.radians(22)),
    ]
    for idx_p, (px, py, rot_z) in enumerate(panel_configs):
        tmp = bmesh.new()
        # Left & right vertical stiles (立挺)
        add_bevel_box_bm(tmp, (-panel_w * 0.5 + st_w * 0.5, 0, panel_h * 0.5), (st_w, 0.026, panel_h), bevel=0.003, mat_idx=0)
        add_bevel_box_bm(tmp, (panel_w * 0.5 - st_w * 0.5, 0, panel_h * 0.5), (st_w, 0.026, panel_h), bevel=0.003, mat_idx=0)
        # Top rail, upper lattice bar, lower dado rail & solid bottom kickboard (绦环板)
        add_bevel_box_bm(tmp, (0, 0, panel_h - st_w * 0.5), (panel_w - st_w * 2, 0.026, st_w), bevel=0.002, mat_idx=0)
        add_bevel_box_bm(tmp, (0, 0, 0.36), (panel_w - st_w * 2, 0.026, 0.024), bevel=0.002, mat_idx=0)
        add_bevel_box_bm(tmp, (0, 0, 0.08), (panel_w - st_w * 2, 0.026, 0.028), bevel=0.002, mat_idx=0)
        add_bevel_box_bm(tmp, (0, 0, 0.22), (panel_w - st_w * 2, 0.016, 0.25), bevel=0.002, mat_idx=2)
        # Exposed bright translucent Xuan-silk center canvas (z = 0.372 .. panel_h - st_w)
        silk_h = (panel_h - st_w) - 0.372
        silk_cz = 0.372 + silk_h * 0.5
        add_bevel_box_bm(tmp, (0, 0, silk_cz), (panel_w - st_w * 2 + 0.004, 0.008, silk_h), bevel=0.001, mat_idx=1)
        # Subtle misty mountain silhouette & red seal accent on silk
        mtn_h = 0.22 + 0.09 * idx_p
        add_bevel_box_bm(tmp, (0, -0.005, 0.372 + mtn_h * 0.5), (panel_w - st_w * 2 - 0.02, 0.003, mtn_h), bevel=0.001, mat_idx=3)
        bmesh.ops.rotate(tmp, matrix=Euler((0, 0, rot_z)).to_matrix(), verts=tmp.verts)
        bmesh.ops.translate(tmp, vec=(px, py, 0), verts=tmp.verts)
        vmap = {v: bm_scr.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm_scr.faces.new([vmap[v] for v in f.verts])
            nf.material_index = f.material_index
        tmp.free()
    m_scr = bpy.data.meshes.new("YZ_Screen_Folding_M")
    bm_scr.to_mesh(m_scr)
    bm_scr.free()
    m_scr.materials.append(mats["trim_walnut"])
    m_scr.materials.append(mats["screen_silk"])
    m_scr.materials.append(mats["wood_song_nanmu"])
    m_scr.materials.append(mats["silk_cyan"])
    link_obj("YZ_Screen_Folding", m_scr, coll, loc=(1.28, 1.24, fz), rot=(0, 0, math.radians(-36)))

    # E. Intangible-Heritage Bamboo-Woven Floor Palace Lantern (非遗竹编落地宫灯)
    bm_lan = bmesh.new()
    # Slender tripod walnut stand
    for k in range(3):
        ang = 2 * math.pi * k / 3 + 0.4
        add_cylinder_bm(bm_lan, (0.18 * math.cos(ang), 0.18 * math.sin(ang), 0.0),
                        (0.05 * math.cos(ang), 0.05 * math.sin(ang), 1.02), 0.013, 0.010, segs=12, smooth=True, mat_idx=0)
    add_cylinder_bm(bm_lan, (0, 0, 0.45), (0, 0, 1.06), 0.012, 0.012, segs=12, smooth=True, mat_idx=0)
    add_cylinder_bm(bm_lan, (0, 0, 1.02), (0, 0, 1.05), 0.11, 0.11, segs=24, smooth=True, mat_idx=0)
    add_cylinder_bm(bm_lan, (0, 0, 1.48), (0, 0, 1.51), 0.10, 0.08, segs=24, smooth=True, mat_idx=0)
    # Glowing inner warm silk core
    add_cylinder_bm(bm_lan, (0, 0, 1.06), (0, 0, 1.47), 0.085, 0.082, segs=24, smooth=True, mat_idx=2)
    # Woven bamboo outer ribs (20 curved meridian ribs + 5 horizontal bamboo rings)
    for r_idx in range(20):
        ang = 2 * math.pi * r_idx / 20
        ca, sa = math.cos(ang), math.sin(ang)
        pts_r = []
        for s in range(9):
            t = s / 8
            zz = 1.04 + t * 0.45
            rad = 0.105 + 0.068 * math.sin(t * math.pi)
            pts_r.append(Vector((rad * ca, rad * sa, zz)))
        for s in range(8):
            add_cylinder_bm(bm_lan, pts_r[s], pts_r[s + 1], 0.0042, 0.0042, segs=6, smooth=True, mat_idx=1)
    for hz in (1.13, 1.265, 1.40):
        t = (hz - 1.04) / 0.45
        rad = 0.105 + 0.068 * math.sin(t * math.pi)
        for s in range(24):
            a0 = 2 * math.pi * s / 24
            a1 = 2 * math.pi * (s + 1) / 24
            add_cylinder_bm(bm_lan, (rad * math.cos(a0), rad * math.sin(a0), hz),
                            (rad * math.cos(a1), rad * math.sin(a1), hz), 0.004, 0.004, segs=6, smooth=True, mat_idx=1)
    m_lan = bpy.data.meshes.new("YZ_Lantern_Bamboo_M")
    bm_lan.to_mesh(m_lan)
    bm_lan.free()
    m_lan.materials.append(mats["trim_walnut"])
    m_lan.materials.append(mats["bamboo_weave"])
    m_lan.materials.append(mats["lantern_core"])
    link_obj("YZ_Lantern_Bamboo", m_lan, coll, loc=(-1.72, 1.46, fz))

    # F. Contemporary Minimalist Linen Lounge Accent & Woven Rug ("今居" Modern Contrast Zone!)
    bm_mod = bmesh.new()
    # Circular woven sisal rug under lounge + tea corner
    add_cylinder_bm(bm_mod, (0.95, -0.82, 0.0), (0.95, -0.82, 0.012), 1.08, 1.08, segs=64, smooth=False, mat_idx=0)
    # Contemporary low-profile oak & linen accent chair at (1.18, -0.88) facing Song study
    cx, cy = 1.18, -0.88
    tmp_c = bmesh.new()
    # Seat cushion & curved backrest in warm oatmeal linen
    add_bevel_box_bm(tmp_c, (0, 0, 0.34), (0.68, 0.64, 0.13), bevel=0.035, mat_idx=1)
    add_bevel_box_bm(tmp_c, (0, 0.24, 0.60), (0.66, 0.14, 0.40), bevel=0.040, mat_idx=1)
    # Low solid walnut frame & legs
    add_bevel_box_bm(tmp_c, (0, 0, 0.24), (0.70, 0.66, 0.045), bevel=0.008, mat_idx=2)
    for sx in (-0.30, 0.30):
        for sy in (-0.27, 0.27):
            add_cylinder_bm(tmp_c, (sx, sy, 0.0), (sx * 0.96, sy * 0.96, 0.24), 0.020, 0.024, segs=14, smooth=True, mat_idx=2)
    bmesh.ops.rotate(tmp_c, matrix=Euler((0, 0, math.radians(142))).to_matrix(), verts=tmp_c.verts)
    bmesh.ops.translate(tmp_c, vec=(cx, cy, 0.012), verts=tmp_c.verts)
    vmap = {v: bm_mod.verts.new(v.co) for v in tmp_c.verts}
    for f in tmp_c.faces:
        nf = bm_mod.faces.new([vmap[v] for v in f.verts])
        nf.material_index = f.material_index
        nf.smooth = f.smooth
    tmp_c.free()

    # Minimalist round side tea table + celadon teacup
    tx, ty = 0.42, -0.96
    add_cylinder_bm(bm_mod, (tx, ty, 0.012), (tx, ty, 0.032), 0.18, 0.16, segs=32, smooth=True, mat_idx=2)
    add_cylinder_bm(bm_mod, (tx, ty, 0.032), (tx, ty, 0.42), 0.026, 0.022, segs=20, smooth=True, mat_idx=2)
    add_cylinder_bm(bm_mod, (tx, ty, 0.42), (tx, ty, 0.445), 0.28, 0.29, segs=36, smooth=True, mat_idx=2)
    add_cylinder_bm(bm_mod, (tx - 0.04, ty + 0.03, 0.445), (tx - 0.04, ty + 0.03, 0.495), 0.026, 0.036, segs=20, smooth=True, mat_idx=3)

    m_mod = bpy.data.meshes.new("YZ_Modern_Lounge_M")
    bm_mod.to_mesh(m_mod)
    bm_mod.free()
    for mk in ("rug_woven", "linen_fabric", "wood_song_nanmu", "ru_celadon"):
        m_mod.materials.append(mats[mk])
    link_obj("YZ_Modern_Lounge", m_mod, coll, loc=(0, 0, fz))


# ---------------------------------------------------------------------------
# 7. STUDIO CYCLORAMA, LIGHTING & CAMERAS FOR BLENDER CYCLES RENDERS
# ---------------------------------------------------------------------------
def build_blender_stage_and_lights(coll, mats, scene):
    # Seamless concave studio cove (not exported to GLB)
    bm = bmesh.new()
    rings, segs = 28, 72
    max_r = 32.0
    cv = bm.verts.new((0, 0, -0.37))
    v_rings = []
    for ir in range(1, rings + 1):
        t = ir / rings
        rr = max_r * t
        ct = max(0.0, (rr - 6.5) / (max_r - 6.5))
        zz = -0.37 + 18.0 * (ct ** 2.1)
        row = [bm.verts.new((rr * math.cos(2 * math.pi * s / segs), rr * math.sin(2 * math.pi * s / segs), zz)) for s in range(segs)]
        v_rings.append(row)
    for s in range(segs):
        ns = (s + 1) % segs
        bm.faces.new((cv, v_rings[0][s], v_rings[0][ns]))
    for ir in range(rings - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((v_rings[ir][s], v_rings[ir + 1][s], v_rings[ir + 1][ns], v_rings[ir][ns]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_cyc = bpy.data.meshes.new("YZ_Studio_Cyclorama_M")
    bm.to_mesh(m_cyc)
    bm.free()
    m_cyc.shade_smooth()
    cyc_obj = link_obj("YZ_Studio_Cyclorama", m_cyc, coll, mats["cyclorama"])
    cyc_obj.visible_shadow = False  # Never block exterior Solar Sun rays!

    # World shader
    world = bpy.data.worlds.new("YZ_World_SolarStudy")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.16, 0.21, 0.25, 1.0)
    bg.inputs["Strength"].default_value = 0.45
    scene.world = world

    # Crisp Afternoon Solar Sun Light shining from West-Southwest (-X, -Y, +Z) RIGHT through Ice-Crack Window!
    sun_d = bpy.data.lights.new("YZ_Light_SolarSun", type='SUN')
    sun_d.energy = 8.8
    sun_d.color = (1.0, 0.89, 0.72)
    sun_d.angle = math.radians(0.65)  # Razor-sharp ice-crack & bamboo leaf shadow edges!
    sun_obj = bpy.data.objects.new("YZ_Light_SolarSun", sun_d)
    coll.objects.link(sun_obj)
    sun_dir = (Vector((0.25, 0.15, 0.35)) - Vector((-6.5, -0.85, 2.85))).normalized()
    sun_obj.location = (-6.5, -0.85, 2.85)
    sun_obj.rotation_euler = sun_dir.to_track_quat('-Z', 'Y').to_euler()

    # Soft cool sky fill area light from above-front
    fill_d = bpy.data.lights.new("YZ_Light_SkyFill", type='AREA')
    fill_d.energy = 85.0
    fill_d.size = 6.5
    fill_d.color = (0.82, 0.90, 1.0)
    fill_obj = bpy.data.objects.new("YZ_Light_SkyFill", fill_d)
    coll.objects.link(fill_obj)
    fill_obj.location = (4.8, -5.8, 6.2)
    fill_obj.rotation_euler = (Vector((0, 0, 1.0)) - fill_obj.location).normalized().to_track_quat('-Z', 'Y').to_euler()

    # Bamboo Palace Lantern warm point light
    lan_d = bpy.data.lights.new("YZ_Light_BambooLantern", type='POINT')
    lan_d.energy = 24.0
    lan_d.color = (1.0, 0.68, 0.32)
    lan_d.shadow_soft_size = 0.08
    lan_obj = bpy.data.objects.new("YZ_Light_BambooLantern", lan_d)
    coll.objects.link(lan_obj)
    lan_obj.location = (-1.72, 1.46, 1.34)

    # Cameras
    def make_cam(name, loc, target, lens=35.0, fstop=5.6):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.dof.use_dof = True
        cd.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cd.dof.aperture_fstop = fstop
        co = bpy.data.objects.new(name, cd)
        coll.objects.link(co)
        co.location = loc
        co.rotation_euler = (Vector(target) - Vector(loc)).normalized().to_track_quat('-Z', 'Y').to_euler()
        return co

    c1 = make_cam("YZ_Cam_01_SolarIsland_Hero", (6.55, -8.35, 5.15), (-0.15, -0.05, 0.98), lens=32.5, fstop=8.0)
    make_cam("YZ_Cam_02_Mortise_Exploded", (2.45, -2.85, 2.15), (-0.05, 0.45, 0.72), lens=33.0, fstop=5.6)
    make_cam("YZ_Cam_03_Night_LanternStudy", (3.65, -4.55, 2.45), (-0.35, 0.45, 1.15), lens=31.0, fstop=4.5)
    scene.camera = c1


def build_all():
    cleanup_previous_yz()
    scene = bpy.data.scenes.new(SCENE_NAME)
    if bpy.context.window:
        bpy.context.window.scene = scene

    mats = create_material_library()

    c_plinth = bpy.data.collections.new("YZ_00_Solar_Sundial_Plinth")
    c_arch = bpy.data.collections.new("YZ_01_Cutaway_Architecture")
    c_win = bpy.data.collections.new("YZ_02_Lattice_Windows")
    c_table = bpy.data.collections.new("YZ_03_Song_Pingtouan_Mortise")
    c_chair = bpy.data.collections.new("YZ_04_Ming_Quanyi_Mortise")
    c_props = bpy.data.collections.new("YZ_05_Scholar_Props_Lounge")
    c_stage = bpy.data.collections.new("YZ_06_Blender_Stage_Lights")
    for c in (c_plinth, c_arch, c_win, c_table, c_chair, c_props, c_stage):
        scene.collection.children.link(c)

    build_sundial_plinth(c_plinth, mats)
    build_cutaway_architecture(c_arch, mats)
    obj_ice, obj_beg, obj_song = build_lattice_windows(c_win, mats)
    build_song_table(c_table, mats)
    build_ming_chair(c_chair, mats)
    build_studio_props(c_props, mats)
    build_blender_stage_and_lights(c_stage, mats, scene)

    # Export clean GLB of all island collections (with ALL 3 interchangeable lattice windows included!)
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    vl = scene.view_layers[0]
    vl.update()
    for o in scene.objects:
        o.select_set(False, view_layer=vl)
    export_colls = (c_plinth, c_arch, c_win, c_table, c_chair, c_props)
    exported_count = 0
    for c in export_colls:
        for obj in c.objects:
            obj.hide_set(False, view_layer=vl)
            obj.hide_viewport = False
            obj.select_set(True, view_layer=vl)
            exported_count += 1

    with bpy.context.temp_override(window=bpy.context.window, scene=scene, view_layer=vl):
        bpy.ops.export_scene.gltf(
            filepath=OUT_GLB,
            export_format='GLB',
            use_active_scene=True,
            use_selection=True,
            export_yup=True,
            export_apply=False,
            export_materials='EXPORT',
        )

    # Hide the alternate 2 lattice windows in Blender viewport/render so Ice-Crack is active by default
    for alt_w in (obj_beg, obj_song):
        alt_w.hide_set(True, view_layer=vl)
        alt_w.hide_render = True
    for o in scene.objects:
        o.select_set(False, view_layer=vl)

    # Save non-destructive standalone .blend copy
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, copy=True)

    glb_kb = os.path.getsize(OUT_GLB) / 1024.0
    print(f"YINGZAO build complete! Exported {exported_count} objects -> {OUT_GLB} ({glb_kb:.1f} KB)")
    print(f"Saved standalone blend -> {OUT_BLEND}")


build_all()
