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


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_lin(hex_str):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b))


def make_mat(name, hex_color, metallic=0.0, roughness=0.46, coat=0.0, alpha=1.0, emit_hex=None, emit_strength=0.0):
    col = hex_lin(hex_color)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (col[0], col[1], col[2], alpha)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emit_hex and emit_strength > 0:
        ecol = hex_lin(emit_hex)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (ecol[0], ecol[1], ecol[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    return m


def init_arch_mats():
    """True sRGB-calibrated traditional Chinese architectural palette (rich museum tones, zero chalkiness!)"""
    return {
        "rammed_earth": make_mat("M_RammedEarth", "#8E6C46", roughness=0.84),
        "stone_grey": make_mat("M_Bluestone", "#4B5258", roughness=0.66),
        "stone_dark": make_mat("M_DarkSlate", "#2D3339", roughness=0.56),
        "marble_white": make_mat("M_Hanbaiyu", "#ECE6DA", roughness=0.36, coat=0.30),
        "red_sandstone": make_mat("M_JxRedSandstone", "#7C3024", roughness=0.68),
        "gan_brick": make_mat("M_GanBlueBrick", "#3E464E", roughness=0.72),
        "white_lime": make_mat("M_WhiteWall", "#EFECE4", roughness=0.78),
        "palace_red_wall": make_mat("M_PalaceWall", "#781E19", roughness=0.56),
        "cinnabar_col": make_mat("M_CinnabarTimber", "#8F1F18", roughness=0.30, coat=0.42),
        "tung_timber": make_mat("M_TungTimber", "#704420", roughness=0.34, coat=0.38),
        "dark_timber": make_mat("M_DarkTimber", "#3A2213", roughness=0.38, coat=0.25),
        "tile_grey": make_mat("M_GreyTile", "#262B31", roughness=0.44, coat=0.22),
        "tile_imperial": make_mat("M_ImperialGoldTile", "#CF8B1B", metallic=0.20, roughness=0.22, coat=0.82),
        "tile_green": make_mat("M_GlazeGreenTile", "#1E6B52", roughness=0.24, coat=0.76),
        "water": make_mat("M_CourtyardWater", "#143B42", metallic=0.12, roughness=0.05, coat=0.96),
        "foliage": make_mat("M_BambooPine", "#2D5232", roughness=0.64),
        "gilt": make_mat("M_GiltFinial", "#DFB15B", metallic=0.92, roughness=0.18, coat=0.40),
        "glass_color": make_mat("M_StainedGlass", "#3C7A9E", roughness=0.12, coat=0.88, alpha=0.78),
        "lantern_glow": make_mat("M_LanternGlow", "#FFD384", roughness=0.35, emit_hex="#FFAE42", emit_strength=3.2),
        "window_silk": make_mat("M_WindowWarmSilk", "#F4DFB6", roughness=0.55, emit_hex="#F5C478", emit_strength=0.65),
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


def add_cyl(bm, p0, p1, r0, r1=None, segs=18, smooth=True, mat_idx=0):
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


def add_stairs(bm, cx, y_front, y_back, z_bot, z_top, width, steps=9, tread_mat=0, cheek_mat=1):
    """Authentic stepped masonry stairs with carved cheek-walls (垂带踏跺) — never flat ramps!"""
    dy = (y_back - y_front) / steps
    dz = (z_top - z_bot) / steps
    for i in range(steps):
        sy = y_front + (i + 0.5) * dy
        sh = (i + 1) * dz
        add_box(bm, (cx, sy, z_bot + sh * 0.5), (width - 0.10, abs(dy) * 1.04, sh), 0.002, tread_mat)
    # Side sloped cheek-stones (垂带石)
    slope_len = math.hypot(y_back - y_front, z_top - z_bot)
    pitch = math.atan2(z_top - z_bot, y_back - y_front)
    for sx in (-width * 0.5 + 0.035, width * 0.5 - 0.035):
        add_box(
            bm,
            (cx + sx, (y_front + y_back) * 0.5, (z_bot + z_top) * 0.5 + 0.04),
            (0.07, slope_len + 0.06, 0.14),
            0.003,
            cheek_mat,
            rot=(pitch, 0, 0),
        )


def add_balustrade(bm, p0, p1, z_base, height=0.18, posts=6, mat_idx=0):
    """Carved marble/stone balustrade with capped posts (望柱栏板)"""
    v0, v1 = Vector(p0), Vector(p1)
    span = (v1 - v0).length
    if span < 0.15:
        return
    ang = math.atan2(v1.x - v0.x, v1.y - v0.y)
    mid = (v0 + v1) * 0.5
    # Top & middle rails
    add_box(bm, (mid.x, mid.y, z_base + height * 0.82), (0.045, span, 0.032), 0.002, mat_idx, rot=(0, 0, -ang))
    add_box(bm, (mid.x, mid.y, z_base + height * 0.38), (0.030, span, height * 0.52), 0.002, mat_idx, rot=(0, 0, -ang))
    for i in range(posts + 1):
        t = i / posts
        pt = v0.lerp(v1, t)
        add_box(bm, (pt.x, pt.y, z_base + height * 0.58), (0.058, 0.058, height * 1.16), 0.003, mat_idx)
        add_cyl(bm, (pt.x, pt.y, z_base + height * 1.16), (pt.x, pt.y, z_base + height * 1.32), 0.036, 0.012, 10, True, mat_idx)


def add_oriental_pine(bm, x, y, z_ground, scale=1.0, trunk_mat=0, leaf_mat=1):
    """Sculpted Oriental Cloud-Pad Pine (迎客古松 · 云片层叠松冠), replacing crude cones!"""
    p0 = (x, y, z_ground)
    p1 = (x + 0.06 * scale, y - 0.04 * scale, z_ground + 0.48 * scale)
    p2 = (x - 0.08 * scale, y + 0.05 * scale, z_ground + 0.92 * scale)
    add_cyl(bm, p0, p1, 0.058 * scale, 0.044 * scale, 10, True, trunk_mat)
    add_cyl(bm, p1, p2, 0.044 * scale, 0.028 * scale, 10, True, trunk_mat)
    # Reaching welcome branch
    p_br = (x + 0.28 * scale, y - 0.14 * scale, z_ground + 0.74 * scale)
    add_cyl(bm, p1, p_br, 0.028 * scale, 0.016 * scale, 8, True, trunk_mat)

    pads = [
        (x - 0.08 * scale, y + 0.05 * scale, z_ground + 0.98 * scale, 0.38 * scale, 0.11 * scale),
        (x + 0.28 * scale, y - 0.14 * scale, z_ground + 0.78 * scale, 0.30 * scale, 0.09 * scale),
        (x - 0.22 * scale, y - 0.08 * scale, z_ground + 0.84 * scale, 0.26 * scale, 0.09 * scale),
        (x + 0.04 * scale, y + 0.16 * scale, z_ground + 1.12 * scale, 0.28 * scale, 0.10 * scale),
    ]
    for px, py, pz, rad, h in pads:
        add_cyl(bm, (px, py, pz - h * 0.4), (px, py, pz + h * 0.6), rad, rad * 0.52, 14, True, leaf_mat)


def add_palace_lantern(bm, x, y, z_hang, frame_mat=0, glow_mat=1, scale=1.0):
    """Hanging hexagonal palace lantern with warm glowing silk core"""
    add_cyl(bm, (x, y, z_hang), (x, y, z_hang - 0.10 * scale), 0.008 * scale, 0.008 * scale, 6, False, frame_mat)
    add_cyl(bm, (x, y, z_hang - 0.10 * scale), (x, y, z_hang - 0.14 * scale), 0.09 * scale, 0.03 * scale, 6, False, frame_mat)
    add_cyl(bm, (x, y, z_hang - 0.26 * scale), (x, y, z_hang - 0.12 * scale), 0.058 * scale, 0.068 * scale, 6, False, glow_mat)
    add_cyl(bm, (x, y, z_hang - 0.30 * scale), (x, y, z_hang - 0.26 * scale), 0.025 * scale, 0.065 * scale, 6, False, frame_mat)


def add_lattice_bay(bm, cx, cy, z_mid, w, h, frame_mat=0, silk_mat=1, along_x=True):
    """Recessed traditional lattice door/window bay with warm silk interior backing & mullions"""
    if along_x:
        add_box(bm, (cx, cy, z_mid), (w * 0.92, 0.025, h * 0.92), 0.001, silk_mat)
        for sx in (-w * 0.46, 0.0, w * 0.46):
            add_box(bm, (cx + sx, cy, z_mid), (0.026, 0.048, h), 0.002, frame_mat)
        for sz in (-h * 0.46, -h * 0.12, h * 0.22, h * 0.46):
            add_box(bm, (cx, cy, z_mid + sz), (w, 0.046, 0.026), 0.002, frame_mat)
    else:
        add_box(bm, (cx, cy, z_mid), (0.025, w * 0.92, h * 0.92), 0.001, silk_mat)
        for sy in (-w * 0.46, 0.0, w * 0.46):
            add_box(bm, (cx, cy + sy, z_mid), (0.048, 0.026, h), 0.002, frame_mat)
        for sz in (-h * 0.46, -h * 0.12, h * 0.22, h * 0.46):
            add_box(bm, (cx, cy, z_mid + sz), (0.046, w, 0.026), 0.002, frame_mat)


def add_dougong_cluster(bm, cx, cy, z_base, scale=1.0, jump_x=0.0, jump_y=0.0, mat_red=0, mat_wood=1):
    """Multi-tiered stepped Dougong bracket cluster (栌斗 + 华拱出跳 + 耍头昂嘴 + 挑檐檩)"""
    # Cap block Ludou
    add_box(bm, (cx, cy, z_base + 0.035 * scale), (0.14 * scale, 0.14 * scale, 0.065 * scale), 0.003, mat_red)
    # 1st & 2nd tier cross gong + cantilevered jumps
    for tier in (1, 2):
        tz = z_base + (0.04 + tier * 0.068) * scale
        span = (0.18 + tier * 0.085) * scale
        ox = jump_x * tier * 0.36
        oy = jump_y * tier * 0.36
        add_box(bm, (cx + ox, cy + oy, tz), (span + abs(ox) * 1.1, 0.055 * scale, 0.052 * scale), 0.002, mat_red)
        add_box(bm, (cx + ox, cy + oy, tz), (0.055 * scale, span + abs(oy) * 1.1, 0.052 * scale), 0.002, mat_wood)
    # Slanted Xia'ang beak if deep jump
    if abs(jump_y) > 0.08:
        ang_sign = 1 if jump_y > 0 else -1
        add_box(
            bm,
            (cx, cy + jump_y * 0.65, z_base + 0.14 * scale),
            (0.042 * scale, abs(jump_y) * 1.45, 0.038 * scale),
            0.002,
            mat_wood,
            rot=(ang_sign * 0.42, 0, 0),
        )


def add_pitched_roof(
    bm,
    center,
    w,
    d,
    rise,
    curve_sag=0.22,
    mat_idx=0,
    ridge_mat_idx=1,
    rafter_mat_idx=None,
    hip=True,
    tile_ribs=True,
    finial_mat_idx=None,
):
    """
    High-craftsmanship curved East Asian roof (庑殿 / 歇山 / 悬山):
    - Smooth 8x8 curved juzhe/fanyu surface on ALL slopes (including curved hip ends)
    - Upturned flying corners (翼角起翘)
    - 3D cylindrical tile ribs (筒瓦垄), heavy sculpted main & hip ridges, Chiwen finials & eave rafters!
    """
    cx, cy, cz = center
    nu, nv = 7, 10
    ridge_ratio = 0.62 if hip else 1.0
    ridge_half_x = (w * 0.5) * ridge_ratio
    corner_lift = rise * (0.10 + curve_sag * 0.24)

    def roof_pt(u, s_norm):
        # u: 0 at eave -> 1 at ridge; s_norm: -1..+1 along width
        h_frac = u ** (1.0 + curve_sag * 2.1)
        z = cz + h_frac * rise
        # Upturned corner curve near |s_norm| -> 1 and u -> 0
        edge_factor = (abs(s_norm) ** 2.6) * ((1.0 - u) ** 1.8)
        z += corner_lift * edge_factor
        half_x_at_u = (w * 0.5) * (1.0 - u) + ridge_half_x * u
        x = cx + s_norm * half_x_at_u
        return x, z

    tmp = bmesh.new()
    # Front (-Y) and Back (+Y) curved slopes
    for side in (-1, 1):
        grid = []
        for iu in range(nu + 1):
            u = iu / nu
            y = cy + side * (d * 0.5 * (1.0 - u))
            row = []
            for iv in range(nv + 1):
                sn = -1.0 + 2.0 * (iv / nv)
                x, z = roof_pt(u, sn)
                # Slight forward corner flare (嫩戗发戗)
                y_flare = y + side * (corner_lift * 0.35 * (abs(sn) ** 2.8) * ((1.0 - u) ** 1.8))
                row.append(tmp.verts.new((x, y_flare, z)))
            grid.append(row)
        for iu in range(nu):
            for iv in range(nv):
                a, b = grid[iu][iv], grid[iu][iv + 1]
                c, d_v = grid[iu + 1][iv + 1], grid[iu + 1][iv]
                f = tmp.faces.new((a, b, c, d_v) if side == -1 else (d_v, c, b, a))
                f.material_index = mat_idx
                f.smooth = True

    # Curved East (+X) and West (-X) Hip Slopes (四阿庑殿两侧山面曲线坡!)
    if hip:
        for sx in (-1, 1):
            grid_h = []
            for iu in range(nu + 1):
                u = iu / nu
                x_apex = cx + sx * ((w * 0.5) * (1.0 - u) + ridge_half_x * u)
                h_frac = u ** (1.0 + curve_sag * 2.1)
                z_base_u = cz + h_frac * rise
                row_h = []
                for iv in range(nv + 1):
                    sn = -1.0 + 2.0 * (iv / nv)
                    y = cy + sn * (d * 0.5 * (1.0 - u))
                    edge_f = (abs(sn) ** 2.6) * ((1.0 - u) ** 1.8)
                    z = z_base_u + corner_lift * edge_f
                    x_fl = x_apex + sx * (corner_lift * 0.25 * edge_f)
                    row_h.append(tmp.verts.new((x_fl, y, z)))
                grid_h.append(row_h)
            for iu in range(nu):
                for iv in range(nv):
                    a, b = grid_h[iu][iv], grid_h[iu][iv + 1]
                    c, d_v = grid_h[iu + 1][iv + 1], grid_h[iu + 1][iv]
                    f = tmp.faces.new((a, b, c, d_v) if sx == 1 else (d_v, c, b, a))
                    f.material_index = mat_idx
                    f.smooth = True
    else:
        # Xieshan / Xuanshan decorative recessed wooden gable triangles (歇山山花博风板)
        for sx in (-1, 1):
            gx = cx + sx * (w * 0.46)
            v0 = tmp.verts.new((gx, cy - d * 0.44, cz + 0.05 * rise))
            v1 = tmp.verts.new((gx, cy + d * 0.44, cz + 0.05 * rise))
            v2 = tmp.verts.new((gx, cy, cz + rise * 0.96))
            f = tmp.faces.new((v0, v1, v2) if sx == 1 else (v1, v0, v2))
            f.material_index = ridge_mat_idx

    bmesh.ops.solidify(tmp, geom=list(tmp.faces), thickness=0.048)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = f.material_index
        nf.smooth = f.smooth
    tmp.free()

    # 3D Cylindrical Tile Ribs (筒瓦垄) along front & back slopes for unmistakable roof craftsmanship!
    if tile_ribs and w >= 1.2:
        rib_step = 0.145
        n_ribs = max(5, int((w * 0.92) / rib_step))
        for ir in range(n_ribs + 1):
            sn = -0.94 + 1.88 * (ir / n_ribs)
            for side in (-1, 1):
                x0, z0 = roof_pt(0.02, sn)
                y0 = cy + side * (d * 0.49)
                x1, z1 = roof_pt(0.95, sn * (0.98 if not hip else 0.92))
                y1 = cy + side * (d * 0.03)
                # Two-segment curved rib approximation
                xm, zm = roof_pt(0.46, sn)
                ym = cy + side * (d * 0.27)
                add_cyl(bm, (x0, y0, z0 + 0.022), (xm, ym, zm + 0.020), 0.015, 0.014, 6, True, mat_idx)
                add_cyl(bm, (xm, ym, zm + 0.020), (x1, y1, z1 + 0.020), 0.014, 0.012, 6, True, mat_idx)

    # Exposed Eave Rafters (飞椽檐椽阵列) under front & back eaves
    r_mat = rafter_mat_idx if rafter_mat_idx is not None else ridge_mat_idx
    if w >= 1.4:
        n_raf = max(8, int(w / 0.16))
        for ir in range(n_raf + 1):
            sn = -0.95 + 1.90 * (ir / n_raf)
            for side in (-1, 1):
                x0, z0 = roof_pt(0.0, sn)
                y0 = cy + side * (d * 0.505)
                x1, z1 = roof_pt(0.18, sn)
                y1 = cy + side * (d * 0.40)
                add_box(bm, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5 - 0.032), (0.022, abs(y0 - y1) * 1.1, 0.024), 0.001, r_mat)

    # Sculpted Main Ridge (正脊) + Owl-Tail Chiwen Finials (鸱吻) + 4 Corner Hip Ridges (垂脊/戗脊)
    fin_mat = finial_mat_idx if finial_mat_idx is not None else ridge_mat_idx
    ridge_span = ridge_half_x * 2.04 if hip else w * 1.02
    add_box(bm, (cx, cy, cz + rise + 0.048), (ridge_span, 0.095, 0.105), 0.008, ridge_mat_idx)
    for sx in (-1, 1):
        rx_end = cx + sx * (ridge_span * 0.49)
        # Sculpted Chiwen dragon/owl-tail finial at both ends of main ridge!
        add_box(bm, (rx_end, cy, cz + rise + 0.135), (0.11, 0.12, 0.19), 0.006, fin_mat, rot=(0, -sx * 0.18, 0))
        for sy in (-1, 1):
            cx_c = cx + sx * (w * 0.505)
            cy_c = cy + sy * (d * 0.505)
            cz_c = cz + corner_lift + 0.03
            r_top_x = cx + sx * (ridge_half_x if hip else w * 0.48)
            # Curved corner hip ridge roll + upturned corner beast finial (仙人走兽)
            mid_p = ((cx_c + r_top_x) * 0.5, (cy_c + cy) * 0.5, (cz_c + cz + rise) * 0.5 - rise * 0.06)
            add_cyl(bm, (r_top_x, cy, cz + rise + 0.03), mid_p, 0.042, 0.036, 8, True, ridge_mat_idx)
            add_cyl(bm, mid_p, (cx_c, cy_c, cz_c + 0.02), 0.036, 0.028, 8, True, ridge_mat_idx)
            add_cyl(bm, (cx_c, cy_c, cz_c + 0.02), (cx_c + sx * 0.04, cy_c + sy * 0.04, cz_c + 0.11), 0.026, 0.006, 8, True, fin_mat)


def apply_box_uvs(bm, uv_scale=0.85):
    """World-space cubic box UV projection so Three.js PBR tile/brick/stone/wood textures map crisply!"""
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * uv_scale, co.y * uv_scale
            elif ay >= ax:
                u, v = co.x * uv_scale, co.z * uv_scale
            else:
                u, v = co.y * uv_scale, co.z * uv_scale
            loop[uv_layer].uv = (u, v)


def finish_mesh(bm, name, mat_list):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uvs(bm)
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


# ===========================================================================
# PART 1: 五大历史朝代标志性【整座大建筑/宫阙院落】高精雕全貌模型 (5 Monuments)
#         严格保留四层语义节点: YZ_Base, YZ_Walls, YZ_TimberFrame, YZ_Roof
# ===========================================================================

# M1. 先秦两汉 · 汉长安未央宫高台双阙大殿群 (monument_han_weiyang.glb)
def build_monument_han():
    reset_scene()
    mats = init_arch_mats()

    # YZ_Base: 三级版筑夯土包青石崇台 + 真实雕石御陛踏跺 + 前朝广场青铜庭燎鼎 + 苍劲汉柏
    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.6, 5.2, 0.16), 0.01, 0)
    add_box(bm_base, (0, -0.55, 0.168), (1.18, 3.85, 0.02), 0.002, 2)  # Imperial axial stone path
    tiers = [(4.35, 3.15, 0.35, 0.38), (3.72, 2.55, 0.68, 0.30), (3.12, 1.98, 0.96, 0.26)]
    for tw, td, tz, th in tiers:
        add_box(bm_base, (0, 0.65, tz), (tw, td, th), 0.008, 1)
        add_box(bm_base, (0, 0.65, tz + th * 0.48), (tw + 0.05, td + 0.05, 0.045), 0.003, 0)
        add_balustrade(bm_base, (-tw * 0.48, 0.65 - td * 0.48, 0), (-0.62, 0.65 - td * 0.48, 0), tz + th * 0.5, 0.14, 4, 0)
        add_balustrade(bm_base, (0.62, 0.65 - td * 0.48, 0), (tw * 0.48, 0.65 - td * 0.48, 0), tz + th * 0.5, 0.14, 4, 0)

    # Grand stepped ceremonial stairs (12 real stone steps!)
    add_stairs(bm_base, 0.0, -1.58, -0.28, 0.16, 1.09, 1.08, steps=12, tread_mat=0, cheek_mat=2)

    # Twin Han Watchtower Que Bases (三出子母双阙基座) + Bronze Courtyard Tripods + Ancient Han Pines
    for sx in (-1.82, 1.82):
        add_box(bm_base, (sx, -1.68, 0.52), (0.82, 0.68, 0.72), 0.008, 1)
        add_box(bm_base, (sx * 0.75, -1.68, 0.36), (0.44, 0.48, 0.42), 0.006, 1)
        # Bronze courtyard tripod censer (汉庭青铜鼎)
        add_cyl(bm_base, (sx * 0.48, -1.18, 0.16), (sx * 0.48, -1.18, 0.42), 0.09, 0.12, 12, True, 5)
    add_oriental_pine(bm_base, -2.35, 1.72, 0.16, scale=0.92, trunk_mat=3, leaf_mat=4)
    add_oriental_pine(bm_base, 2.35, -0.45, 0.16, scale=0.82, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"], mats["marble_white"], mats["dark_timber"], mats["foliage"], mats["gilt"]])

    # YZ_Walls: 殿身夯土粉白厚墙 + 朱漆低槛卧棂窗与版门 + 子母阙高台楼身
    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0.68, 1.48), (2.32, 1.30, 0.78), 0.005, 0)
    add_lattice_bay(bm_wall, 0.0, 0.02, 1.44, 0.58, 0.68, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-0.74, 0.74):
        add_lattice_bay(bm_wall, sx, 0.02, 1.38, 0.52, 0.42, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-1.82, 1.82):
        add_box(bm_wall, (sx, -1.68, 1.18), (0.58, 0.48, 0.62), 0.005, 0)
        add_lattice_bay(bm_wall, sx, -1.93, 1.22, 0.36, 0.34, frame_mat=1, silk_mat=2, along_x=True)
        add_box(bm_wall, (sx * 0.75, -1.68, 0.76), (0.36, 0.36, 0.40), 0.004, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    # YZ_TimberFrame: 丹楹朱柱 + 一斗三升柱头斗拱群 + 内部穿插抬梁 + 檐下宫灯
    bm_tim = bmesh.new()
    for ix in range(-3, 4):
        cx = ix * 0.42
        for cy in (-0.08, 1.44):
            add_cyl(bm_tim, (cx, cy, 1.09), (cx, cy, 1.86), 0.046, 0.038, 14, True, 0)
            add_dougong_cluster(bm_tim, cx, cy, 1.86, scale=0.85, jump_y=(-0.16 if cy < 0.5 else 0.16), mat_red=0, mat_wood=1)
    for ix in (-2, -1, 0, 1, 2):
        add_cyl(bm_tim, (ix * 0.42, -0.08, 1.86), (ix * 0.42, 1.44, 1.86), 0.048, 0.048, 12, True, 1)
        add_cyl(bm_tim, (ix * 0.42, 0.20, 2.18), (ix * 0.42, 1.16, 2.18), 0.042, 0.042, 12, True, 1)
    for sx in (-1.35, 1.35):
        add_palace_lantern(bm_tim, sx, -0.25, 1.76, frame_mat=0, glow_mat=2, scale=0.95)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    # YZ_Roof: 直峻雄浑四阿重屋瓦垄大顶 + 正脊青铜鸱尾 + 子母双阙重檐顶
    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 0.68, 1.76), 3.42, 2.32, 0.32, curve_sag=0.05, mat_idx=0, ridge_mat_idx=0, rafter_mat_idx=2, hip=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0, 0.68, 2.04), 2.92, 1.84, 0.58, curve_sag=0.06, mat_idx=0, ridge_mat_idx=0, rafter_mat_idx=2, hip=True, finial_mat_idx=1)
    for sx in (-1.82, 1.82):
        add_pitched_roof(bm_roof, (sx, -1.68, 1.48), 1.02, 0.88, 0.30, curve_sag=0.06, mat_idx=0, ridge_mat_idx=0, rafter_mat_idx=2, hip=True, tile_ribs=False, finial_mat_idx=1)
        add_pitched_roof(bm_roof, (sx * 0.75, -1.68, 0.96), 0.64, 0.60, 0.22, curve_sag=0.06, mat_idx=0, ridge_mat_idx=0, hip=True, tile_ribs=False, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"], mats["cinnabar_col"]])

    export_glb("monument_han_weiyang.glb")


# M2. 魏晋隋唐 · 五台山佛光寺七间东大殿全貌 (monument_tang_foguang.glb)
def build_monument_tang():
    reset_scene()
    mats = init_arch_mats()

    # YZ_Base: 青石宽广崇台 + 三道雕石踏跺 + 唐大中十一年八角石经幢 + 五台山双古松
    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.8, 4.5, 0.16), 0.01, 0)
    add_box(bm_base, (0, 0.25, 0.30), (4.88, 3.08, 0.30), 0.008, 0)
    add_box(bm_base, (0, 0.25, 0.455), (4.94, 3.14, 0.035), 0.003, 1)
    for sx in (-1.45, 0.0, 1.45):
        add_stairs(bm_base, sx, -1.62, -1.26, 0.16, 0.46, 0.66, steps=6, tread_mat=0, cheek_mat=1)

    # Detailed Tang Octagonal Dharani Stone Pillar (唐大中十一年石经幢 · 仰覆莲座与八角宝盖)
    px, py = -1.68, -1.58
    add_cyl(bm_base, (px, py, 0.16), (px, py, 0.32), 0.22, 0.16, 8, False, 1)
    add_cyl(bm_base, (px, py, 0.32), (px, py, 0.98), 0.10, 0.085, 8, False, 1)
    add_cyl(bm_base, (px, py, 0.98), (px, py, 1.12), 0.20, 0.06, 8, False, 1)
    add_cyl(bm_base, (px, py, 1.12), (px, py, 1.28), 0.05, 0.01, 8, True, 4)

    # Twin ancient Tang pines flanking courtyard (佛光寺千年唐松!)
    add_oriental_pine(bm_base, 2.22, -1.42, 0.16, scale=1.08, trunk_mat=2, leaf_mat=3)
    add_oriental_pine(bm_base, -2.38, 1.42, 0.16, scale=0.95, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["dark_timber"], mats["foliage"], mats["gilt"]])

    xs = [-2.10 + i * 0.60 for i in range(8)]
    ys = [-0.95, -0.35, 0.25, 0.85, 1.45]

    # YZ_Walls: 殿身三面厚墙 + 正面五间朱红门钉板门 + 两尽间破子直棂窗 (透暖佛光!)
    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 1.42, 0.95), (4.18, 0.11, 0.98), 0.004, 0)
    for sx in (-2.08, 2.08):
        add_box(bm_wall, (sx, 0.25, 0.95), (0.11, 2.36, 0.98), 0.004, 0)
    for bi in range(7):
        bx = -1.80 + bi * 0.60
        if 1 <= bi <= 5:
            add_lattice_bay(bm_wall, bx, -0.92, 0.90, 0.52, 0.88, frame_mat=1, silk_mat=2, along_x=True)
        else:
            add_box(bm_wall, (bx, -0.92, 0.62), (0.54, 0.09, 0.34), 0.003, 0)
            add_box(bm_wall, (bx, -0.92, 0.98), (0.50, 0.02, 0.38), 0.001, 2)
            for m in range(-4, 5):
                add_box(bm_wall, (bx + m * 0.055, -0.92, 0.98), (0.020, 0.045, 0.38), 0.001, 1)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    # YZ_TimberFrame: 侧脚生起梭柱 + 占柱高50%的七铺作双抄双下昂巨拱 + 补间铺作 + 月梁与人字大叉手!
    bm_tim = bmesh.new()
    for ix, cx in enumerate(xs):
        rise = abs(ix - 3.5) * 0.012
        for iy, cy in enumerate(ys):
            is_outer = (ix in (0, 7) or iy in (0, 4))
            is_inner_ring = (ix in (1, 6) and iy in (1, 3))
            if not (is_outer or is_inner_ring):
                continue
            lean_x = -0.018 * (1 if cx > 0 else -1) if is_outer else 0.0
            lean_y = -0.018 * (1 if cy > 0.25 else -1) if is_outer else 0.0
            top_z = 1.40 + rise
            add_cyl(bm_tim, (cx, cy, 0.46), (cx + lean_x, cy + lean_y, top_z), 0.058, 0.048, 16, True, 0)
            if is_outer:
                jx = (0.34 if cx > 0 else -0.34) if ix in (0, 7) else 0.0
                jy = (-0.38 if iy == 0 else (0.38 if iy == 4 else 0.0))
                add_dougong_cluster(bm_tim, cx + lean_x, cy + lean_y, top_z, scale=1.28, jump_x=jx, jump_y=jy, mat_red=0, mat_wood=1)

    # Intercolumnar sets (每间一朵补间铺作) + Lan'e architrave beams
    add_box(bm_tim, (0, -0.93, 1.38), (4.24, 0.07, 0.09), 0.002, 0)
    add_box(bm_tim, (0, 1.43, 1.38), (4.24, 0.07, 0.09), 0.002, 0)
    for bi in range(7):
        bx = -1.80 + bi * 0.60
        add_dougong_cluster(bm_tim, bx, -0.93, 1.42, scale=0.95, jump_y=-0.24, mat_red=0, mat_wood=1)

    # Interior Moon Beams (月梁) & Signature Tang Inverted-V "大叉手" (no king-post!)
    for bx in xs[1:-1]:
        add_cyl(bm_tim, (bx, -0.92, 1.72), (bx, 1.42, 1.72), 0.054, 0.054, 14, True, 1)
        add_cyl(bm_tim, (bx, -0.25, 2.02), (bx, 0.75, 2.02), 0.046, 0.046, 12, True, 1)
        add_cyl(bm_tim, (bx, -0.18, 2.02), (bx, 0.25, 2.44), 0.034, 0.034, 10, True, 0)
        add_cyl(bm_tim, (bx, 0.68, 2.02), (bx, 0.25, 2.44), 0.034, 0.034, 10, True, 0)
    for sx in (-1.50, 1.50):
        add_palace_lantern(bm_tim, sx, -1.25, 1.72, frame_mat=0, glow_mat=2, scale=1.0)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    # YZ_Roof: 四米深远出檐 · 平缓舒展四阿庑殿瓦垄巨顶 + 唐制鸱尾
    bm_roof = bmesh.new()
    add_pitched_roof(
        bm_roof, (0, 0.25, 1.78), 5.68, 3.88, 0.74, curve_sag=0.16,
        mat_idx=0, ridge_mat_idx=0, rafter_mat_idx=2, hip=True, finial_mat_idx=1
    )
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"], mats["cinnabar_col"]])

    export_glb("monument_tang_foguang.glb")


