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
        "walnut": make_mat("M_Walnut", (0.18, 0.105, 0.068), roughness=0.36, coat=0.24),
        "nanmu": make_mat("M_SongNanmu", (0.39, 0.24, 0.115), roughness=0.30, coat=0.36),
        "huali": make_mat("M_Huanghuali", (0.43, 0.175, 0.08), roughness=0.25, coat=0.52),
        "lacquer_black": make_mat("M_HanLacquer", (0.055, 0.048, 0.048), roughness=0.18, coat=0.82),
        "cinnabar": make_mat("M_Cinnabar", (0.68, 0.13, 0.11), roughness=0.30, coat=0.40),
        "gold": make_mat("M_BrightGold", (0.93, 0.74, 0.36), metallic=0.95, roughness=0.16),
        "bronze": make_mat("M_PatinaBronze", (0.18, 0.28, 0.23), metallic=0.78, roughness=0.34),
        "mirror_bronze": make_mat("M_MirrorBronze", (0.76, 0.68, 0.54), metallic=0.96, roughness=0.10),
        "glass_ruby": make_mat("M_GlassRuby", (0.78, 0.12, 0.16), roughness=0.08, coat=0.9, alpha=0.58, emission=(0.75, 0.12, 0.15), em_str=0.35),
        "glass_sapphire": make_mat("M_GlassSapphire", (0.12, 0.28, 0.76), roughness=0.08, coat=0.9, alpha=0.58, emission=(0.12, 0.30, 0.78), em_str=0.35),
        "glass_amber": make_mat("M_GlassAmber", (0.88, 0.62, 0.14), roughness=0.08, coat=0.9, alpha=0.58, emission=(0.88, 0.62, 0.14), em_str=0.35),
        "glass_emerald": make_mat("M_GlassEmerald", (0.14, 0.56, 0.34), roughness=0.08, coat=0.9, alpha=0.58),
        "sancai_amber": make_mat("M_SancaiAmber", (0.74, 0.42, 0.11), roughness=0.16, coat=0.85),
        "sancai_green": make_mat("M_SancaiGreen", (0.14, 0.46, 0.24), roughness=0.16, coat=0.85),
        "sancai_cream": make_mat("M_SancaiCream", (0.91, 0.87, 0.78), roughness=0.18, coat=0.80),
        "mother_pearl": make_mat("M_MotherOfPearl", (0.88, 0.92, 0.90), metallic=0.35, roughness=0.15, coat=0.9),
        "celadon": make_mat("M_RuCeladon", (0.56, 0.72, 0.69), roughness=0.12, coat=0.88),
        "ding_white": make_mat("M_DingWhite", (0.94, 0.92, 0.87), roughness=0.14, coat=0.86),
        "jian_black": make_mat("M_JianGlaze", (0.07, 0.06, 0.08), metallic=0.25, roughness=0.12, coat=0.92),
        "ge_crackle": make_mat("M_GeKiln", (0.78, 0.74, 0.65), roughness=0.18, coat=0.82),
        "bamboo_yellow": make_mat("M_BambooWhisk", (0.76, 0.62, 0.36), roughness=0.46),
        "lotus_green": make_mat("M_LotusLeaf", (0.18, 0.42, 0.22), roughness=0.52),
        "lotus_pink": make_mat("M_LotusPink", (0.92, 0.62, 0.68), roughness=0.40),
        "silk": make_mat("M_XuanSilk", (0.92, 0.88, 0.80), roughness=0.68),
        "cyan_silk": make_mat("M_CyanSilk", (0.42, 0.55, 0.53), roughness=0.55),
        "rattan": make_mat("M_Rattan", (0.72, 0.57, 0.32), roughness=0.60),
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


def add_window_outer_frame(bm, hu=0.96, hv=0.78, mat_idx=0):
    for pos, sz in (((0, 0, -hv + 0.02), (hu * 2, 0.048, 0.04)),
                    ((0, 0, hv - 0.02), (hu * 2, 0.048, 0.04)),
                    ((-hu + 0.02, 0, 0), (0.04, 0.048, hv * 2)),
                    ((hu - 0.02, 0, 0), (0.04, 0.048, hv * 2))):
        add_box(bm, pos, sz, 0.002, mat_idx)