# M3. 五代两宋 · 宋画复原南昌滕王阁十字歇山重檐名楼 (monument_song_tengwang.glb)
def build_monument_song_tengwang():
    reset_scene()
    mats = init_arch_mats()

    # YZ_Base: 赣江碧波水埠 + 丹霞红砂石章江门城垣高台 + 汉白玉绕台雕栏 + 双翼真实石阶
    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.5, 5.5, 0.16), 0.01, 0)
    add_box(bm_base, (0, -2.02, 0.166), (5.25, 1.24, 0.025), 0.002, 2)  # Ganjiang River reflection!
    add_box(bm_base, (0, 0.28, 0.62), (3.86, 3.46, 0.92), 0.01, 1)
    add_box(bm_base, (0, 0.28, 1.12), (3.98, 3.58, 0.09), 0.005, 3)
    # Perimeter marble balustrades atop fortress terrace
    add_balustrade(bm_base, (-1.92, -1.46, 0), (-0.55, -1.46, 0), 1.16, 0.16, 5, 3)
    add_balustrade(bm_base, (0.55, -1.46, 0), (1.92, -1.46, 0), 1.16, 0.16, 5, 3)
    # Vaulted Zhangjiang Gate archway & Twin stepped stone stairs
    add_cyl(bm_base, (0, -1.46, 0.56), (0, -1.25, 0.56), 0.36, 0.36, 18, True, 0)
    add_box(bm_base, (0, -1.36, 0.36), (0.72, 0.22, 0.42), 0.003, 0)
    for sx in (-1.35, 1.35):
        add_stairs(bm_base, sx, -2.18, -1.38, 0.16, 1.12, 0.62, steps=11, tread_mat=3, cheek_mat=1)
    add_oriental_pine(bm_base, -2.28, 1.65, 0.16, scale=0.92, trunk_mat=4, leaf_mat=5)
    add_oriental_pine(bm_base, 2.28, 1.65, 0.16, scale=0.86, trunk_mat=4, leaf_mat=5)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_sandstone"], mats["water"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    # YZ_Walls: 宋制四抹格子门、上支摘窗与多层楼阁暖光心墙
    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0.28, 1.66), (2.22, 2.02, 0.98), 0.005, 0)
    add_box(bm_wall, (0, 0.28, 2.68), (1.84, 1.68, 0.88), 0.005, 0)
    for dy in (-0.75, 1.31):
        add_lattice_bay(bm_wall, 0, dy, 1.66, 1.32, 0.84, frame_mat=1, silk_mat=2, along_x=True)
        add_lattice_bay(bm_wall, 0, dy * 0.85 + 0.04, 2.68, 1.12, 0.72, frame_mat=1, silk_mat=2, along_x=True)
    for dx in (-1.12, 1.12):
        add_lattice_bay(bm_wall, dx, 0.28, 1.66, 1.18, 0.84, frame_mat=1, silk_mat=2, along_x=False)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    # YZ_TimberFrame: 永定柱平座暗层铺作、外绕寻杖鹅颈勾栏与檐角宫灯
    bm_tim = bmesh.new()
    for sx in (-1.32, -0.52, 0.52, 1.32):
        for sy in (-0.98, -0.22, 0.78, 1.54):
            add_cyl(bm_tim, (sx, sy, 1.17), (sx, sy, 2.16), 0.042, 0.038, 14, True, 0)
            if abs(sx) > 1.2 or sy in (-0.98, 1.54):
                add_dougong_cluster(bm_tim, sx, sy, 2.08, scale=0.72, mat_red=0, mat_wood=1)
    add_box(bm_tim, (0, 0.28, 2.22), (2.72, 2.50, 0.11), 0.005, 0)
    add_balustrade(bm_tim, (-1.32, -0.94, 0), (1.32, -0.94, 0), 2.27, 0.18, 8, 1)
    add_balustrade(bm_tim, (-1.32, 1.50, 0), (1.32, 1.50, 0), 2.27, 0.18, 8, 1)
    add_balustrade(bm_tim, (-1.32, -0.94, 0), (-1.32, 1.50, 0), 2.27, 0.18, 8, 1)
    add_balustrade(bm_tim, (1.32, -0.94, 0), (1.32, 1.50, 0), 2.27, 0.18, 8, 1)
    for sx in (-1.05, -0.42, 0.42, 1.05):
        for sy in (-0.72, 1.28):
            add_cyl(bm_tim, (sx, sy, 2.28), (sx, sy, 3.16), 0.038, 0.034, 14, True, 0)
    for sx in (-1.48, 1.48):
        add_palace_lantern(bm_tim, sx, -1.12, 2.02, frame_mat=0, glow_mat=2, scale=0.92)
        add_palace_lantern(bm_tim, sx * 0.85, -0.92, 3.12, frame_mat=0, glow_mat=2, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    # YZ_Roof: 翠绿琉璃剪边青黛筒瓦 · 宋式举折反宇十字歇山三重飞檐 + 鎏金宝顶
    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 0.28, 2.04), 3.48, 3.22, 0.34, curve_sag=0.32, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=True, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, -0.95, 2.08), 1.52, 1.18, 0.38, curve_sag=0.34, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=False, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 1.51, 2.08), 1.52, 1.18, 0.38, curve_sag=0.34, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=False, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 0.28, 2.72), 2.98, 2.75, 0.35, curve_sag=0.32, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=True, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 0.28, 3.18), 2.72, 1.64, 0.68, curve_sag=0.36, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=False, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 0.28, 3.18), 1.64, 2.56, 0.68, curve_sag=0.36, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=True, finial_mat_idx=2)
    add_cyl(bm_roof, (0, 0.28, 3.88), (0, 0.28, 4.18), 0.095, 0.014, 16, True, 2)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["tile_green"], mats["gilt"], mats["cinnabar_col"]])

    export_glb("monument_song_tengwang.glb")


# M4. 元明清 · 紫禁城汉白玉三台重檐庑殿大殿院落 (monument_mingqing_palace.glb)
def build_monument_mingqing():
    reset_scene()
    mats = init_arch_mats()

    # YZ_Base: 三层汉白玉须弥座雕栏丹陛 + 三路踏跺与云龙御路石 + 铜龟铜鹤日晷嘉量
    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (6.0, 5.4, 0.16), 0.01, 0)
    add_box(bm_base, (0, -0.75, 0.168), (1.36, 3.65, 0.02), 0.002, 1)  # Imperial axial御路铺石
    tiers = [(4.92, 3.32, 0.30, 0.28), (4.42, 2.86, 0.56, 0.24), (3.96, 2.46, 0.78, 0.22)]
    for tw, td, tz, th in tiers:
        add_box(bm_base, (0, 0.42, tz), (tw, td, th), 0.007, 1)
        add_balustrade(bm_base, (-tw * 0.48, 0.42 - td * 0.48, 0), (-1.42, 0.42 - td * 0.48, 0), tz + th * 0.5, 0.14, 4, 1)
        add_balustrade(bm_base, (1.42, 0.42 - td * 0.48, 0), (tw * 0.48, 0.42 - td * 0.48, 0), tz + th * 0.5, 0.14, 4, 1)
        # Carved Chishou dragon drainage spouts along terrace!
        for cx_d in (-1.85, -0.72, 0.72, 1.85):
            add_cyl(bm_base, (cx_d, 0.42 - td * 0.50, tz + th * 0.35), (cx_d, 0.42 - td * 0.57, tz + th * 0.32), 0.024, 0.016, 8, True, 1)

    for sx in (-1.12, 0.0, 1.12):
        add_stairs(bm_base, sx, -1.68, -0.76, 0.16, 0.89, 0.76 if sx == 0 else 0.48, steps=12, tread_mat=1, cheek_mat=1)
    # Gilt bronze incense burners & sundial on top terrace!
    for sx in (-1.48, 1.48):
        add_cyl(bm_base, (sx, -0.64, 0.89), (sx, -0.64, 1.18), 0.085, 0.11, 14, True, 2)
        add_cyl(bm_base, (sx, -0.64, 1.18), (sx, -0.64, 1.32), 0.09, 0.02, 14, True, 2)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["gilt"]])

    # YZ_Walls: 紫禁红墙 + 九间金琐三交六椀菱花隔扇门窗 + 东西红墙琉璃掖门
    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0.42, 1.46), (3.14, 1.56, 1.14), 0.005, 0)
    for ix in range(-3, 4):
        add_lattice_bay(bm_wall, ix * 0.42, -0.37, 1.42, 0.36, 0.96, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-2.42, 2.42):
        add_box(bm_wall, (sx, -1.65, 0.56), (0.72, 0.16, 0.82), 0.004, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["palace_red_wall"], mats["gilt"], mats["window_silk"]])

    # YZ_TimberFrame: 笔直朱漆金柱檐柱 + 和玺青绿金彩额枋 + 十一等斗口密列平身科 + 瓜柱肥梁
    bm_tim = bmesh.new()
    for ix in range(-4, 5):
        cx = ix * 0.40
        for cy in (-0.46, 1.30):
            add_cyl(bm_tim, (cx, cy, 0.89), (cx, cy, 1.98), 0.046, 0.044, 14, True, 0)
    add_box(bm_tim, (0, 0.42, 2.02), (3.44, 1.92, 0.11), 0.004, 1)  # Qing Hexi painted architrave!
    for k in range(-13, 14):
        add_box(bm_tim, (k * 0.128, -0.52, 2.04), (0.058, 0.13, 0.11), 0.002, 2)
        add_box(bm_tim, (k * 0.128, 1.36, 2.04), (0.058, 0.13, 0.11), 0.002, 2)
    for ix in (-3, -1, 1, 3):
        add_cyl(bm_tim, (ix * 0.42, -0.35, 1.98), (ix * 0.42, 1.18, 1.98), 0.054, 0.054, 12, True, 2)
        add_cyl(bm_tim, (ix * 0.42, -0.15, 2.38), (ix * 0.42, 0.98, 2.38), 0.048, 0.048, 12, True, 2)
        # Qing Guazhu king-posts (瓜柱叠梁)
        add_box(bm_tim, (ix * 0.42, 0.42, 2.58), (0.06, 0.06, 0.36), 0.002, 0)
    for sx in (-1.62, 1.62):
        add_palace_lantern(bm_tim, sx, -0.64, 1.92, frame_mat=0, glow_mat=3, scale=0.95)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tile_green"], mats["gilt"], mats["lantern_glow"]])

    # YZ_Roof: 五举七举九举皇家明黄琉璃瓦重檐庑殿金顶 + 正脊龙吻与十走兽 + 掖门黄琉璃顶
    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 0.42, 1.96), 4.22, 2.56, 0.35, curve_sag=0.24, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=2, hip=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0, 0.42, 2.38), 3.76, 2.15, 0.98, curve_sag=0.28, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=2, hip=True, finial_mat_idx=1)
    for sx in (-2.42, 2.42):
        add_pitched_roof(bm_roof, (sx, -1.65, 0.98), 0.86, 0.42, 0.18, curve_sag=0.18, mat_idx=0, ridge_mat_idx=1, hip=False, tile_ribs=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_imperial"], mats["gilt"], mats["cinnabar_col"]])

    export_glb("monument_mingqing_palace.glb")


# M5. 近现代与当代 · 东方现代地域主义山水美术馆院落 (monument_modern_museum.glb)
def build_monument_modern():
    reset_scene()
    mats = init_arch_mats()

    # YZ_Base: 浅灰花岗岩大基盘 + 镜面理水池 + 折线石桥 + 贝聿铭式片石假山 + 迎客翠松
    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.8, 5.2, 0.14), 0.008, 0)
    add_box(bm_base, (0.25, -0.55, 0.15), (3.55, 2.18, 0.03), 0.002, 1)
    add_box(bm_base, (-0.55, -1.15, 0.195), (0.54, 1.18, 0.05), 0.003, 2, rot=(0, 0, 0.25))
    add_box(bm_base, (-0.25, -0.25, 0.195), (0.54, 1.08, 0.05), 0.003, 2, rot=(0, 0, -0.22))
    peaks = [(0.62, 0.35, 0.46), (1.05, 0.40, 0.68), (1.45, 0.36, 0.52), (0.88, 0.26, 0.34), (1.68, 0.30, 0.36)]
    for px, py, ph in peaks:
        add_box(bm_base, (px, py, 0.16 + ph * 0.5), (0.36, 0.065, ph), 0.003, 5, rot=(0, 0.14, 0.06))
    add_oriental_pine(bm_base, 2.12, -1.35, 0.14, scale=0.96, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["water"], mats["marble_white"], mats["dark_timber"], mats["foliage"], mats["stone_dark"]])

    # YZ_Walls: 粉白黛边几何景墙 + 月洞框景墙 + 落地玻璃格心幕墙
    bm_wall = bmesh.new()
    add_box(bm_wall, (-0.55, 1.15, 0.92), (3.48, 1.26, 1.54), 0.005, 0)
    add_box(bm_wall, (-0.55, 1.15, 1.69), (3.52, 1.30, 0.05), 0.003, 3)  # Crisp dark slate coping trim!
    add_box(bm_wall, (-1.95, -0.35, 0.78), (1.16, 2.26, 1.26), 0.005, 0)
    add_box(bm_wall, (1.18, 0.62, 0.68), (1.72, 0.09, 1.08), 0.004, 0)
    add_box(bm_wall, (1.18, 0.62, 1.23), (1.76, 0.12, 0.05), 0.002, 3)
    add_lattice_bay(bm_wall, -0.55, 0.50, 0.84, 2.38, 1.18, frame_mat=3, silk_mat=2, along_x=True)
    add_box(bm_wall, (-0.55, 0.48, 0.84), (2.36, 0.03, 1.16), 0.001, 1)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["glass_color"], mats["window_silk"], mats["stone_dark"]])

    # YZ_TimberFrame: 现代钢木复合张弦悬挑桁架与遮阳木百叶
    bm_tim = bmesh.new()
    for ix in range(-3, 4):
        add_box(bm_tim, (-0.55 + ix * 0.48, 1.15, 1.66), (0.06, 1.42, 0.12), 0.002, 0)
    for ky in range(-5, 6):
        add_box(bm_tim, (-1.95, -0.35 + ky * 0.21, 1.42), (1.24, 0.04, 0.08), 0.002, 1)
    add_palace_lantern(bm_tim, -0.55, -0.18, 1.48, frame_mat=0, glow_mat=2, scale=0.85)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["dark_timber"], mats["tung_timber"], mats["lantern_glow"]])

    # YZ_Roof: 现代几何折面黛色金属石板坡顶 + 线性采光天窗带
    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (-0.55, 1.15, 1.68), 3.76, 1.58, 0.58, curve_sag=0.04, mat_idx=0, ridge_mat_idx=2, rafter_mat_idx=1, hip=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (-1.95, -0.35, 1.42), 1.46, 2.55, 0.44, curve_sag=0.04, mat_idx=0, ridge_mat_idx=2, rafter_mat_idx=1, hip=True, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["stone_dark"], mats["glass_color"]])

    export_glb("monument_modern_museum.glb")