# ---------------------------------------------------------------------------
# 1. SEVEN NEW TRADITIONAL WINDOWS, DOORS & MOON-GATE PARTITION
# ---------------------------------------------------------------------------
def build_all_new_windows():
    hu, hv = 0.96, 0.78
    iu, iv = hu - 0.04, hv - 0.04

    # 1) win_wanzi_fret.glb (明清万字不到头吉祥花窗 · Diagonal 45-deg interlocking 卍 fretwork!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_window_outer_frame(bm, hu, hv, 0)
    # 4x3 grid of Swastika/Wanzi fret spiral units + diagonal grid bars
    for r in range(-2, 3):
        for c in range(-3, 4):
            cx, cz = c * 0.28, r * 0.28
            if abs(cx) < iu - 0.08 and abs(cz) < iv - 0.08:
                add_box(bm, (cx, 0, cz), (0.22, 0.028, 0.016), 0.001, 0)
                add_box(bm, (cx, 0, cz), (0.016, 0.028, 0.22), 0.001, 0)
                # 4 hooked arms of Wanzi
                add_box(bm, (cx + 0.10, 0, cz + 0.055), (0.016, 0.028, 0.11), 0.001, 0)
                add_box(bm, (cx - 0.10, 0, cz - 0.055), (0.016, 0.028, 0.11), 0.001, 0)
                add_box(bm, (cx - 0.055, 0, cz + 0.10), (0.11, 0.028, 0.016), 0.001, 0)
                add_box(bm, (cx + 0.055, 0, cz - 0.10), (0.11, 0.028, 0.016), 0.001, 0)
    finish_mesh(bm, "YZ_Win_WanziFret", [mats["walnut"]])
    export_glb("win_wanzi_fret.glb")

    # 2) win_turtle_hex.glb (锦地龟背六角攒斗漏窗 · Honeycomb hexagonal joinery!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_window_outer_frame(bm, hu, hv, 0)
    hex_r = 0.135
    dx = hex_r * 1.5
    dz = hex_r * math.sqrt(3)
    for col in range(-5, 6):
        for row in range(-4, 5):
            cx = col * dx
            cz = row * dz + (dz * 0.5 if col % 2 != 0 else 0.0)
            if abs(cx) > iu + 0.06 or abs(cz) > iv + 0.06:
                continue
            for k in range(6):
                a0 = math.pi / 3 * k
                a1 = math.pi / 3 * (k + 1)
                x0, z0 = cx + hex_r * math.cos(a0), cz + hex_r * math.sin(a0)
                x1, z1 = cx + hex_r * math.cos(a1), cz + hex_r * math.sin(a1)
                if max(abs(x0), abs(x1)) <= iu + 0.02 and max(abs(z0), abs(z1)) <= iv + 0.02:
                    add_cyl(bm, (x0, 0, z0), (x1, 0, z1), 0.0095, 0.0095, 6, False, 0)
    finish_mesh(bm, "YZ_Win_TurtleHex", [mats["walnut"]])
    export_glb("win_turtle_hex.glb")

    # 3) win_moon_round.glb (姑苏满月套梅花圆洞窗)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_window_outer_frame(bm, hu, hv, 0)
    mr = 0.62
    for s in range(48):
        a0, a1 = 2 * math.pi * s / 48, 2 * math.pi * (s + 1) / 48
        add_cyl(bm, (mr * math.cos(a0), 0, mr * math.sin(a0)), (mr * math.cos(a1), 0, mr * math.sin(a1)), 0.022, 0.022, 10, True, 0)
    # 5-petal plum blossom center ring + corner spandrel ties
    for s in range(60):
        a0, a1 = 2 * math.pi * s / 60, 2 * math.pi * (s + 1) / 60
        r0 = 0.24 + 0.065 * abs(math.cos(2.5 * a0))
        r1 = 0.24 + 0.065 * abs(math.cos(2.5 * a1))
        add_cyl(bm, (r0 * math.cos(a0), 0, r0 * math.sin(a0)), (r1 * math.cos(a1), 0, r1 * math.sin(a1)), 0.012, 0.012, 8, True, 1)
    for k in range(5):
        ak = 2 * math.pi * k / 5 + math.pi / 10
        add_cyl(bm, (0.30 * math.cos(ak), 0, 0.30 * math.sin(ak)), (mr * math.cos(ak), 0, mr * math.sin(ak)), 0.011, 0.011, 8, True, 0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            add_cyl(bm, (sx * 0.44, 0, sz * 0.44), (sx * iu, 0, sz * iv), 0.014, 0.014, 8, False, 0)
            add_box(bm, (sx * 0.78, 0, 0), (0.32, 0.028, 0.018), 0.002, 0)
    finish_mesh(bm, "YZ_Win_MoonRound", [mats["walnut"], mats["nanmu"]])
    export_glb("win_moon_round.glb")

    # 4) win_guang_manzhou.glb (广作岭南五彩套色满洲窗 · Stained ruby/sapphire/amber glass panes!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_window_outer_frame(bm, hu, hv, 0)
    # Central octagonal medallion + corner colored panes
    add_box(bm, (-0.42, 0, 0), (0.026, 0.036, iv * 2), 0.002, 0)
    add_box(bm, (0.42, 0, 0), (0.026, 0.036, iv * 2), 0.002, 0)
    add_box(bm, (0, 0, -0.34), (iu * 2, 0.036, 0.026), 0.002, 0)
    add_box(bm, (0, 0, 0.34), (iu * 2, 0.036, 0.026), 0.002, 0)
    # Colored translucent etched glass panes!
    # Corners: Ruby red (1)
    for sx in (-0.68, 0.68):
        for sz in (-0.54, 0.54):
            add_box(bm, (sx, 0, sz), (0.48, 0.008, 0.36), 0.001, 1)
    # Left & Right side mid panels: Sapphire blue (2)
    for sx in (-0.68, 0.68):
        add_box(bm, (sx, 0, 0), (0.48, 0.008, 0.65), 0.001, 2)
    # Top & Bottom mid panels: Emerald green (4) & Amber gold (3)
    for sz in (-0.54, 0.54):
        add_box(bm, (0, 0, sz), (0.81, 0.008, 0.36), 0.001, 3)
    # Center clear-amber medallion + carved flower lattice
    add_box(bm, (0, 0, 0), (0.81, 0.006, 0.65), 0.001, 4)
    for s in range(24):
        a0, a1 = 2 * math.pi * s / 24, 2 * math.pi * (s + 1) / 24
        add_cyl(bm, (0.25 * math.cos(a0), 0, 0.25 * math.sin(a0)), (0.25 * math.cos(a1), 0, 0.25 * math.sin(a1)), 0.012, 0.012, 8, False, 0)
    finish_mesh(bm, "YZ_Win_GuangManzhou", [mats["huali"], mats["glass_ruby"], mats["glass_sapphire"], mats["glass_amber"], mats["glass_emerald"]])
    export_glb("win_guang_manzhou.glb")

    # 5) win_tang_pozi.glb (盛唐朱漆三棱破子直棂窗 · Foguang Temple crimson triangular prism mullions!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    for pos, sz in (((0, 0, -hv + 0.03), (hu * 2, 0.075, 0.06)), ((0, 0, hv - 0.03), (hu * 2, 0.075, 0.06)),
                    ((-hu + 0.03, 0, 0), (0.06, 0.075, hv * 2)), ((hu - 0.03, 0, 0), (0.06, 0.075, hv * 2))):
        add_box(bm, pos, sz, 0.003, 0)
    for b in range(19):
        bx = -iu + (b + 0.5) * (2 * iu / 19)
        add_cyl(bm, (bx, 0, -iv), (bx, 0, iv), 0.020, 0.020, 3, False, 0)  # Authentic 3-sided 破子棂!
    finish_mesh(bm, "YZ_Win_TangPozi", [mats["cinnabar"]])
    export_glb("win_tang_pozi.glb")

    # 6) door_gefan_four.glb (宋明四抹头绦环板隔扇门 · Centered at 0,0,0, W=1.80, H=2.20)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    dw, dh = 0.44, 2.18
    for idx in range(4):
        cx = -0.665 + idx * 0.443
        # Outer door leaf stiles & 4 horizontal 抹头 rails
        add_box(bm, (cx - dw * 0.46, 0, 0), (0.034, 0.042, dh), 0.002, 0)
        add_box(bm, (cx + dw * 0.46, 0, 0), (0.034, 0.042, dh), 0.002, 0)
        for rz in (-1.06, -0.48, -0.22, 1.06):
            add_box(bm, (cx, 0, rz), (dw, 0.042, 0.038), 0.002, 0)
        # Skirt panel 裙板 & 绦环板
        add_box(bm, (cx, 0, -0.77), (dw - 0.06, 0.020, 0.54), 0.002, 1)
        add_box(bm, (cx, 0, -0.35), (dw - 0.06, 0.022, 0.22), 0.003, 2)
        # Upper translucent Xuan-paper lattice heart 格心
        add_box(bm, (cx, 0, 0.42), (dw - 0.06, 0.006, 1.24), 0.001, 3)
        for g in range(-2, 3):
            add_box(bm, (cx, 0, 0.42 + g * 0.22), (dw - 0.06, 0.022, 0.014), 0.001, 0)
        add_box(bm, (cx, 0, 0.42), (0.014, 0.022, 1.24), 0.001, 0)
    finish_mesh(bm, "YZ_Door_GefanFour", [mats["nanmu"], mats["huali"], mats["gold"], mats["silk"]])
    export_glb("door_gefan_four.glb")

    # 7) partition_moon_gate.glb (室内博古满月洞门框景隔断 · Floor-standing z=0..2.15, W=2.20!)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Left & Right floor shoes (抱鼓站牙底座)
    for sx in (-0.96, 0.96):
        add_box(bm, (sx, 0, 0.03), (0.44, 0.34, 0.06), 0.005, 0)
    # Outer tall frame (W=2.16, H=2.14)
    add_box(bm, (0, 0, 2.12), (2.18, 0.24, 0.045), 0.004, 0)
    for sx in (-1.07, 1.07):
        add_box(bm, (sx, 0, 1.07), (0.042, 0.22, 2.10), 0.003, 0)
    # Central full-moon walk-through circular ring (center z=1.04, R=0.78)
    for s in range(48):
        a0, a1 = 2 * math.pi * s / 48, 2 * math.pi * (s + 1) / 48
        z0, z1 = 1.04 + 0.78 * math.sin(a0), 1.04 + 0.78 * math.sin(a1)
        if z0 >= 0.02 or z1 >= 0.02:
            add_cyl(bm, (0.78 * math.cos(a0), 0, max(0.02, z0)), (0.78 * math.cos(a1), 0, max(0.02, z1)), 0.028, 0.028, 12, True, 0)
    # Flanking asymmetrical Duobaoge curio display shelves on left & right wings!
    for sx in (-1.0, 1.0):
        for hz in (0.45, 0.92, 1.38, 1.82):
            add_box(bm, (sx * 0.90, 0, hz), (0.34, 0.20, 0.020), 0.002, 1)
        # Small celadon & porcelain curios on shelves
        add_cyl(bm, (sx * 0.92, 0, 0.93), (sx * 0.92, 0, 1.08), 0.032, 0.048, 16, True, 2)
    finish_mesh(bm, "YZ_Partition_MoonGate", [mats["walnut"], mats["nanmu"], mats["celadon"]])
    export_glb("partition_moon_gate.glb")


# ---------------------------------------------------------------------------
# 2. QIN-HAN DYNASTY ARTIFACTS (4 NEW)
# ---------------------------------------------------------------------------
def build_qinhan_artifacts():
    # 1) han_pingji_armrest.glb (战国秦汉三足弧形朱漆凭几)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    pts = []
    for i in range(25):
        u = (i / 24) * 2.0 - 1.0
        ang = u * math.radians(52)
        pts.append(Vector((0.39 * math.sin(ang), 0.14 * (1 - math.cos(ang)), 0.34)))
    for i in range(24):
        add_cyl(bm, pts[i], pts[i + 1], 0.032, 0.032, 14, True, 0)
        add_cyl(bm, pts[i] + Vector((0, 0, 0.012)), pts[i + 1] + Vector((0, 0, 0.012)), 0.022, 0.022, 12, True, 1)
    # 3 S-curved tiger-paw feet (三兽蹄曲足)
    for idx in (2, 12, 22):
        p_top = pts[idx]
        p_foot = Vector((p_top.x * 1.08, p_top.y + (0.06 if idx == 12 else -0.04), 0.02))
        add_cyl(bm, p_foot, p_top, 0.020, 0.024, 12, True, 0)
        add_sphere(bm, (p_foot.x, p_foot.y, 0.022), 0.032, 0.036, 0.022, 14, 2)
    finish_mesh(bm, "YZ_Han_Pingji", [mats["lacquer_black"], mats["cinnabar"], mats["gold"]])
    export_glb("han_pingji_armrest.glb")

    # 2) han_boshan_censer.glb (西汉错金青铜仙山博山炉)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Saucer tray 承盘 + Stem + Conical Mountain Peaks Lid
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.028), 0.125, 0.132, 28, True, 0)
    add_cyl(bm, (0, 0, 0.018), (0, 0, 0.032), 0.115, 0.115, 28, True, 1)
    add_cyl(bm, (0, 0, 0.028), (0, 0, 0.125), 0.022, 0.018, 18, True, 0)
    add_sphere(bm, (0, 0, 0.165), 0.078, 0.078, 0.055, 22, 0)
    # Craggy sacred mountain peaks (博山叠嶂 + 错金云纹)
    peaks = [(0, 0, 0.19, 0.34, 0.072), (-0.032, 0.02, 0.18, 0.28, 0.042),
             (0.035, -0.015, 0.18, 0.29, 0.040), (0.01, 0.036, 0.18, 0.27, 0.038),
             (-0.025, -0.03, 0.18, 0.26, 0.036)]
    for px, py, z0, z1, r0 in peaks:
        add_cyl(bm, (px, py, z0), (px * 0.4, py * 0.4, z1), r0, 0.005, 8, False, 0)
        add_cyl(bm, (px * 0.7, py * 0.7, (z0 + z1) * 0.5), (px * 0.6, py * 0.6, (z0 + z1) * 0.5 + 0.012), r0 * 0.58, r0 * 0.52, 8, True, 1)
    finish_mesh(bm, "YZ_Han_BoshanCenser", [mats["bronze"], mats["gold"]])
    export_glb("han_boshan_censer.glb")

    # 3) han_lianhe_drum.glb (楚汉漆绘虎座凤架悬鼓摆件)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    for sx in (-0.20, 0.20):
        # Crouching lacquer tigers (伏虎底座)
        add_box(bm, (sx, 0, 0.045), (0.14, 0.28, 0.08), 0.025, 0)
        add_sphere(bm, (sx * 1.15, -0.13, 0.075), 0.052, 0.06, 0.048, 14, 1)
        # Tall S-curved phoenix necks & crests (昂首双凤)
        p0 = Vector((sx, 0.02, 0.08))
        p1 = Vector((sx * 1.18, -0.02, 0.45))
        p2 = Vector((sx * 0.95, 0.0, 0.80))
        add_cyl(bm, p0, p1, 0.032, 0.024, 14, True, 0)
        add_cyl(bm, p1, p2, 0.024, 0.018, 14, True, 1)
        add_box(bm, (p2.x, 0.05, 0.83), (0.022, 0.12, 0.045), 0.008, 2, rot=(0.35, 0, 0))
    # Suspended crimson war/ritual drum in center!
    add_cyl(bm, (0, -0.065, 0.52), (0, 0.065, 0.52), 0.165, 0.165, 28, True, 1)
    add_cyl(bm, (0, -0.068, 0.52), (0, 0.068, 0.52), 0.145, 0.145, 28, True, 3)
    finish_mesh(bm, "YZ_Han_TigerPhoenixDrum", [mats["lacquer_black"], mats["cinnabar"], mats["gold"], mats["silk"]])
    export_glb("han_lianhe_drum.glb")

    # 4) han_eating_an.glb (汉代蹄足朱漆食案配羽觞耳杯)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.18), (0.90, 0.52, 0.028), 0.004, 0)
    add_box(bm, (0, 0, 0.196), (0.84, 0.46, 0.012), 0.002, 1)  # Raised rim 拦水线
    for sx in (-0.38, 0.38):
        for sy in (-0.20, 0.20):
            add_cyl(bm, (sx, sy, 0.0), (sx * 0.95, sy * 0.95, 0.17), 0.018, 0.026, 12, True, 2)
    # Two iconic Han 羽觞 winged ear-cups + lacquer soup bowl!
    for cx in (-0.22, 0.04):
        add_sphere(bm, (cx, -0.04, 0.225), 0.058, 0.042, 0.028, 16, 0)
        add_box(bm, (cx, -0.04, 0.238), (0.145, 0.022, 0.006), 0.002, 1)  # 双耳翼!
    add_cyl(bm, (0.25, 0.05, 0.202), (0.25, 0.05, 0.265), 0.052, 0.082, 20, True, 1)
    finish_mesh(bm, "YZ_Han_EatingAn", [mats["lacquer_black"], mats["cinnabar"], mats["bronze"]])
    export_glb("han_eating_an.glb")