# ===========================================================================
# PART 2: 九州与★江西四大地域地标【整座精雕全貌民居/书院/围屋院落】模型 (10 Compounds)
# ===========================================================================

def build_vernacular_ganpai_full():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (4.8, 5.5, 0.16), 0.008, 0)
    for wy in (-0.85, 0.85):
        add_box(bm_base, (0, wy, 0.17), (1.15, 0.68, 0.03), 0.002, 2)
        add_box(bm_base, (0, wy, 0.188), (1.28, 0.80, 0.045), 0.003, 1)
    add_stairs(bm_base, 0.0, -2.52, -2.14, 0.08, 0.22, 1.22, steps=4, tread_mat=1, cheek_mat=1)
    add_oriental_pine(bm_base, -2.02, -2.15, 0.16, scale=0.82, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_sandstone"], mats["water"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    for sx in (-1.68, 1.68):
        add_box(bm_wall, (sx, 0.0, 1.05), (0.12, 4.35, 1.78), 0.004, 0)
        for qy in (-2.16, 2.16):
            for kz in range(4):
                add_box(bm_wall, (sx, qy, 0.34 + kz * 0.42), (0.15, 0.16, 0.22), 0.003, 1)
        for seg_y, seg_h in ((-1.45, 2.02), (0.0, 2.22), (1.45, 2.38)):
            add_box(bm_wall, (sx, seg_y, seg_h), (0.14, 1.28, 0.36), 0.004, 0)
            add_box(bm_wall, (sx, seg_y, seg_h + 0.19), (0.18, 1.34, 0.05), 0.002, 2)
            for tip in (-1, 1):
                add_box(bm_wall, (sx, seg_y + tip * 0.64, seg_h + 0.26), (0.16, 0.14, 0.18), 0.003, 2, rot=(-tip * 0.42, 0, 0))
    for sx in (-1.08, 1.08):
        add_box(bm_wall, (sx, -2.14, 0.98), (1.12, 0.12, 1.64), 0.004, 0)
    add_box(bm_wall, (0, -1.96, 0.92), (0.98, 0.18, 1.52), 0.005, 1)
    add_lattice_bay(bm_wall, 0, -1.86, 0.82, 0.68, 1.18, frame_mat=1, silk_mat=3, along_x=True)
    add_box(bm_wall, (0, 2.14, 1.08), (3.32, 0.12, 1.84), 0.004, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["gan_brick"], mats["red_sandstone"], mats["tile_grey"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for hy in (-1.55, 0.0, 1.55):
        for sx in (-1.15, -0.55, 0.55, 1.15):
            add_cyl(bm_tim, (sx, hy, 0.16), (sx, hy, 1.65), 0.044, 0.038, 12, True, 0)
        add_cyl(bm_tim, (-1.25, hy, 1.58), (1.25, hy, 1.58), 0.068, 0.068, 14, True, 0)
    add_palace_lantern(bm_tim, -0.38, -2.06, 1.48, frame_mat=0, glow_mat=1, scale=0.82)
    add_palace_lantern(bm_tim, 0.38, -2.06, 1.48, frame_mat=0, glow_mat=1, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    for hy, rh in ((-1.62, 1.72), (0.0, 1.86), (1.62, 1.98)):
        add_pitched_roof(bm_roof, (0, hy, rh), 3.28, 1.08, 0.36, curve_sag=0.22, mat_idx=0, ridge_mat_idx=0, hip=False)
    for sx in (-1.22, 1.22):
        for wy in (-0.85, 0.85):
            add_box(bm_roof, (sx, wy, 1.66), (0.86, 0.82, 0.06), 0.003, 0, rot=(0, -sx * 0.32, 0))
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"]])

    export_glb("vernacular_ganpai_compound.glb")


def build_vernacular_weiwu_full():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.5, 5.5, 0.16), 0.008, 0)
    for wx in (-0.95, 0.0, 0.95):
        for wy in (-0.95, 0.0, 0.95):
            add_box(bm_base, (wx, wy, 0.17), (0.38, 0.38, 0.025), 0.002, 2)
            add_box(bm_base, (wx, wy, 0.185), (0.45, 0.45, 0.035), 0.002, 1)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_sandstone"], mats["water"]])

    bm_wall = bmesh.new()
    for sy in (-2.05, 2.05):
        add_box(bm_wall, (0, sy, 0.96), (4.05, 0.22, 1.62), 0.005, 0)
    for sx in (-2.05, 2.05):
        add_box(bm_wall, (sx, 0, 0.96), (0.22, 4.05, 1.62), 0.005, 0)
    add_box(bm_wall, (0, -2.14, 0.72), (0.82, 0.24, 1.12), 0.005, 2)
    for sx in (-2.12, 2.12):
        for sy in (-2.12, 2.12):
            add_box(bm_wall, (sx, sy, 1.18), (0.68, 0.68, 2.06), 0.006, 1)
            # Defensive gun-loop windows on corner watchtowers
            add_box(bm_wall, (sx * 1.14, sy, 1.78), (0.04, 0.16, 0.22), 0.001, 2)
    finish_mesh(bm_wall, "YZ_Walls", [mats["rammed_earth"], mats["gan_brick"], mats["red_sandstone"]])

    bm_tim = bmesh.new()
    for hy in (-0.95, 0.0, 0.95):
        add_box(bm_tim, (0, hy, 0.85), (0.74, 0.48, 1.25), 0.004, 0)
    for r_coord in (-1.62, 1.62):
        add_box(bm_tim, (0, r_coord, 0.82), (3.45, 0.36, 1.22), 0.003, 0)
        add_box(bm_tim, (r_coord, 0, 0.82), (0.36, 3.45, 1.22), 0.003, 0)
    add_palace_lantern(bm_tim, -0.35, -2.22, 1.22, frame_mat=0, glow_mat=1, scale=0.82)
    add_palace_lantern(bm_tim, 0.35, -2.22, 1.22, frame_mat=0, glow_mat=1, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    for sy, rot_x in ((-1.78, -0.28), (1.78, 0.28)):
        add_box(bm_roof, (0, sy, 1.82), (3.85, 0.72, 0.06), 0.004, 0, rot=(rot_x, 0, 0))
    for sx, rot_y in ((-1.78, 0.28), (1.78, -0.28)):
        add_box(bm_roof, (sx, 0, 1.82), (0.72, 3.85, 0.06), 0.004, 0, rot=(0, rot_y, 0))
    for sx in (-2.12, 2.12):
        for sy in (-2.12, 2.12):
            add_pitched_roof(bm_roof, (sx, sy, 2.22), 0.88, 0.88, 0.36, curve_sag=0.22, mat_idx=0, ridge_mat_idx=0, hip=True, tile_ribs=False, finial_mat_idx=1)
    for hy in (-0.52, 0.52):
        add_pitched_roof(bm_roof, (0, hy, 1.54), 2.55, 0.52, 0.26, curve_sag=0.18, mat_idx=0, ridge_mat_idx=0, hip=False, tile_ribs=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_hakka_weiwu_full.glb")


def build_vernacular_bailudong():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.4, 5.0, 0.14), 0.008, 0)
    add_box(bm_base, (0, -1.78, 0.145), (5.2, 0.72, 0.03), 0.002, 2)
    add_box(bm_base, (0, -1.78, 0.25), (0.74, 0.88, 0.16), 0.006, 0)
    add_balustrade(bm_base, (-0.34, -2.18, 0), (-0.34, -1.38, 0), 0.33, 0.12, 3, 0)
    add_balustrade(bm_base, (0.34, -2.18, 0), (0.34, -1.38, 0), 0.33, 0.12, 3, 0)
    for sx in (-0.42, 0.42):
        add_box(bm_base, (sx, -1.12, 0.68), (0.10, 0.10, 1.08), 0.003, 1)
    add_box(bm_base, (0, -1.12, 1.12), (1.16, 0.14, 0.12), 0.004, 1)
    # Sculpted Lushan Cloud-Pad Pines (匡庐苍松，告别圆锥体!)
    for (tx, ty, sc) in ((-2.05, 1.35, 1.05), (2.05, 1.45, 0.98), (-2.12, -0.85, 0.92), (2.08, -0.92, 0.88)):
        add_oriental_pine(bm_base, tx, ty, 0.14, scale=sc, trunk_mat=4, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_sandstone"], mats["water"], mats["foliage"], mats["dark_timber"]])

    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 1.25, 0.78), (2.55, 1.18, 1.18), 0.005, 0)
    add_lattice_bay(bm_wall, 0, 0.65, 0.78, 1.85, 0.95, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-1.68, 1.68):
        add_box(bm_wall, (sx, 0.05, 0.64), (0.76, 1.95, 0.92), 0.004, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["dark_timber"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for ix in range(-3, 4):
        add_cyl(bm_tim, (ix * 0.42, 0.58, 0.16), (ix * 0.42, 0.58, 1.32), 0.038, 0.035, 12, True, 0)
    for sx in (-1.22, 1.22):
        for iy in range(-2, 3):
            add_cyl(bm_tim, (sx, iy * 0.42, 0.16), (sx, iy * 0.42, 1.08), 0.030, 0.028, 10, True, 0)
    add_palace_lantern(bm_tim, -0.84, 0.52, 1.28, frame_mat=0, glow_mat=1, scale=0.80)
    add_palace_lantern(bm_tim, 0.84, 0.52, 1.28, frame_mat=0, glow_mat=1, scale=0.80)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["dark_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 1.18, 1.36), 3.12, 1.68, 0.56, curve_sag=0.26, mat_idx=0, ridge_mat_idx=0, hip=True, finial_mat_idx=1)
    for sx in (-1.68, 1.68):
        add_pitched_roof(bm_roof, (sx, 0.05, 1.10), 1.08, 2.25, 0.34, curve_sag=0.22, mat_idx=0, ridge_mat_idx=0, hip=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_bailudong_academy.glb")


def build_vernacular_siheyuan():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.4, 5.6, 0.14), 0.008, 0)
    add_box(bm_base, (0, 0.15, 0.15), (0.48, 2.35, 0.02), 0.002, 1)
    add_box(bm_base, (0, 0.15, 0.15), (2.35, 0.48, 0.02), 0.002, 1)
    add_oriental_pine(bm_base, -0.68, 0.72, 0.14, scale=0.76, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    for sx in (-2.35, 2.35):
        add_box(bm_wall, (sx, 0, 0.68), (0.14, 4.95, 1.08), 0.004, 0)
    add_box(bm_wall, (0, 2.42, 0.85), (4.82, 0.16, 1.42), 0.004, 0)
    add_box(bm_wall, (-0.55, -2.12, 0.62), (3.15, 0.78, 0.96), 0.004, 0)
    add_box(bm_wall, (1.68, -2.12, 0.68), (0.85, 0.82, 1.08), 0.004, 1)
    add_box(bm_wall, (0, 1.65, 0.78), (2.35, 1.05, 1.24), 0.004, 1)
    add_lattice_bay(bm_wall, 0, 1.11, 0.78, 1.68, 0.88, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-1.68, 1.68):
        add_box(bm_wall, (sx, 1.72, 0.62), (0.88, 0.86, 0.92), 0.004, 0)
        add_box(bm_wall, (sx, 0.12, 0.66), (0.92, 1.78, 1.02), 0.004, 1)
    finish_mesh(bm_wall, "YZ_Walls", [mats["gan_brick"], mats["palace_red_wall"], mats["window_silk"]])

    bm_tim = bmesh.new()
    add_box(bm_tim, (0, -1.12, 0.68), (0.72, 0.56, 1.08), 0.004, 0)
    for sx in (-1.05, 1.05):
        for sy in (-0.85, 0.12, 0.98):
            add_cyl(bm_tim, (sx, sy, 0.14), (sx, sy, 1.05), 0.032, 0.032, 10, True, 0)
    add_palace_lantern(bm_tim, -0.32, -1.42, 1.14, frame_mat=0, glow_mat=1, scale=0.78)
    add_palace_lantern(bm_tim, 0.32, -1.42, 1.14, frame_mat=0, glow_mat=1, scale=0.78)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 1.62, 1.38), 2.68, 1.42, 0.48, curve_sag=0.20, mat_idx=0, ridge_mat_idx=0, hip=False)
    for sx in (-1.68, 1.68):
        add_pitched_roof(bm_roof, (sx, 1.72, 1.08), 0.98, 1.08, 0.30, curve_sag=0.16, mat_idx=0, ridge_mat_idx=0, hip=False, tile_ribs=False)
        add_pitched_roof(bm_roof, (sx, 0.12, 1.16), 1.18, 2.02, 0.38, curve_sag=0.18, mat_idx=0, ridge_mat_idx=0, hip=False)
    add_pitched_roof(bm_roof, (-0.55, -2.12, 1.08), 3.35, 1.05, 0.34, curve_sag=0.16, mat_idx=0, ridge_mat_idx=0, hip=False)
    add_pitched_roof(bm_roof, (1.68, -2.12, 1.22), 1.05, 1.08, 0.36, curve_sag=0.18, mat_idx=0, ridge_mat_idx=1, hip=False, tile_ribs=False)
    add_pitched_roof(bm_roof, (0, -1.12, 1.22), 0.96, 0.82, 0.34, curve_sag=0.24, mat_idx=1, ridge_mat_idx=2, hip=True, tile_ribs=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["tile_green"], mats["gilt"]])

    export_glb("vernacular_beijing_siheyuan.glb")


def build_vernacular_shanxi():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.0, 5.2, 0.16), 0.008, 0)
    add_box(bm_base, (0, 1.55, 0.92), (4.55, 1.65, 1.52), 0.01, 1)
    add_balustrade(bm_base, (-2.12, 0.75, 0), (2.12, 0.75, 0), 1.68, 0.15, 8, 0)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"]])

    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0.72, 0.92), (4.45, 0.24, 1.52), 0.005, 0)
    for vx in (-1.22, 0.0, 1.22):
        add_cyl(bm_wall, (vx, 0.56, 0.68), (vx, 0.88, 0.68), 0.44, 0.44, 18, True, 1)
        add_lattice_bay(bm_wall, vx, 0.58, 0.58, 0.58, 0.64, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-1.85, 1.85):
        add_box(bm_wall, (sx, -0.68, 0.86), (0.86, 2.45, 1.40), 0.005, 0)
    add_box(bm_wall, (0, -2.08, 0.72), (4.45, 0.22, 1.15), 0.005, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["gan_brick"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    add_box(bm_tim, (0, 1.52, 2.08), (2.45, 1.05, 0.82), 0.004, 0)
    for ix in (-1.15, -0.38, 0.38, 1.15):
        add_cyl(bm_tim, (ix, 0.96, 1.68), (ix, 0.96, 2.48), 0.038, 0.035, 12, True, 0)
    add_palace_lantern(bm_tim, -0.62, 0.52, 1.42, frame_mat=0, glow_mat=1, scale=0.88)
    add_palace_lantern(bm_tim, 0.62, 0.52, 1.42, frame_mat=0, glow_mat=1, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 1.52, 2.48), 2.86, 1.38, 0.46, curve_sag=0.22, mat_idx=0, ridge_mat_idx=0, hip=False, finial_mat_idx=1)
    for sx in (-1.78, 1.78):
        add_box(bm_roof, (sx, -0.68, 1.66), (1.08, 2.52, 0.07), 0.004, 0, rot=(0, -sx * 0.28, 0))
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_shanxi_yaodong.glb")


def build_vernacular_suzhou():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.4, 5.2, 0.14), 0.008, 0)
    add_box(bm_base, (0, -1.75, 0.145), (5.2, 1.15, 0.03), 0.002, 1)
    add_box(bm_base, (-1.15, -1.75, 0.32), (0.68, 1.25, 0.18), 0.006, 2)
    add_balustrade(bm_base, (-1.46, -2.32, 0), (-1.46, -1.18, 0), 0.41, 0.12, 3, 2)
    add_balustrade(bm_base, (-0.84, -2.32, 0), (-0.84, -1.18, 0), 0.41, 0.12, 3, 2)
    add_box(bm_base, (0.85, 1.15, 0.145), (2.25, 1.55, 0.03), 0.002, 1)
    add_oriental_pine(bm_base, 2.15, 1.62, 0.14, scale=0.88, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["water"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    add_box(bm_wall, (-0.65, -0.25, 0.76), (2.45, 1.42, 1.22), 0.005, 0)
    add_lattice_bay(bm_wall, -0.65, -0.97, 0.74, 1.82, 0.96, frame_mat=1, silk_mat=2, along_x=True)
    add_box(bm_wall, (1.65, -0.45, 0.66), (1.15, 1.65, 1.02), 0.005, 0)
    add_box(bm_wall, (-1.85, 1.35, 0.62), (1.45, 1.25, 0.94), 0.004, 0)
    add_box(bm_wall, (0.25, 0.32, 0.56), (1.65, 0.08, 0.84), 0.003, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["dark_timber"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for sx in (0.65, 1.55):
        for sy in (0.75, 1.65):
            add_cyl(bm_tim, (sx, sy, 0.15), (sx, sy, 1.12), 0.032, 0.030, 12, True, 0)
    add_palace_lantern(bm_tim, 1.10, 1.20, 1.08, frame_mat=0, glow_mat=1, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["dark_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (-0.65, -0.25, 1.36), 2.86, 1.78, 0.52, curve_sag=0.38, mat_idx=0, ridge_mat_idx=0, hip=True)
    add_pitched_roof(bm_roof, (1.65, -0.45, 1.16), 1.42, 1.92, 0.38, curve_sag=0.32, mat_idx=0, ridge_mat_idx=0, hip=False)
    add_pitched_roof(bm_roof, (1.10, 1.20, 1.12), 1.36, 1.36, 0.46, curve_sag=0.40, mat_idx=0, ridge_mat_idx=0, hip=True, tile_ribs=False, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (-1.85, 1.35, 1.08), 1.68, 1.52, 0.36, curve_sag=0.30, mat_idx=0, ridge_mat_idx=0, hip=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_suzhou_waterhouse.glb")


def build_vernacular_huizhou():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.2, 5.2, 0.14), 0.008, 0)
    add_box(bm_base, (0, -1.78, 0.145), (4.85, 1.15, 0.03), 0.002, 1)
    add_box(bm_base, (0, -1.78, 0.22), (0.48, 1.18, 0.08), 0.004, 2)
    add_oriental_pine(bm_base, 2.18, -0.95, 0.14, scale=0.88, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["water"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    mansions = [(-1.05, 0.45, 2.15, 2.85, 1.75), (1.22, 0.65, 1.95, 2.45, 1.55)]
    for mx, my, mw, md, mh in mansions:
        add_box(bm_wall, (mx, my, 0.14 + mh * 0.5), (mw, md, mh), 0.005, 0)
        # Carved brick Huizhou gate hood (徽州砖雕门罩)
        add_box(bm_wall, (mx, my - md * 0.51, 0.72), (0.68, 0.12, 0.96), 0.004, 1)
        for sx in (-mw * 0.5, mw * 0.5):
            for st in range(3):
                add_box(bm_wall, (mx + sx, my + (st - 1) * 0.72, 0.14 + mh + 0.22 + (1 - abs(st - 1)) * 0.18), (0.12, 0.78, 0.34), 0.003, 0)
                add_box(bm_wall, (mx + sx, my + (st - 1) * 0.72, 0.14 + mh + 0.41 + (1 - abs(st - 1)) * 0.18), (0.18, 0.84, 0.06), 0.003, 1)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["tile_grey"]])

    bm_tim = bmesh.new()
    add_box(bm_tim, (-1.05, 0.45, 0.95), (1.65, 2.25, 1.28), 0.004, 0)
    add_palace_lantern(bm_tim, -1.05, -1.05, 1.25, frame_mat=0, glow_mat=1, scale=0.78)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    for mx, my, mw, md, mh in mansions:
        for dy, rx in ((-md * 0.32, -0.32), (md * 0.32, 0.32)):
            add_box(bm_roof, (mx, my + dy, 0.14 + mh + 0.06), (mw - 0.12, md * 0.34, 0.06), 0.003, 0, rot=(rx, 0, 0))
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"]])

    export_glb("vernacular_huizhou_residence.glb")


def build_vernacular_tulou():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.2, 5.2, 0.16), 0.008, 0)
    add_cyl(bm_base, (0, 0, 0.16), (0, 0, 0.28), 2.22, 2.18, 48, True, 0)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"]])

    bm_wall = bmesh.new()
    segs = 48
    ro, ri = 2.12, 1.82
    tmp = bmesh.new()
    pts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        pts.append((
            tmp.verts.new((ri * ca, ri * sa, 0.28)),
            tmp.verts.new((ro * ca, ro * sa, 0.28)),
            tmp.verts.new((ro * ca, ro * sa, 2.02)),
            tmp.verts.new((ri * ca, ri * sa, 2.02)),
        ))
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1, a2, a3 = pts[i]
        b0, b1, b2, b3 = pts[j]
        for q in ((a3, a2, b2, b3), (a1, b1, b2, a2), (b0, a0, a3, b3)):
            f = tmp.faces.new(q)
            f.material_index = 0
            f.smooth = True
    vmap = {v: bm_wall.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm_wall.faces.new([vmap[v] for v in f.verts])
        nf.material_index = 0
        nf.smooth = True
    tmp.free()
    add_box(bm_wall, (0, -2.08, 0.68), (0.64, 0.36, 0.82), 0.005, 1)
    finish_mesh(bm_wall, "YZ_Walls", [mats["rammed_earth"], mats["stone_grey"]])

    bm_tim = bmesh.new()
    for z_fl in (0.72, 1.14, 1.56):
        for i in range(24):
            a = 2 * math.pi * i / 24
            add_box(bm_tim, (1.58 * math.cos(a), 1.58 * math.sin(a), z_fl), (0.44, 0.38, 0.05), 0.002, 0, rot=(0, 0, a))
            if i % 3 == 0 and z_fl > 1.5:
                add_palace_lantern(bm_tim, 1.38 * math.cos(a), 1.38 * math.sin(a), z_fl + 0.28, frame_mat=1, glow_mat=2, scale=0.68)
    add_box(bm_tim, (0, 0.25, 0.66), (0.96, 0.82, 0.78), 0.004, 1)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["tung_timber"], mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    segs = 48
    tmp = bmesh.new()
    r_out, r_mid, r_in = 2.42, 1.80, 1.28
    z_eave, z_ridge = 1.94, 2.38
    ring_pts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_pts.append((
            tmp.verts.new((r_in * ca, r_in * sa, z_eave)),
            tmp.verts.new((r_mid * ca, r_mid * sa, z_ridge)),
            tmp.verts.new((r_out * ca, r_out * sa, z_eave)),
        ))
    for i in range(segs):
        j = (i + 1) % segs
        p0, p1, p2 = ring_pts[i]
        q0, q1, q2 = ring_pts[j]
        for qf in ((p0, p1, q1, q0), (p1, p2, q2, q1)):
            f = tmp.faces.new(qf)
            f.smooth = True
    bmesh.ops.solidify(tmp, geom=list(tmp.faces), thickness=0.055)
    vmap = {v: bm_roof.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm_roof.faces.new([vmap[v] for v in f.verts])
        nf.material_index = 0
        nf.smooth = f.smooth
    tmp.free()
    add_pitched_roof(bm_roof, (0, 0.25, 1.04), 1.15, 0.98, 0.28, curve_sag=0.22, mat_idx=0, ridge_mat_idx=0, hip=False, tile_ribs=False, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_fujian_tulou.glb")


def build_vernacular_lingnan():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.09), (5.0, 5.0, 0.18), 0.008, 0)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"]])

    bm_wall = bmesh.new()
    houses = [(-0.85, 2.05), (1.38, 1.55)]
    for hx, hw in houses:
        add_box(bm_wall, (hx, 0.15, 0.98), (hw, 3.65, 1.62), 0.005, 0)
        for sx in (hx - hw * 0.5, hx + hw * 0.5):
            for gy in (-0.95, 1.25):
                add_box(bm_wall, (sx, gy, 1.86), (0.13, 1.52, 0.32), 0.004, 0)
                add_cyl(bm_wall, (sx - 0.07, gy, 2.02), (sx + 0.07, gy, 2.02), 0.44, 0.44, 24, True, 0)
    add_lattice_bay(bm_wall, -0.85, -1.68, 0.85, 0.72, 1.15, frame_mat=1, silk_mat=3, along_x=True)
    for mx in (-1.52, -0.18, 1.38):
        add_box(bm_wall, (mx, -1.68, 1.02), (0.48, 0.06, 0.58), 0.002, 2)
    finish_mesh(bm_wall, "YZ_Walls", [mats["gan_brick"], mats["dark_timber"], mats["glass_color"], mats["window_silk"]])

    bm_tim = bmesh.new()
    add_box(bm_tim, (-0.85, 0.15, 1.55), (1.85, 3.35, 0.12), 0.003, 0)
    add_palace_lantern(bm_tim, 0.35, -1.65, 1.48, frame_mat=0, glow_mat=1, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["dark_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    for hx, hw in houses:
        for gy in (-0.95, 1.25):
            add_pitched_roof(bm_roof, (hx, gy, 1.78), hw - 0.08, 1.56, 0.38, curve_sag=0.22, mat_idx=0, ridge_mat_idx=1, hip=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["tile_green"]])

    export_glb("vernacular_lingnan_wokhouse.glb")


def build_vernacular_stilthouse():
    reset_scene()
    mats = init_arch_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.0, 4.8, 0.14), 0.008, 0)
    add_box(bm_base, (0, 0.95, 0.42), (4.25, 2.25, 0.58), 0.01, 0)
    add_box(bm_base, (0, -1.35, 0.15), (4.65, 1.45, 0.03), 0.002, 1)
    for bx in (-1.95, 1.95):
        add_oriental_pine(bm_base, bx, 1.45, 0.70, scale=0.92, trunk_mat=3, leaf_mat=2)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["water"], mats["foliage"], mats["dark_timber"]])

    bm_tim = bmesh.new()
    for ix in range(-3, 4):
        cx = ix * 0.48
        add_cyl(bm_tim, (cx, -0.95, 0.16), (cx, -0.95, 2.12), 0.042, 0.038, 12, True, 0)
        add_cyl(bm_tim, (cx, -0.15, 0.70), (cx, -0.15, 2.38), 0.042, 0.038, 12, True, 0)
        add_cyl(bm_tim, (cx, 1.15, 0.70), (cx, 1.15, 2.12), 0.042, 0.038, 12, True, 0)
        add_cyl(bm_tim, (cx, -0.98, 0.92), (cx, 1.18, 0.92), 0.034, 0.034, 10, True, 0)
    add_box(bm_tim, (0, -0.55, 0.96), (3.12, 0.95, 0.06), 0.003, 0)
    add_balustrade(bm_tim, (-1.52, -1.00, 0), (1.52, -1.00, 0), 0.99, 0.24, 8, 1)
    add_palace_lantern(bm_tim, -1.15, -1.02, 1.96, frame_mat=1, glow_mat=2, scale=0.82)
    add_palace_lantern(bm_tim, 1.15, -1.02, 1.96, frame_mat=1, glow_mat=2, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["tung_timber"], mats["dark_timber"], mats["lantern_glow"]])

    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0.48, 1.54), (2.78, 1.32, 1.12), 0.004, 0)
    add_lattice_bay(bm_wall, 0, -0.19, 1.52, 1.72, 0.88, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["dark_timber"], mats["window_silk"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 0.12, 2.08), 3.75, 2.65, 0.68, curve_sag=0.30, mat_idx=0, ridge_mat_idx=0, hip=True)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"]])

    export_glb("vernacular_sichuan_stilthouse.glb")