# ---------------------------------------------------------------------------
# 3. TANG DYNASTY ARTIFACTS (5 NEW)
# ---------------------------------------------------------------------------
def build_tang_artifacts():
    # 1) tang_box_bed.glb (盛唐朱漆描金壶门箱形床榻)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    W, D, H = 1.88, 1.06, 0.48
    add_box(bm, (0, 0, 0.03), (W, D, 0.06), 0.005, 0)  # 托泥底座
    add_box(bm, (0, 0, H - 0.035), (W + 0.04, D + 0.04, 0.055), 0.006, 0)  # 冰盘沿床面框
    add_box(bm, (0, 0, H + 0.015), (W - 0.06, D - 0.06, 0.048), 0.015, 2)  # 唐锦软茵垫
    # Box frame posts creating 3 壶门 cusped openings along front/back!
    for sy in (-D * 0.46, D * 0.46):
        add_box(bm, (0, sy, H - 0.09), (W - 0.04, 0.036, 0.065), 0.003, 1)
        for px in (-0.88, -0.29, 0.29, 0.88):
            add_box(bm, (px, sy, 0.24), (0.11, 0.038, 0.36), 0.004, 0)
            add_box(bm, (px, sy, 0.24), (0.05, 0.044, 0.22), 0.003, 1)  # Gold leaf trim
    for sx in (-W * 0.47, W * 0.47):
        add_box(bm, (sx, 0, 0.24), (0.038, D - 0.08, 0.36), 0.004, 0)
    finish_mesh(bm, "YZ_Tang_BoxBed", [mats["cinnabar"], mats["gold"], mats["cyan_silk"]])
    export_glb("tang_box_bed.glb")

    # 2) tang_crescent_stool.glb (唐代螺钿宝相花月牙坐墩)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.04), 0.21, 0.23, 28, True, 0)
    add_cyl(bm, (0, 0, 0.40), (0, 0, 0.44), 0.23, 0.22, 28, True, 0)
    add_cyl(bm, (0, 0, 0.44), (0, 0, 0.465), 0.20, 0.19, 28, True, 2)
    # Openwork curved ribs with mother-of-pearl studs!
    for k in range(8):
        a = 2 * math.pi * k / 8
        p0 = Vector((0.21 * math.cos(a), 0.18 * math.sin(a), 0.04))
        pm = Vector((0.25 * math.cos(a), 0.21 * math.sin(a), 0.22))
        p1 = Vector((0.21 * math.cos(a), 0.18 * math.sin(a), 0.40))
        add_cyl(bm, p0, pm, 0.018, 0.022, 10, True, 0)
        add_cyl(bm, pm, p1, 0.022, 0.018, 10, True, 0)
        add_sphere(bm, pm * 1.02, 0.014, 0.014, 0.014, 10, 1)
    finish_mesh(bm, "YZ_Tang_CrescentStool", [mats["lacquer_black"], mats["mother_pearl"], mats["cinnabar"]])
    export_glb("tang_crescent_stool.glb")

    # 3) tang_sancai_camel.glb (唐三彩胡人载乐骆驼博古件)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.02), (0.38, 0.18, 0.04), 0.005, 1)  # Sancai green plinth
    # 4 slender camel legs
    for lx in (-0.11, 0.11):
        for ly in (-0.045, 0.045):
            add_cyl(bm, (lx, ly, 0.04), (lx * 0.92, ly * 0.9, 0.26), 0.014, 0.020, 12, True, 0)
    # Torso + Twin humps + Green/Cream Sancai saddle blanket + Raised S-curved head!
    add_sphere(bm, (0, 0, 0.30), 0.16, 0.075, 0.072, 20, 0)
    add_sphere(bm, (0, 0, 0.32), 0.12, 0.082, 0.055, 18, 1)  # Green glazed saddle cloth
    add_sphere(bm, (-0.055, 0, 0.39), 0.045, 0.042, 0.065, 16, 2)  # Cream hump 1
    add_sphere(bm, (0.055, 0, 0.39), 0.045, 0.042, 0.065, 16, 2)   # Cream hump 2
    add_cyl(bm, (-0.13, 0, 0.28), (-0.19, 0, 0.38), 0.032, 0.024, 14, True, 0)
    add_cyl(bm, (-0.19, 0, 0.38), (-0.16, 0, 0.48), 0.024, 0.020, 14, True, 2)
    add_sphere(bm, (-0.18, 0, 0.49), 0.042, 0.024, 0.026, 14, 2)
    finish_mesh(bm, "YZ_Tang_SancaiCamel", [mats["sancai_amber"], mats["sancai_green"], mats["sancai_cream"]])
    export_glb("tang_sancai_camel.glb")

    # 4) tang_pipa_stand.glb (盛唐螺钿五弦曲颈琵琶连立架)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Rosewood A-frame instrument display stand
    add_box(bm, (0, 0, 0.02), (0.40, 0.32, 0.035), 0.005, 0)
    for sx in (-0.14, 0.14):
        add_cyl(bm, (sx, 0.10, 0.035), (sx * 0.5, 0.06, 0.72), 0.014, 0.011, 12, True, 0)
        add_box(bm, (sx * 0.85, -0.06, 0.16), (0.03, 0.14, 0.03), 0.004, 0)
    # Pear-shaped 5-string Pipa body + Mother-of-pearl 捍拨 guard + Bent pegbox with 5 pegs!
    for k in range(14):
        t = k / 13
        zz = 0.16 + t * 0.52
        w_prof = 0.175 * math.sin((t ** 0.72) * math.pi)
        add_sphere(bm, (0, -0.02 + t * 0.03, zz), max(0.024, w_prof), 0.042 * (1 - 0.5 * t), 0.035, 18, 1 if 3 <= k <= 6 else 0)
    # Neck + Bent pegbox + 5 tuning pegs!
    add_cyl(bm, (0, 0.01, 0.66), (0, 0.03, 0.94), 0.024, 0.018, 14, True, 0)
    add_box(bm, (0, 0.09, 0.99), (0.032, 0.14, 0.028), 0.003, 0, rot=(math.radians(-52), 0, 0))
    for p in range(5):
        sgn = 1 if p % 2 == 0 else -1
        add_cyl(bm, (0, 0.06 + p * 0.022, 0.96 + p * 0.016), (sgn * 0.065, 0.06 + p * 0.022, 0.96 + p * 0.016), 0.005, 0.003, 8, True, 2)
    finish_mesh(bm, "YZ_Tang_PipaStand", [mats["huali"], mats["mother_pearl"], mats["gold"]])
    export_glb("tang_pipa_stand.glb")

    # 5) tang_bronze_mirror.glb (盛唐海兽葡萄铜镜连宝座镜台)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_box(bm, (0, 0, 0.03), (0.34, 0.22, 0.055), 0.006, 0)
    for sx in (-0.12, 0.12):
        add_cyl(bm, (sx, 0.04, 0.05), (sx * 0.75, 0.07, 0.36), 0.014, 0.011, 12, True, 0)
    # 8-lobed bronze mirror tilted slightly upward at z=0.26
    add_cyl(bm, (0, -0.012, 0.27), (0, 0.012, 0.275), 0.165, 0.165, 32, True, 1)
    add_cyl(bm, (0, -0.016, 0.27), (0, -0.010, 0.272), 0.148, 0.148, 32, True, 2)
    finish_mesh(bm, "YZ_Tang_BronzeMirror", [mats["huali"], mats["bronze"], mats["mirror_bronze"]])
    export_glb("tang_bronze_mirror.glb")