# ===========================================================================
# CYCLES SHOWCASE RENDERS 07 & 08 (1920x1080 Golden Dusk Museum Lighting)
# ===========================================================================
def setup_cycles_studio():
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

    world = bpy.data.worlds.new("W_Grand")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.018, 0.025, 0.034, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    s.world = world

    bpy.ops.mesh.primitive_plane_add(size=60.0, location=(0, 0, -0.02))
    fl = bpy.context.active_object
    fl.data.materials.append(make_mat("M_GrandFloor", "#151B20", roughness=0.22, coat=0.35))

    sun_d = bpy.data.lights.new("L_Sun", type='SUN')
    sun_d.energy = 6.8
    sun_d.color = (1.0, 0.84, 0.62)
    sun_d.angle = math.radians(1.6)
    sun_o = bpy.data.objects.new("L_Sun", sun_d)
    s.collection.objects.link(sun_o)
    sun_o.rotation_euler = (Vector((0, 0, 0)) - Vector((-7.5, -5.2, 4.6))).normalized().to_track_quat('-Z', 'Y').to_euler()

    fill_d = bpy.data.lights.new("L_Fill", type='AREA')
    fill_d.energy = 210.0
    fill_d.size = 12.0
    fill_d.color = (0.76, 0.88, 1.0)
    fill_o = bpy.data.objects.new("L_Fill", fill_d)
    s.collection.objects.link(fill_o)
    fill_o.location = (6.8, -9.2, 7.8)
    fill_o.rotation_euler = (Vector((0, 0, 1.2)) - fill_o.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    return s


def imp_model(fn, loc, rz=0.0, sc=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT_DIR, fn))
    added = [o for o in bpy.data.objects if o not in before]
    grp = bpy.data.objects.new("G_" + fn, None)
    bpy.context.scene.collection.objects.link(grp)
    for o in added:
        if o.parent is None:
            o.parent = grp
    grp.location = loc
    grp.rotation_euler = (0, 0, math.radians(rz))
    grp.scale = (sc, sc, sc)


def render_shot_07_dynasties():
    s = setup_cycles_studio()
    imp_model("monument_han_weiyang.glb", (-6.2, 0.6, 0), rz=16, sc=0.88)
    imp_model("monument_tang_foguang.glb", (-2.0, -0.4, 0), rz=10, sc=0.88)
    imp_model("monument_song_tengwang.glb", (2.2, 0.5, 0), rz=-12, sc=0.88)
    imp_model("monument_mingqing_palace.glb", (6.4, -0.4, 0), rz=-18, sc=0.86)

    cd = bpy.data.cameras.new("Cam07")
    cd.lens = 33.0
    co = bpy.data.objects.new("Cam07", cd)
    s.collection.objects.link(co)
    co.location = (0.0, -14.5, 6.2)
    co.rotation_euler = (Vector((0, 0.2, 1.35)) - co.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    s.camera = co
    s.render.filepath = os.path.join(RENDER_DIR, "render_07_five_dynasties_monuments.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered Shot 07!")


def render_shot_08_jiangxi_atlas():
    s = setup_cycles_studio()
    imp_model("monument_song_tengwang.glb", (-4.8, 0.8, 0), rz=18, sc=0.86)
    imp_model("vernacular_ganpai_compound.glb", (-1.5, -0.6, 0), rz=12, sc=0.86)
    imp_model("vernacular_hakka_weiwu_full.glb", (2.0, 0.8, 0), rz=-15, sc=0.86)
    imp_model("vernacular_bailudong_academy.glb", (5.1, -0.6, 0), rz=-18, sc=0.86)

    cd = bpy.data.cameras.new("Cam08")
    cd.lens = 34.0
    co = bpy.data.objects.new("Cam08", cd)
    s.collection.objects.link(co)
    co.location = (0.1, -13.0, 5.9)
    co.rotation_euler = (Vector((0.1, 0.2, 1.15)) - co.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    s.camera = co
    s.render.filepath = os.path.join(RENDER_DIR, "render_08_jiangxi_four_landmarks.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered Shot 08!")


if __name__ == "__main__":
    build_monument_han()
    build_monument_tang()
    build_monument_song_tengwang()
    build_monument_mingqing()
    build_monument_modern()

    build_vernacular_ganpai_full()
    build_vernacular_weiwu_full()
    build_vernacular_bailudong()
    build_vernacular_siheyuan()
    build_vernacular_shanxi()
    build_vernacular_suzhou()
    build_vernacular_huizhou()
    build_vernacular_tulou()
    build_vernacular_lingnan()
    build_vernacular_stilthouse()

    render_shot_07_dynasties()
    render_shot_08_jiangxi_atlas()