# ---------------------------------------------------------------------------
# 4. SONG DYNASTY ARTIFACTS (6 NEW)
# ---------------------------------------------------------------------------
def build_song_artifacts():
    # 1) song_guqin_table.glb (宋制仲尼式断纹古琴配琴砖卓)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Hollow acoustic 琴卓 table (W=1.46, D=0.52, H=0.72)
    add_box(bm, (0, 0, 0.70), (1.46, 0.52, 0.042), 0.004, 0)
    for sx in (-0.64, 0.64):
        for sy in (-0.21, 0.21):
            add_cyl(bm, (sx, sy, 0.0), (sx, sy, 0.68), 0.024, 0.026, 16, True, 0)
        add_box(bm, (sx, 0, 0.20), (0.022, 0.42, 0.026), 0.002, 0)
    add_box(bm, (0, 0, 0.65), (1.28, 0.020, 0.055), 0.002, 0)
    # Zhongni-style Black-Lacquer 7-String Guqin (仲尼式古琴 + 13 Mother-of-Pearl 徽位!)
    add_box(bm, (-0.04, 0, 0.735), (1.22, 0.19, 0.028), 0.008, 1)
    add_box(bm, (-0.28, 0, 0.736), (0.42, 0.155, 0.030), 0.006, 1)  # Narrowed waist 仲尼腰
    # 13 Mother-of-pearl 琴徽 harmonic studs + 7 silk strings!
    for h in range(13):
        hx = -0.52 + h * 0.082
        add_cyl(bm, (hx, -0.072, 0.748), (hx, -0.072, 0.752), 0.0045, 0.0045, 10, False, 2)
    for st in range(7):
        sy = -0.045 + st * 0.015
        add_cyl(bm, (-0.62, sy, 0.753), (0.55, sy, 0.753), 0.0012, 0.0012, 6, False, 3)
    finish_mesh(bm, "YZ_Song_GuqinTable", [mats["nanmu"], mats["lacquer_black"], mats["mother_pearl"], mats["silk"]])
    export_glb("song_guqin_table.glb")

    # 2) song_rose_chair.glb (宋式细圆材横棂玫瑰文椅)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    sw, sd, sz = 0.56, 0.45, 0.45
    add_box(bm, (0, 0, sz), (sw, sd, 0.032), 0.004, 0)
    add_box(bm, (0, 0, sz + 0.003), (sw - 0.09, sd - 0.09, 0.028), 0.002, 1)
    for sx in (-0.26, 0.26):
        add_cyl(bm, (sx, -0.205, 0.0), (sx, -0.205, 0.68), 0.015, 0.014, 14, True, 0)
        add_cyl(bm, (sx, 0.205, 0.0), (sx, 0.205, 0.85), 0.015, 0.014, 14, True, 0)
        add_cyl(bm, (sx, -0.205, 0.68), (sx, 0.205, 0.68), 0.015, 0.015, 14, True, 0)  # Armrest
        add_cyl(bm, (sx, -0.205, 0.56), (sx, 0.205, 0.56), 0.010, 0.010, 12, True, 0)
        add_cyl(bm, (sx, -0.205, 0.14), (sx, 0.205, 0.14), 0.011, 0.011, 12, True, 0)
    add_cyl(bm, (-0.26, 0.205, 0.85), (0.26, 0.205, 0.85), 0.016, 0.016, 14, True, 0)  # Top rail
    add_cyl(bm, (-0.26, 0.205, 0.62), (0.26, 0.205, 0.62), 0.011, 0.011, 12, True, 0)
    for k in range(5):
        bx = -0.16 + k * 0.08
        add_cyl(bm, (bx, 0.205, sz), (bx, 0.205, 0.62), 0.008, 0.008, 10, True, 0)
    add_cyl(bm, (-0.26, -0.205, 0.09), (0.26, -0.205, 0.09), 0.011, 0.011, 12, True, 0)
    add_cyl(bm, (-0.26, 0.205, 0.19), (0.26, 0.205, 0.19), 0.011, 0.011, 12, True, 0)
    finish_mesh(bm, "YZ_Song_RoseChair", [mats["nanmu"], mats["rattan"]])
    export_glb("song_rose_chair.glb")

    # 3) song_tea_whisk_set.glb (宋代兔毫建盏汤瓶茶筅点茶席)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # Black lacquer tray
    add_box(bm, (0, 0, 0.008), (0.46, 0.28, 0.016), 0.003, 0)
    # Tall Song White Porcelain Ewer 执壶汤瓶 at left (-0.13, 0.02)
    tx, ty = -0.13, 0.02
    for z0, z1, r0, r1 in ((0.016, 0.09, 0.036, 0.056), (0.09, 0.16, 0.056, 0.024), (0.16, 0.22, 0.022, 0.030)):
        add_cyl(bm, (tx, ty, z0), (tx, ty, z1), r0, r1, 20, True, 1)
    add_cyl(bm, (tx + 0.04, ty, 0.11), (tx + 0.10, ty, 0.19), 0.009, 0.005, 10, True, 1)  # Long curved spout
    add_cyl(bm, (tx - 0.04, ty, 0.18), (tx - 0.065, ty, 0.10), 0.007, 0.007, 10, True, 1)
    # Black-glaze 兔毫建盏 on crimson lacquer 盏托 stand at center (0.04, -0.02)
    add_cyl(bm, (0.04, -0.02, 0.016), (0.04, -0.02, 0.042), 0.048, 0.072, 20, True, 2)
    add_cyl(bm, (0.04, -0.02, 0.042), (0.04, -0.02, 0.095), 0.026, 0.062, 22, True, 3)
    # Bamboo 茶筅 tea whisk at right (0.16, 0.02)
    add_cyl(bm, (0.16, 0.02, 0.016), (0.16, 0.02, 0.062), 0.014, 0.015, 16, True, 4)
    add_cyl(bm, (0.16, 0.02, 0.062), (0.16, 0.02, 0.125), 0.015, 0.028, 20, True, 4)
    finish_mesh(bm, "YZ_Song_TeaWhiskSet", [mats["lacquer_black"], mats["ding_white"], mats["cinnabar"], mats["jian_black"], mats["bamboo_yellow"]])
    export_glb("song_tea_whisk_set.glb")

    # 4) song_incense_stand.glb (宋式五足梅花高香几配哥窑炉)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    # 5-lobed plum-blossom tall stand (H=0.82) + Ge-kiln tripod censer on top!
    for s in range(50):
        a0, a1 = 2 * math.pi * s / 50, 2 * math.pi * (s + 1) / 50
        r0 = 0.18 + 0.025 * abs(math.cos(2.5 * a0))
        r1 = 0.18 + 0.025 * abs(math.cos(2.5 * a1))
        add_cyl(bm, (r0 * math.cos(a0), r0 * math.sin(a0), 0.80), (r1 * math.cos(a1), r1 * math.sin(a1), 0.80), 0.022, 0.022, 10, True, 0)
    add_cyl(bm, (0, 0, 0.785), (0, 0, 0.815), 0.185, 0.185, 25, True, 0)
    add_cyl(bm, (0, 0, 0.02), (0, 0, 0.045), 0.175, 0.175, 25, True, 0)
    for k in range(5):
        ak = 2 * math.pi * k / 5
        ca, sa = math.cos(ak), math.sin(ak)
        add_cyl(bm, (0.17 * ca, 0.17 * sa, 0.03), (0.14 * ca, 0.14 * sa, 0.42), 0.014, 0.015, 12, True, 0)
        add_cyl(bm, (0.14 * ca, 0.14 * sa, 0.42), (0.175 * ca, 0.175 * sa, 0.79), 0.015, 0.017, 12, True, 0)
    # Ge-kiln celadon-beige censer on top (z = 0.815..0.92)
    add_sphere(bm, (0, 0, 0.865), 0.068, 0.068, 0.045, 20, 1)
    for k in range(3):
        ak = 2 * math.pi * k / 3
        add_cyl(bm, (0.04 * math.cos(ak), 0.04 * math.sin(ak), 0.815), (0.04 * math.cos(ak), 0.04 * math.sin(ak), 0.845), 0.010, 0.012, 10, True, 1)
    finish_mesh(bm, "YZ_Song_IncenseStand", [mats["huali"], mats["ge_crackle"]])
    export_glb("song_incense_stand.glb")

    # 5) song_scroll_rack.glb (宋代斑竹画斗与山水手卷缸)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.38), 0.135, 0.155, 28, True, 0)
    add_cyl(bm, (0, 0, 0.36), (0, 0, 0.39), 0.162, 0.162, 28, True, 1)
    # 6 Rolled silk/paper landscape scrolls fanning out from cylinder!
    scroll_vecs = [(-0.05, 0.03, 0.64), (0.06, -0.02, 0.68), (-0.02, -0.06, 0.60),
                   (0.04, 0.05, 0.62), (-0.07, -0.02, 0.58), (0.01, 0.01, 0.66)]
    for idx, (tx, ty, tz) in enumerate(scroll_vecs):
        p0 = Vector((tx * 0.4, ty * 0.4, 0.18))
        p1 = Vector((tx * 1.35, ty * 1.35, tz))
        add_cyl(bm, p0, p1, 0.022, 0.022, 16, True, 2 if idx % 2 == 0 else 3)
        # Wooden/Jade roller knobs (轴头) sticking out of top!
        dir_n = (p1 - p0).normalized()
        add_cyl(bm, p1, p1 + dir_n * 0.032, 0.012, 0.014, 12, True, 1)
    finish_mesh(bm, "YZ_Song_ScrollCylinder", [mats["celadon"], mats["huali"], mats["silk"], mats["cyan_silk"]])
    export_glb("song_scroll_rack.glb")

    # 6) song_ding_lotus.glb (定窑白釉刻花荷口碗水培睡莲)
    reset_scene()
    mats = init_mats()
    bm = bmesh.new()
    add_cyl(bm, (0, 0, 0.0), (0, 0, 0.025), 0.075, 0.082, 24, True, 0)
    add_cyl(bm, (0, 0, 0.025), (0, 0, 0.125), 0.082, 0.165, 28, True, 0)
    # Floating lotus pads + pink lotus bud!
    for lx, ly, lr in ((-0.05, 0.02, 0.058), (0.06, -0.03, 0.052), (-0.01, -0.06, 0.044)):
        add_cyl(bm, (lx, ly, 0.115), (lx, ly, 0.122), lr, lr, 18, True, 1)
    add_cyl(bm, (0.01, 0.02, 0.11), (0.02, 0.03, 0.20), 0.005, 0.004, 8, True, 1)
    add_sphere(bm, (0.02, 0.03, 0.215), 0.022, 0.022, 0.034, 14, 2)
    finish_mesh(bm, "YZ_Song_DingLotus", [mats["ding_white"], mats["lotus_green"], mats["lotus_pink"]])
    export_glb("song_ding_lotus.glb")


if __name__ == "__main__":
    build_all_new_windows()
    build_qinhan_artifacts()
    build_tang_artifacts()
    build_song_artifacts()
    print("BATCH 2 (22 NEW WINDOWS & QIN-HAN / TANG / SONG ARTIFACTS) EXPORTED!")
