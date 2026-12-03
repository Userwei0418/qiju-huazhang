import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

sys.path.append("/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/blender-pipeline")
from export_monuments_and_compounds import (
    OUT_DIR,
    RENDER_DIR,
    reset_scene,
    make_mat,
    init_arch_mats,
    add_box,
    add_cyl,
    add_stairs,
    add_balustrade,
    add_oriental_pine,
    add_palace_lantern,
    add_lattice_bay,
    add_dougong_cluster,
    add_pitched_roof,
    finish_mesh,
    export_glb,
    setup_cycles_studio,
    imp_model,
)


def init_extended_mats():
    m = init_arch_mats()
    m["lazuli_blue_tile"] = make_mat("M_LazuliBlueTile", "#1A4B8C", metallic=0.18, roughness=0.20, coat=0.86)
    m["green_glaze_han"] = make_mat("M_HanGreenGlaze", "#236954", roughness=0.26, coat=0.78)
    m["red_kiln_brick"] = make_mat("M_KilnRedBrick", "#9A3D2A", roughness=0.68)
    m["minnan_red_brick"] = make_mat("M_MinnanRedBrick", "#AE3B28", roughness=0.58)
    m["tibet_crimson"] = make_mat("M_TibetBaimaRed", "#6E1D1B", roughness=0.74)
    m["dunhuang_cliff"] = make_mat("M_DunhuangSandCliff", "#9E7B52", roughness=0.88)
    m["seaweed_thatch"] = make_mat("M_SeaweedThatch", "#5A5348", roughness=0.92)
    m["crown_crimson"] = make_mat("M_CrownSteelRed", "#9E1F18", metallic=0.32, roughness=0.28, coat=0.45)
    return m


def add_polygonal_eave_roof(bm, center, r_eave, r_top, rise, sides=8, curve_sag=0.26, mat_idx=0, ridge_mat_idx=1, finial_mat_idx=None):
    """Curved polygonal or circular conical/tiered roof (for 天坛祈年殿 circular 36-gon & 应县木塔 octagonal 8-gon!)"""
    cx, cy, cz = center
    nu = 7
    corner_lift = rise * (0.10 if sides <= 12 else 0.03)
    tmp = bmesh.new()
    rings = []
    for iu in range(nu + 1):
        u = iu / nu
        r = r_eave * (1.0 - u) + r_top * u
        z = cz + (u ** (1.0 + curve_sag * 2.0)) * rise
        ring = []
        for iseg in range(sides):
            ang = (2.0 * math.pi * iseg / sides) + (math.pi / sides)
            lift = corner_lift * ((1.0 - u) ** 1.8)
            ring.append(tmp.verts.new((cx + r * math.cos(ang), cy + r * math.sin(ang), z + lift)))
        rings.append(ring)

    for iu in range(nu):
        for iseg in range(sides):
            j = (iseg + 1) % sides
            a, b = rings[iu][iseg], rings[iu][j]
            c, d_v = rings[iu + 1][j], rings[iu + 1][iseg]
            f = tmp.faces.new((a, b, c, d_v))
            f.material_index = mat_idx
            f.smooth = sides > 12

    if r_top < 0.05:
        apex = tmp.verts.new((cx, cy, cz + rise + 0.02))
        for iseg in range(sides):
            j = (iseg + 1) % sides
            f = tmp.faces.new((rings[-1][iseg], rings[-1][j], apex))
            f.material_index = mat_idx
            f.smooth = sides > 12

    bmesh.ops.solidify(tmp, geom=list(tmp.faces), thickness=0.042)
    vmap = {v: bm.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = f.material_index
        nf.smooth = f.smooth
    tmp.free()

    # Radial hip ridges on octagonal / square roofs
    if sides <= 12:
        for iseg in range(sides):
            ang = (2.0 * math.pi * iseg / sides) + (math.pi / sides)
            p_out = (cx + r_eave * 1.01 * math.cos(ang), cy + r_eave * 1.01 * math.sin(ang), cz + corner_lift + 0.02)
            p_in = (cx + max(0.04, r_top) * math.cos(ang), cy + max(0.04, r_top) * math.sin(ang), cz + rise + 0.02)
            add_cyl(bm, p_in, p_out, 0.028, 0.022, 6, True, ridge_mat_idx)
            if finial_mat_idx is not None:
                add_cyl(bm, p_out, (p_out[0] * 1.01, p_out[1] * 1.01, p_out[2] + 0.08), 0.020, 0.005, 6, True, finial_mat_idx)


# ===========================================================================
# PART A: 9 NEW MONUMENTS -> TOTAL 15 DYNASTY MONUMENTS (3 PER ERA!)
# ===========================================================================

# 1. [秦汉 #2] 东汉四合坞堡绿釉望楼庄园 (monument_han_watchtower_manor.glb)
def build_han_watchtower_manor():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.2, 5.0, 0.16), 0.008, 0)
    add_box(bm_base, (-0.85, -0.55, 0.168), (1.65, 1.35, 0.03), 0.002, 2)  # Han manor lotus & duck pond!
    add_box(bm_base, (0.75, 0.45, 0.30), (1.95, 1.95, 0.28), 0.006, 1)
    add_stairs(bm_base, 0.75, -0.78, -0.46, 0.16, 0.44, 0.62, steps=5, tread_mat=0, cheek_mat=0)
    add_oriental_pine(bm_base, -1.85, 1.45, 0.16, scale=0.95, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"], mats["water"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Fortified manor enclosure wall with Que gate + 4-story watchtower core!
    for sy in (-1.95, 1.95):
        add_box(bm_wall, (0, sy, 0.56), (4.45, 0.16, 0.82), 0.004, 0)
    for sx in (-2.18, 2.18):
        add_box(bm_wall, (sx, 0, 0.56), (0.16, 3.96, 0.82), 0.004, 0)
    add_box(bm_wall, (0, -1.96, 0.72), (0.86, 0.22, 1.12), 0.004, 1)
    # 3 stacked tower stories
    for z_c, w_c in ((0.86, 1.32), (1.76, 1.12), (2.58, 0.94)):
        add_box(bm_wall, (0.75, 0.45, z_c), (w_c, w_c, 0.76), 0.004, 2)
        add_lattice_bay(bm_wall, 0.75, 0.45 - w_c * 0.51, z_c, w_c * 0.68, 0.54, frame_mat=1, silk_mat=3, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["rammed_earth"], mats["cinnabar_col"], mats["white_lime"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for z_b, w_b in ((1.26, 1.66), (2.16, 1.46), (2.96, 1.24)):
        add_box(bm_tim, (0.75, 0.45, z_b), (w_b, w_b, 0.08), 0.003, 0)
        add_balustrade(bm_tim, (0.75 - w_b * 0.48, 0.45 - w_b * 0.48, 0), (0.75 + w_b * 0.48, 0.45 - w_b * 0.48, 0), z_b + 0.04, 0.15, 5, 1)
        for sx in (-1, 1):
            for sy in (-1, 1):
                add_dougong_cluster(bm_tim, 0.75 + sx * w_b * 0.42, 0.45 + sy * w_b * 0.42, z_b - 0.14, scale=0.8, mat_red=0, mat_wood=1)
    add_palace_lantern(bm_tim, 0.75 - 0.65, -0.35, 1.22, frame_mat=0, glow_mat=2, scale=0.85)
    add_palace_lantern(bm_tim, 0.75 + 0.65, -0.35, 1.22, frame_mat=0, glow_mat=2, scale=0.85)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Han green-glazed multi-eave watchtower roofs + gate roof!
    add_pitched_roof(bm_roof, (0.75, 0.45, 1.22), 2.12, 2.12, 0.28, curve_sag=0.06, mat_idx=0, ridge_mat_idx=2, hip=True, tile_ribs=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0.75, 0.45, 2.12), 1.88, 1.88, 0.26, curve_sag=0.06, mat_idx=0, ridge_mat_idx=2, hip=True, tile_ribs=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0.75, 0.45, 2.96), 1.68, 1.68, 0.52, curve_sag=0.08, mat_idx=0, ridge_mat_idx=2, hip=True, tile_ribs=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0, -1.96, 1.28), 1.22, 0.68, 0.26, curve_sag=0.06, mat_idx=2, ridge_mat_idx=2, hip=False, tile_ribs=False, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["green_glaze_han"], mats["gilt"], mats["tile_grey"]])

    export_glb("monument_han_watchtower_manor.glb")


# 2. [秦汉 #3] 东汉雅安高颐双石阙与享堂祠院 (monument_han_gaoyi_que.glb)
def build_han_gaoyi_que():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.4, 5.0, 0.16), 0.008, 0)
    add_box(bm_base, (0, -0.25, 0.168), (1.15, 4.2, 0.02), 0.002, 2)  # Spirit Way (神道)
    # Stone guardian lions/bixie (汉代辟邪石兽台)
    for sx in (-0.92, 0.92):
        add_box(bm_base, (sx, -1.85, 0.28), (0.34, 0.52, 0.24), 0.004, 1)
        add_box(bm_base, (sx, -1.82, 0.48), (0.24, 0.42, 0.22), 0.006, 1)
    add_box(bm_base, (0, 1.15, 0.32), (3.45, 1.85, 0.32), 0.008, 1)
    add_stairs(bm_base, 0.0, -0.05, 0.28, 0.16, 0.48, 0.85, steps=6, tread_mat=0, cheek_mat=1)
    add_oriental_pine(bm_base, -2.15, 0.85, 0.16, scale=1.05, trunk_mat=3, leaf_mat=4)
    add_oriental_pine(bm_base, 2.15, 0.85, 0.16, scale=1.02, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_sandstone"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Twin Monumental Carved Red-Sandstone Gaoyi Que Towers (母阙 + 子阙, stone-carved imitation timber!)
    for sx in (-1.42, 1.42):
        add_box(bm_wall, (sx, -0.95, 0.92), (0.64, 0.48, 1.52), 0.006, 0)
        add_box(bm_wall, (sx * 0.72, -0.95, 0.64), (0.38, 0.36, 0.96), 0.005, 0)
    # Rear Offering Hall (汉代石祠享堂)
    add_box(bm_wall, (0, 1.15, 0.96), (2.68, 1.26, 0.96), 0.005, 1)
    for bx in (-0.75, 0.0, 0.75):
        add_lattice_bay(bm_wall, bx, 0.51, 0.94, 0.56, 0.76, frame_mat=0, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["red_sandstone"], mats["white_lime"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # Carved stone-imitation dougong friezes on Que + timber columns on Offering Hall
    for sx in (-1.42, 1.42):
        add_box(bm_tim, (sx, -0.95, 1.72), (0.82, 0.64, 0.16), 0.004, 0)
        add_box(bm_tim, (sx * 0.72, -0.95, 1.16), (0.50, 0.46, 0.12), 0.003, 0)
    for ix in range(-2, 3):
        add_cyl(bm_tim, (ix * 0.56, 0.48, 0.48), (ix * 0.56, 0.48, 1.46), 0.044, 0.038, 12, True, 1)
    add_palace_lantern(bm_tim, -0.84, 0.35, 1.42, frame_mat=1, glow_mat=2, scale=0.88)
    add_palace_lantern(bm_tim, 0.84, 0.35, 1.42, frame_mat=1, glow_mat=2, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["red_sandstone"], mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    for sx in (-1.42, 1.42):
        add_pitched_roof(bm_roof, (sx, -0.95, 1.80), 1.12, 0.92, 0.34, curve_sag=0.08, mat_idx=0, ridge_mat_idx=2, hip=True, tile_ribs=False, finial_mat_idx=1)
        add_pitched_roof(bm_roof, (sx * 0.72, -0.95, 1.22), 0.72, 0.66, 0.22, curve_sag=0.08, mat_idx=0, ridge_mat_idx=2, hip=True, tile_ribs=False, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0, 1.15, 1.46), 3.25, 1.78, 0.54, curve_sag=0.08, mat_idx=0, ridge_mat_idx=0, hip=True, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"], mats["red_sandstone"]])

    export_glb("monument_han_gaoyi_que.glb")


# 3. [隋唐 #2] 唐长安大明宫含元殿（龙尾道翔鸾栖凤双阁巨制）(monument_tang_daming_hanyuan.glb)
def build_tang_daming_hanyuan():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (6.2, 5.4, 0.16), 0.01, 0)
    # Towering Longshouyuan Terrace (龙首原大台) + Flanking Wing Towers Bases + Triple Longweidao Ramps (三折龙尾道)!
    add_box(bm_base, (0, 0.92, 0.62), (4.25, 2.25, 0.92), 0.008, 1)
    add_box(bm_base, (0, 0.92, 1.09), (4.32, 2.32, 0.05), 0.003, 2)
    for sx in (-2.28, 2.28):
        # Xiangluan & Qifeng Wing Pavilion High Bastions (翔鸾阁 · 栖凤阁崇台!)
        add_box(bm_base, (sx, -0.85, 0.68), (1.12, 1.12, 1.04), 0.008, 1)
        add_box(bm_base, (sx, 0.12, 0.56), (0.48, 1.15, 0.80), 0.005, 1)  # Flying corridor pier
    for sx in (-0.88, 0.0, 0.88):
        add_stairs(bm_base, sx, -1.95, -0.20, 0.16, 1.08, 0.58 if sx == 0 else 0.40, steps=14, tread_mat=2, cheek_mat=0)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"], mats["marble_white"]])

    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0.95, 1.56), (3.18, 1.24, 0.92), 0.005, 0)
    for ix in range(-3, 4):
        add_lattice_bay(bm_wall, ix * 0.42, 0.32, 1.54, 0.36, 0.82, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-2.28, 2.28):
        add_box(bm_wall, (sx, -0.85, 1.54), (0.76, 0.76, 0.68), 0.004, 0)
        add_lattice_bay(bm_wall, sx, -1.24, 1.54, 0.52, 0.54, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for ix in range(-4, 5):
        cx = ix * 0.42
        for cy in (0.22, 1.68):
            add_cyl(bm_tim, (cx, cy, 1.11), (cx, cy, 2.02), 0.044, 0.038, 12, True, 0)
            add_dougong_cluster(bm_tim, cx, cy, 1.98, scale=0.88, jump_y=(-0.22 if cy < 0.8 else 0.22), mat_red=0, mat_wood=1)
    # Elevated flying colonnades connecting Main Hall to Xiangluan & Qifeng Towers (飞廊)!
    for sx in (-2.28, 2.28):
        add_box(bm_tim, (sx * 0.86, 0.12, 1.04), (0.85, 1.18, 0.08), 0.003, 0)
        for ky in (-0.35, 0.12, 0.58):
            add_cyl(bm_tim, (sx, ky, 0.96), (sx, ky, 1.62), 0.032, 0.030, 10, True, 0)
        add_palace_lantern(bm_tim, sx, -1.32, 1.82, frame_mat=0, glow_mat=2, scale=0.88)
    for sx in (-1.35, 1.35):
        add_palace_lantern(bm_tim, sx, 0.08, 1.94, frame_mat=0, glow_mat=2, scale=0.95)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Grand Tang Double-Eave Hip Roof with golden Chiwei + Twin Wing Pavilion Roofs + Flying Corridor Roofs!
    add_pitched_roof(bm_roof, (0, 0.95, 1.94), 4.08, 2.18, 0.30, curve_sag=0.14, mat_idx=0, ridge_mat_idx=0, rafter_mat_idx=2, hip=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0, 0.95, 2.24), 3.68, 1.78, 0.68, curve_sag=0.16, mat_idx=0, ridge_mat_idx=0, rafter_mat_idx=2, hip=True, finial_mat_idx=1)
    for sx in (-2.28, 2.28):
        add_pitched_roof(bm_roof, (sx, -0.85, 1.88), 1.28, 1.28, 0.44, curve_sag=0.18, mat_idx=0, ridge_mat_idx=0, rafter_mat_idx=2, hip=True, tile_ribs=False, finial_mat_idx=1)
        add_pitched_roof(bm_roof, (sx, 0.12, 1.62), 0.68, 1.22, 0.22, curve_sag=0.12, mat_idx=0, ridge_mat_idx=0, hip=False, tile_ribs=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"], mats["cinnabar_col"]])

    export_glb("monument_tang_daming_hanyuan.glb")


# 4. [隋唐 #3] 西安大慈恩寺大雁塔（七层楼阁式砖仿木佛塔院落）(monument_tang_dayanta.glb)
def build_tang_dayanta():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.2, 5.0, 0.16), 0.008, 0)
    # Broad square Tang brick terrace (大雁塔高敞方台) + South stairs + Temple pines
    add_box(bm_base, (0, 0.22, 0.36), (3.45, 3.45, 0.40), 0.008, 1)
    add_balustrade(bm_base, (-1.65, -1.46, 0), (-0.48, -1.46, 0), 0.56, 0.14, 4, 0)
    add_balustrade(bm_base, (0.48, -1.46, 0), (1.65, -1.46, 0), 0.56, 0.14, 4, 0)
    add_stairs(bm_base, 0.0, -1.96, -1.48, 0.16, 0.56, 0.82, steps=8, tread_mat=0, cheek_mat=0)
    add_oriental_pine(bm_base, -2.08, -1.35, 0.16, scale=1.02, trunk_mat=2, leaf_mat=3)
    add_oriental_pine(bm_base, 2.08, -1.35, 0.16, scale=0.96, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # 7-story stepped square Tang brick pagoda core + 4-sided arched Buddha niches (券门佛龛)!
    z_cur = 0.56
    tiers_spec = [
        (1.92, 0.58), (1.70, 0.48), (1.50, 0.44),
        (1.32, 0.40), (1.15, 0.36), (0.98, 0.34), (0.82, 0.32),
    ]
    for idx, (w_t, h_t) in enumerate(tiers_spec):
        add_box(bm_wall, (0, 0.22, z_cur + h_t * 0.5), (w_t, w_t, h_t), 0.004, 0)
        # Central arched niche on all 4 faces emitting warm golden Buddha sutra light!
        add_lattice_bay(bm_wall, 0, 0.22 - w_t * 0.505, z_cur + h_t * 0.45, 0.28, h_t * 0.68, frame_mat=1, silk_mat=2, along_x=True)
        add_lattice_bay(bm_wall, 0, 0.22 + w_t * 0.505, z_cur + h_t * 0.45, 0.28, h_t * 0.68, frame_mat=1, silk_mat=2, along_x=True)
        z_cur += h_t + 0.09
    finish_mesh(bm_wall, "YZ_Walls", [mats["rammed_earth"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # Brick-carved imitation pilasters (仿木扁柱阑额) + internal timber stairs core!
    z_cur = 0.56
    for w_t, h_t in tiers_spec:
        for k in (-0.38, -0.15, 0.15, 0.38):
            add_box(bm_tim, (k * w_t, 0.22 - w_t * 0.505, z_cur + h_t * 0.5), (0.03, 0.025, h_t * 0.92), 0.001, 0)
        z_cur += h_t + 0.09
    add_palace_lantern(bm_tim, -0.82, -0.82, 1.08, frame_mat=0, glow_mat=1, scale=0.82)
    add_palace_lantern(bm_tim, 0.82, -0.82, 1.08, frame_mat=0, glow_mat=1, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # 7 corbelled brick eaves (叠涩砖檐) + crowning pyramidal tile roof & golden Xianglun spire (鎏金相轮宝刹)!
    z_cur = 0.56
    for idx, (w_t, h_t) in enumerate(tiers_spec):
        eave_z = z_cur + h_t
        if idx < 6:
            for st in range(3):
                ew = w_t + 0.08 + st * 0.07
                add_box(bm_roof, (0, 0.22, eave_z + st * 0.03), (ew, ew, 0.032), 0.002, 0)
        else:
            add_polygonal_eave_roof(bm_roof, (0, 0.22, eave_z), 0.68, 0.03, 0.38, sides=4, curve_sag=0.20, mat_idx=1, ridge_mat_idx=1, finial_mat_idx=2)
            add_cyl(bm_roof, (0, 0.22, eave_z + 0.38), (0, 0.22, eave_z + 0.78), 0.08, 0.012, 16, True, 2)
        z_cur += h_t + 0.09
    finish_mesh(bm_roof, "YZ_Roof", [mats["gan_brick"], mats["tile_grey"], mats["gilt"]])

    export_glb("monument_tang_dayanta.glb")


# 5. [五代两宋 #2] 山西应县佛宫寺释迦塔（八角五层六檐纯木高塔）(monument_song_yingxian_pagoda.glb)
def build_song_yingxian_pagoda():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.2, 5.2, 0.16), 0.008, 0)
    # Two-tier stone platform: lower square, upper octagonal Sumeru base!
    add_box(bm_base, (0, 0, 0.24), (3.65, 3.65, 0.18), 0.006, 0)
    add_cyl(bm_base, (0, 0, 0.33), (0, 0, 0.54), 1.72, 1.68, 8, False, 1)
    add_stairs(bm_base, 0.0, -2.18, -1.78, 0.16, 0.54, 0.74, steps=7, tread_mat=0, cheek_mat=1)
    add_oriental_pine(bm_base, -2.05, 1.55, 0.16, scale=0.95, trunk_mat=2, leaf_mat=3)
    add_oriental_pine(bm_base, 2.05, -1.45, 0.16, scale=0.88, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    oct_tiers = [
        (1.32, 0.62),  # 1F (+ lower Fujiie skirt eave!)
        (1.18, 0.54),  # 2F
        (1.05, 0.50),  # 3F
        (0.93, 0.46),  # 4F
        (0.82, 0.44),  # 5F
    ]

    bm_wall = bmesh.new()
    z_c = 0.54
    for r_w, h_w in oct_tiers:
        add_cyl(bm_wall, (0, 0, z_c), (0, 0, z_c + h_w), r_w * 0.84, r_w * 0.84, 8, False, 0)
        add_lattice_bay(bm_wall, 0, -r_w * 0.80, z_c + h_w * 0.5, 0.38, h_w * 0.72, frame_mat=1, silk_mat=2, along_x=True)
        z_c += h_w + 0.12
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # Double ring of 32 octagonal perimeter columns + Pingzuo balconies + 54 types of Dougong!
    z_c = 0.54
    for idx, (r_w, h_w) in enumerate(oct_tiers):
        for k in range(8):
            ang = (2.0 * math.pi * k / 8) + (math.pi / 8)
            px, py = r_w * 0.94 * math.cos(ang), r_w * 0.94 * math.sin(ang)
            add_cyl(bm_tim, (px, py, z_c), (px, py, z_c + h_w), 0.038, 0.034, 10, True, 0)
            add_dougong_cluster(bm_tim, px, py, z_c + h_w - 0.06, scale=0.72, mat_red=0, mat_wood=1)
        if idx > 0:
            # Octagonal Pingzuo balcony ring
            add_cyl(bm_tim, (0, 0, z_c - 0.04), (0, 0, z_c + 0.06), r_w * 1.06, r_w * 1.06, 8, False, 0)
        z_c += h_w + 0.12
    add_palace_lantern(bm_tim, -0.78, -1.28, 1.04, frame_mat=0, glow_mat=2, scale=0.78)
    add_palace_lantern(bm_tim, 0.78, -1.28, 1.04, frame_mat=0, glow_mat=2, scale=0.78)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # 1F lower Fujiie skirt eave (副阶周匝) + 5 main octagonal upturned eaves + towering iron-gilt Spire (铁刹)!
    add_polygonal_eave_roof(bm_roof, (0, 0, 0.88), 1.72, 1.24, 0.18, sides=8, curve_sag=0.26, mat_idx=0, ridge_mat_idx=0, finial_mat_idx=1)
    z_c = 0.54
    for idx, (r_w, h_w) in enumerate(oct_tiers):
        ez = z_c + h_w
        if idx < 4:
            add_polygonal_eave_roof(bm_roof, (0, 0, ez - 0.02), r_w * 1.34, r_w * 0.82, 0.20, sides=8, curve_sag=0.28, mat_idx=0, ridge_mat_idx=0, finial_mat_idx=1)
        else:
            add_polygonal_eave_roof(bm_roof, (0, 0, ez - 0.02), r_w * 1.36, 0.04, 0.52, sides=8, curve_sag=0.32, mat_idx=0, ridge_mat_idx=0, finial_mat_idx=1)
            # 10-meter gilded iron spire (相轮仰月宝珠铁刹)
            add_cyl(bm_roof, (0, 0, ez + 0.50), (0, 0, ez + 1.16), 0.085, 0.012, 16, True, 1)
        z_c += h_w + 0.12
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("monument_song_yingxian_pagoda.glb")


# 6. [五代两宋 #3] 太原晋祠圣母殿与鱼沼飞梁十字水桥 (monument_song_jinci_hall.glb)
def build_song_jinci_hall():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.6, 5.4, 0.16), 0.008, 0)
    # Square Yuzhao Spring Pool (鱼沼碧泉) + Iconic Cruciform Stone Flying Bridge (鱼沼飞梁 · 中国最早十字立交桥!)
    add_box(bm_base, (0, -1.28, 0.165), (3.85, 1.85, 0.03), 0.002, 2)
    add_box(bm_base, (0, -1.28, 0.34), (0.86, 2.02, 0.12), 0.004, 1)  # N-S bridge deck
    add_box(bm_base, (0, -1.28, 0.32), (2.45, 0.72, 0.10), 0.004, 1)  # E-W cross wings!
    add_balustrade(bm_base, (-0.40, -2.22, 0), (-0.40, -0.34, 0), 0.40, 0.13, 5, 1)
    add_balustrade(bm_base, (0.40, -2.22, 0), (0.40, -0.34, 0), 0.40, 0.13, 5, 1)
    # Shengmudian Hall stone platform
    add_box(bm_base, (0, 0.88, 0.34), (4.15, 2.35, 0.36), 0.008, 0)
    add_oriental_pine(bm_base, -2.25, 0.45, 0.16, scale=1.08, trunk_mat=3, leaf_mat=4)  # 周柏唐槐!
    add_oriental_pine(bm_base, 2.25, 1.55, 0.16, scale=0.95, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["water"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Deep recessed front veranda ("副阶周匝 · 前廊深两间") -> front lattice wall set back to y = 0.45!
    add_box(bm_wall, (0, 1.08, 1.06), (3.08, 1.32, 1.08), 0.005, 0)
    for bx in (-0.95, 0.0, 0.95):
        add_lattice_bay(bm_wall, bx, 0.41, 1.04, 0.68, 0.88, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["palace_red_wall"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # Famous 8 Carved Coiling-Dragon Front Columns (北宋木雕盘龙柱!) with pronounced Song corner rise & lean!
    xs = [-1.68 + i * 0.56 for i in range(7)]
    for ix, cx in enumerate(xs):
        rise = abs(ix - 3.0) * 0.015
        add_cyl(bm_tim, (cx, -0.12, 0.52), (cx * 0.985, -0.10, 1.48 + rise), 0.048, 0.042, 14, True, 0)
        # Helical gilt dragon coil rings around front columns!
        for kz in range(4):
            hz = 0.72 + kz * 0.18
            add_cyl(bm_tim, (cx, -0.12, hz), (cx, -0.12, hz + 0.045), 0.062, 0.058, 10, True, 2)
        add_dougong_cluster(bm_tim, cx * 0.985, -0.10, 1.46 + rise, scale=0.88, jump_y=-0.22, mat_red=0, mat_wood=1)
        add_cyl(bm_tim, (cx, 1.85, 0.52), (cx, 1.85, 1.52 + rise), 0.044, 0.038, 12, True, 0)
    add_palace_lantern(bm_tim, -1.12, -0.28, 1.44, frame_mat=0, glow_mat=3, scale=0.90)
    add_palace_lantern(bm_tim, 1.12, -0.28, 1.44, frame_mat=0, glow_mat=3, scale=0.90)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["gilt"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Glazed green-edged Song Double-Eave Xieshan Roof (重檐歇山顶 · 琉璃剪边反宇飞檐)!
    add_pitched_roof(bm_roof, (0, 0.88, 1.48), 4.18, 2.52, 0.30, curve_sag=0.30, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=True, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 0.96, 1.82), 3.56, 1.92, 0.72, curve_sag=0.34, mat_idx=0, ridge_mat_idx=1, rafter_mat_idx=3, hip=False, finial_mat_idx=2)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["tile_green"], mats["gilt"], mats["cinnabar_col"]])

    export_glb("monument_song_jinci_hall.glb")


# 7. [元明清 #2] 北京天坛祈年殿（三台汉白玉圆坛 · 三重檐蓝琉璃金顶圆殿 · 样式雷镇馆烫样）(monument_mingqing_qiniandian.glb)
def build_mingqing_qiniandian():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.6, 5.6, 0.16), 0.008, 0)
    # Three-tier circular White Marble Qigutan Altar (三层汉白玉圆形祈谷坛 + 雕栏螭首)!
    for r_t, z_c, h_t in ((2.38, 0.28, 0.24), (1.98, 0.50, 0.22), (1.62, 0.70, 0.20)):
        add_cyl(bm_base, (0, 0, z_c - h_t * 0.5), (0, 0, z_c + h_t * 0.5), r_t, r_t * 0.985, 48, True, 1)
        # Circular marble balustrade ring
        add_cyl(bm_base, (0, 0, z_c + h_t * 0.5), (0, 0, z_c + h_t * 0.5 + 0.11), r_t * 0.97, r_t * 0.97, 36, False, 1)
    # Four cardinal stairways (四面丹陛出阶)
    add_stairs(bm_base, 0.0, -2.55, -1.52, 0.16, 0.80, 0.72, steps=12, tread_mat=1, cheek_mat=1)
    add_stairs(bm_base, 0.0, 2.55, 1.52, 0.16, 0.80, 0.68, steps=12, tread_mat=1, cheek_mat=1)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"]])

    bm_wall = bmesh.new()
    # Circular crimson lattice rotunda wall (圆形菱花隔扇坛墙)
    add_cyl(bm_wall, (0, 0, 0.80), (0, 0, 1.82), 1.14, 1.14, 24, True, 0)
    add_cyl(bm_wall, (0, 0, 0.92), (0, 0, 1.68), 1.155, 1.155, 12, False, 2)
    finish_mesh(bm_wall, "YZ_Walls", [mats["palace_red_wall"], mats["gilt"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # 4 Central Dragon-Well Pillars (四季龙井巨柱) + 12 Months Gold Pillars + 12 Shichen Eave Pillars = 28 Columns!
    for i in range(4):
        a = math.pi * 0.25 + i * math.pi * 0.5
        add_cyl(bm_tim, (0.42 * math.cos(a), 0.42 * math.sin(a), 0.80), (0.42 * math.cos(a), 0.42 * math.sin(a), 2.95), 0.062, 0.056, 16, True, 2)
    for i in range(12):
        a = 2.0 * math.pi * i / 12
        add_cyl(bm_tim, (1.22 * math.cos(a), 1.22 * math.sin(a), 0.80), (1.22 * math.cos(a), 1.22 * math.sin(a), 1.86), 0.044, 0.040, 12, True, 0)
        add_dougong_cluster(bm_tim, 1.22 * math.cos(a), 1.22 * math.sin(a), 1.82, scale=0.68, mat_red=0, mat_wood=2)
    add_palace_lantern(bm_tim, -0.68, -1.28, 1.76, frame_mat=0, glow_mat=3, scale=0.88)
    add_palace_lantern(bm_tim, 0.68, -1.28, 1.76, frame_mat=0, glow_mat=3, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tile_green"], mats["gilt"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Iconic Triple-Eave Deep Lazuli-Blue Glazed Conical Roof + Massive Gilded Ball Finial (三重檐青蓝琉璃瓦鎏金宝顶)!
    add_polygonal_eave_roof(bm_roof, (0, 0, 1.82), 1.66, 1.06, 0.34, sides=36, curve_sag=0.26, mat_idx=0, ridge_mat_idx=1)
    add_polygonal_eave_roof(bm_roof, (0, 0, 2.26), 1.42, 0.84, 0.36, sides=36, curve_sag=0.28, mat_idx=0, ridge_mat_idx=1)
    add_polygonal_eave_roof(bm_roof, (0, 0, 2.72), 1.18, 0.04, 0.88, sides=36, curve_sag=0.34, mat_idx=0, ridge_mat_idx=1)
    add_cyl(bm_roof, (0, 0, 3.60), (0, 0, 4.02), 0.11, 0.015, 24, True, 1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["lazuli_blue_tile"], mats["gilt"]])

    export_glb("monument_mingqing_qiniandian.glb")


# 8. [元明清 #3] 明代西安钟楼（四通十字券洞高台 · 重檐三滴水四角攒尖城楼）(monument_mingqing_belltower.glb)
def build_mingqing_belltower():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.4, 5.4, 0.16), 0.008, 0)
    # Massive square Ming grey-brick fortress base with 4 intersecting arched traffic vaults (四方十字券洞城台)!
    add_box(bm_base, (0, 0, 0.72), (3.65, 3.65, 1.12), 0.01, 1)
    add_box(bm_base, (0, 0, 1.30), (3.76, 3.76, 0.08), 0.005, 2)
    add_balustrade(bm_base, (-1.78, -1.78, 0), (1.78, -1.78, 0), 1.34, 0.16, 8, 2)
    add_balustrade(bm_base, (-1.78, 1.78, 0), (1.78, 1.78, 0), 1.34, 0.16, 8, 2)
    # 4 directional arched city-gate portals
    add_cyl(bm_base, (0, -1.84, 0.56), (0, 1.84, 0.56), 0.42, 0.42, 20, True, 3)
    add_cyl(bm_base, (-1.84, 0, 0.56), (1.84, 0, 0.56), 0.42, 0.42, 20, True, 3)
    add_stairs(bm_base, -1.32, 1.82, 2.38, 0.16, 1.28, 0.62, steps=11, tread_mat=0, cheek_mat=2)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["gan_brick"], mats["marble_white"], mats["stone_dark"]])

    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0, 1.82), (2.15, 2.15, 0.96), 0.005, 0)
    add_box(bm_wall, (0, 0, 2.68), (1.72, 1.72, 0.76), 0.005, 0)
    for dy in (-1.08, 1.08):
        add_lattice_bay(bm_wall, 0, dy, 1.82, 1.48, 0.78, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["palace_red_wall"], mats["gilt"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for sx in (-1.22, -0.42, 0.42, 1.22):
        for sy in (-1.22, 1.22):
            add_cyl(bm_tim, (sx, sy, 1.34), (sx, sy, 2.26), 0.040, 0.036, 12, True, 0)
    # Suspended Giant Jingyun Bronze Bell (景云大钟架) on northwest corner of terrace!
    add_cyl(bm_tim, (-1.38, -1.38, 1.34), (-1.38, -1.38, 1.68), 0.12, 0.07, 14, True, 2)
    for sx in (-1.32, 1.32):
        add_palace_lantern(bm_tim, sx, -1.32, 2.18, frame_mat=0, glow_mat=3, scale=0.92)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tile_green"], mats["gilt"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Ming "重檐三滴水" Emerald-Green Glazed Pyramidal Crown + Golden Zhenjin Baoding!
    add_pitched_roof(bm_roof, (0, 0, 2.18), 3.12, 3.12, 0.30, curve_sag=0.24, mat_idx=1, ridge_mat_idx=2, hip=True, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 0, 2.66), 2.72, 2.72, 0.30, curve_sag=0.26, mat_idx=1, ridge_mat_idx=2, hip=True, finial_mat_idx=2)
    add_polygonal_eave_roof(bm_roof, (0, 0, 3.12), 1.62, 0.04, 0.72, sides=4, curve_sag=0.30, mat_idx=1, ridge_mat_idx=2, finial_mat_idx=2)
    add_cyl(bm_roof, (0, 0, 3.84), (0, 0, 4.18), 0.095, 0.014, 16, True, 2)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["tile_green"], mats["gilt"]])

    export_glb("monument_mingqing_belltower.glb")


# 9. [近现代 #2] ★江西景德镇御窑博物馆（当代红砖双曲拱壳群院落）(monument_modern_jingdezhen_vault.glb)
def build_modern_jingdezhen_vault():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.8, 5.2, 0.16), 0.008, 0)
    # Sunken Imperial Kiln Archaeological Pit & Reflecting Mirror Pool!
    add_box(bm_base, (-1.15, -0.55, 0.165), (2.45, 3.25, 0.03), 0.002, 2)
    add_box(bm_base, (0.65, -1.45, 0.18), (0.65, 1.45, 0.05), 0.003, 1)  # Sunken amphitheater steps
    add_oriental_pine(bm_base, -2.25, 1.55, 0.16, scale=0.95, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_kiln_brick"], mats["water"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Low warm recycled kiln-brick side piers & arched glass end-curtains!
    vaults = [(-0.85, 0.65, 0.92, 2.85, 1.25), (0.35, -0.15, 1.08, 3.65, 1.56), (1.58, 0.45, 0.86, 2.65, 1.15)]
    for vx, vy, r_v, len_v, h_v in vaults:
        for sx in (-r_v * 0.92, r_v * 0.92):
            add_box(bm_wall, (vx + sx, vy, 0.46), (0.14, len_v, 0.62), 0.003, 0)
        add_box(bm_wall, (vx, vy - len_v * 0.48, h_v * 0.52), (r_v * 1.65, 0.04, h_v * 0.78), 0.002, 1)
        add_box(bm_wall, (vx, vy, 0.32), (r_v * 1.2, len_v * 0.65, 0.28), 0.002, 2)
    finish_mesh(bm_wall, "YZ_Walls", [mats["red_kiln_brick"], mats["glass_color"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # Internal structural steel-brick ribs visible when roof vaults lift!
    for vx, vy, r_v, len_v, h_v in vaults:
        for ky in range(-2, 3):
            ry = vy + ky * (len_v * 0.2)
            for ia in range(12):
                a0 = math.pi * (ia / 12)
                a1 = math.pi * ((ia + 1) / 12)
                p0 = (vx + r_v * 0.88 * math.cos(a0), ry, 0.55 + (h_v - 0.55) * math.sin(a0))
                p1 = (vx + r_v * 0.88 * math.cos(a1), ry, 0.55 + (h_v - 0.55) * math.sin(a1))
                add_cyl(bm_tim, p0, p1, 0.026, 0.026, 8, True, 0)
    add_palace_lantern(bm_tim, 0.35, -1.85, 1.22, frame_mat=0, glow_mat=1, scale=0.85)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["dark_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Studio Zhu Pei's Iconic Parabolic Recycled Red-Kiln-Brick Barrel Vault Shells (景德镇挛窑双曲红砖拱壳群)!
    for vx, vy, r_v, len_v, h_v in vaults:
        tmp = bmesh.new()
        segs_a, segs_y = 24, 10
        grid = []
        for iy in range(segs_y + 1):
            v_norm = -0.5 + (iy / segs_y)
            y_pos = vy + v_norm * len_v
            # Subtle hyperboloid waisting in middle!
            waist = 1.0 - 0.08 * (1.0 - (2.0 * v_norm) ** 2)
            row = []
            for ia in range(segs_a + 1):
                ang = math.pi * (ia / segs_a)
                xp = vx + (r_v * waist) * math.cos(ang)
                zp = 0.52 + (h_v - 0.52) * waist * math.sin(ang)
                row.append(tmp.verts.new((xp, y_pos, zp)))
            grid.append(row)
        for iy in range(segs_y):
            for ia in range(segs_a):
                f = tmp.faces.new((grid[iy][ia], grid[iy][ia + 1], grid[iy + 1][ia + 1], grid[iy + 1][ia]))
                f.material_index = 0
                f.smooth = True
        bmesh.ops.solidify(tmp, geom=list(tmp.faces), thickness=0.065)
        vmap = {v: bm_roof.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm_roof.faces.new([vmap[v] for v in f.verts])
            nf.material_index = 0
            nf.smooth = f.smooth
        tmp.free()
    finish_mesh(bm_roof, "YZ_Roof", [mats["red_kiln_brick"]])

    export_glb("monument_modern_jingdezhen_vault.glb")


# 10. [近现代 #3] 现代“东方之冠”巨型钢构层叠斗拱国家馆 (monument_modern_crown_pavilion.glb)
def build_modern_crown_pavilion():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.8, 5.6, 0.16), 0.008, 0)
    add_box(bm_base, (0, 0, 0.30), (4.45, 4.25, 0.28), 0.008, 1)  # Broad Jiuzhou Landscape Podium
    add_box(bm_base, (0, -2.18, 0.168), (4.85, 0.86, 0.025), 0.002, 2)  # Reflecting pool
    add_stairs(bm_base, 0.0, -2.55, -1.95, 0.16, 0.44, 1.35, steps=6, tread_mat=0, cheek_mat=1)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["water"]])

    bm_wall = bmesh.new()
    # 4 Monumental Corner Megacolumns + Recessed Central Glass Exhibition Atrium!
    for sx in (-1.18, 1.18):
        for sy in (-1.18, 1.18):
            add_box(bm_wall, (sx, sy, 1.26), (0.58, 0.58, 1.64), 0.005, 0)
    add_box(bm_wall, (0, 0, 1.18), (1.85, 1.85, 1.32), 0.004, 1)
    add_box(bm_wall, (0, 0, 1.15), (1.65, 1.65, 1.18), 0.002, 2)
    finish_mesh(bm_wall, "YZ_Walls", [mats["crown_crimson"], mats["glass_color"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # Interlocking Megatruss Steel-Dougong Grid ("现代巨型钢构九宫格斗拱")!
    levels = [
        (2.08, 2.95, 0.20),
        (2.38, 3.45, 0.20),
        (2.68, 3.98, 0.22),
        (3.00, 4.55, 0.24),
    ]
    for z_l, span_l, h_l in levels:
        for k in (-0.36, 0.0, 0.36):
            add_box(bm_tim, (0, k * span_l, z_l), (span_l, 0.16, h_l), 0.003, 0)
            add_box(bm_tim, (k * span_l, 0, z_l), (0.16, span_l, h_l), 0.003, 0)
    add_palace_lantern(bm_tim, -0.75, -1.35, 1.92, frame_mat=0, glow_mat=1, scale=0.88)
    add_palace_lantern(bm_tim, 0.75, -1.35, 1.92, frame_mat=0, glow_mat=1, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["crown_crimson"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Topmost monumental cantilevered red crown deck + glass skylight grid!
    add_box(bm_roof, (0, 0, 3.30), (5.05, 5.05, 0.24), 0.005, 0)
    for kx in (-1.2, 0.0, 1.2):
        add_box(bm_roof, (kx, 0, 3.44), (0.58, 4.25, 0.05), 0.002, 1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["crown_crimson"], mats["glass_color"]])

    export_glb("monument_modern_crown_pavilion.glb")


# ===========================================================================
# PART B: 8 NEW JIANGXI & PAN-CHINA REGIONAL VERNACULAR COMPOUNDS
#         (82 + 10 + 8 = EXACTLY 100 GLBs MILESTONE!!)
# ===========================================================================

# 11. [★江西吉安] 庐陵渼陂古村永慕堂红石鳌鱼脊宗祠 (vernacular_jian_ancestral.glb)
def build_jx_jian_ancestral():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.2, 5.4, 0.16), 0.008, 0)
    add_box(bm_base, (0, -1.85, 0.165), (3.65, 1.05, 0.03), 0.002, 2)  # Half-moon ancestral pond (泮池)
    add_box(bm_base, (0, 0.35, 0.26), (3.85, 3.45, 0.20), 0.006, 1)
    add_oriental_pine(bm_base, -2.12, -1.45, 0.16, scale=0.95, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_sandstone"], mats["water"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    for sx in (-1.82, 1.82):
        add_box(bm_wall, (sx, 0.35, 1.05), (0.14, 3.38, 1.58), 0.004, 0)
    # Elaborate Luling 3-bay Stepped Ceremonial Gatehouse (庐陵牌楼式鳌鱼门楼)!
    add_box(bm_wall, (0, -1.32, 1.18), (2.25, 0.22, 1.85), 0.005, 1)
    for sx in (-1.38, 1.38):
        add_box(bm_wall, (sx, -1.32, 0.96), (0.88, 0.18, 1.42), 0.004, 0)
    add_lattice_bay(bm_wall, 0, -1.20, 0.92, 0.96, 1.24, frame_mat=1, silk_mat=2, along_x=True)
    add_box(bm_wall, (0, 1.45, 1.08), (3.56, 1.18, 1.62), 0.005, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["gan_brick"], mats["red_sandstone"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for ix in range(-2, 3):
        add_cyl(bm_tim, (ix * 0.68, 0.78, 0.36), (ix * 0.68, 0.78, 1.78), 0.048, 0.042, 14, True, 0)
    add_palace_lantern(bm_tim, -0.56, -1.46, 1.62, frame_mat=0, glow_mat=1, scale=0.88)
    add_palace_lantern(bm_tim, 0.56, -1.46, 1.62, frame_mat=0, glow_mat=1, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Soaring upturned Luling Aoyu-Fish-Dragon Main Ridge (吉安庐陵高翘鳌鱼脊)!
    add_pitched_roof(bm_roof, (0, -1.32, 2.08), 2.58, 0.88, 0.44, curve_sag=0.36, mat_idx=0, ridge_mat_idx=0, hip=False, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0, 1.42, 1.88), 3.78, 1.56, 0.58, curve_sag=0.32, mat_idx=0, ridge_mat_idx=0, hip=False, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_jian_ancestral.glb")


# 12. [★江西鹰潭] 龙虎山嗣汉天师府皇家道宫院落 (vernacular_yingtan_tianshi.glb)
def build_jx_yingtan_tianshi():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.4, 5.4, 0.16), 0.008, 0)
    # Octagonal Taiji Bagua Courtyard Stone Medallion (太极八卦丹墀)!
    add_cyl(bm_base, (0, -0.22, 0.165), (0, -0.22, 0.20), 0.82, 0.82, 8, False, 1)
    add_box(bm_base, (0, 1.35, 0.32), (3.85, 1.68, 0.32), 0.008, 1)
    add_oriental_pine(bm_base, -1.85, -0.25, 0.16, scale=1.08, trunk_mat=2, leaf_mat=3)
    add_oriental_pine(bm_base, 1.85, -0.25, 0.16, scale=1.05, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Crimson Daoist Palace Compound Walls + Triple Ceremonial仪门 + Jade Emperor Hall!
    for sx in (-2.28, 2.28):
        add_box(bm_wall, (sx, 0, 0.68), (0.14, 4.65, 1.05), 0.004, 0)
    add_box(bm_wall, (0, -2.05, 0.86), (2.65, 0.72, 1.38), 0.005, 0)
    add_lattice_bay(bm_wall, 0, -2.42, 0.82, 0.92, 1.08, frame_mat=1, silk_mat=2, along_x=True)
    add_box(bm_wall, (0, 1.35, 1.06), (3.15, 1.24, 1.18), 0.005, 0)
    for bx in (-0.88, 0.0, 0.88):
        add_lattice_bay(bm_wall, bx, 0.72, 1.04, 0.68, 0.92, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["palace_red_wall"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for ix in range(-3, 4):
        add_cyl(bm_tim, (ix * 0.54, 0.66, 0.48), (ix * 0.54, 0.66, 1.66), 0.044, 0.038, 12, True, 0)
    # Bronze Daoist Bagua Incense Cauldron in courtyard center
    add_cyl(bm_tim, (0, -0.22, 0.20), (0, -0.22, 0.62), 0.14, 0.18, 12, True, 1)
    add_palace_lantern(bm_tim, -0.92, -2.46, 1.42, frame_mat=0, glow_mat=2, scale=0.85)
    add_palace_lantern(bm_tim, 0.92, -2.46, 1.42, frame_mat=0, glow_mat=2, scale=0.85)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["gilt"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, -2.05, 1.54), 3.05, 1.15, 0.46, curve_sag=0.28, mat_idx=1, ridge_mat_idx=2, hip=False, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 1.35, 1.66), 3.78, 1.78, 0.68, curve_sag=0.30, mat_idx=0, ridge_mat_idx=1, hip=True, finial_mat_idx=2)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["tile_green"], mats["gilt"]])

    export_glb("vernacular_yingtan_tianshi.glb")


# 13. [★江西新余/赣西] 分宜万年石拱廊桥与临水祠宅 (vernacular_xinyu_bridge_clan.glb)
def build_jx_xinyu_bridge():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.6, 5.0, 0.14), 0.008, 0)
    # Yuanhe River Channel (-Y half) + 5-Arch Granite Stone Bridge with Cutwater Piers (分水尖多孔石拱万年桥)!
    add_box(bm_base, (0, -0.95, 0.148), (5.4, 2.35, 0.03), 0.002, 2)
    add_box(bm_base, (0, -0.95, 0.62), (5.2, 0.82, 0.24), 0.006, 0)
    for px in (-1.92, -0.96, 0.0, 0.96, 1.92):
        add_box(bm_base, (px, -0.95, 0.36), (0.28, 1.08, 0.44), 0.005, 1)  # Pointed cutwater piers
    add_balustrade(bm_base, (-2.5, -1.32, 0), (2.5, -1.32, 0), 0.74, 0.14, 10, 3)
    add_balustrade(bm_base, (-2.5, -0.58, 0), (2.5, -0.58, 0), 0.74, 0.14, 10, 3)
    add_oriental_pine(bm_base, -2.18, 1.45, 0.14, scale=0.92, trunk_mat=4, leaf_mat=5)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["red_sandstone"], mats["water"], mats["marble_white"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Waterside Clan Hall on North bank (+Y)
    add_box(bm_wall, (0.35, 1.38, 0.78), (3.15, 1.38, 1.24), 0.005, 0)
    add_lattice_bay(bm_wall, 0.35, 0.68, 0.78, 1.85, 0.92, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["red_sandstone"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # Covered Bridge Pavilion (桥心镇水飞阁) columns!
    for sx in (-0.42, 0.42):
        for sy in (-1.28, -0.62):
            add_cyl(bm_tim, (sx, sy, 0.74), (sx, sy, 1.52), 0.036, 0.032, 12, True, 0)
    add_palace_lantern(bm_tim, -0.45, -1.34, 1.46, frame_mat=0, glow_mat=1, scale=0.82)
    add_palace_lantern(bm_tim, 0.45, -1.34, 1.46, frame_mat=0, glow_mat=1, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, -0.95, 1.52), 1.32, 1.12, 0.46, curve_sag=0.34, mat_idx=0, ridge_mat_idx=0, hip=True, tile_ribs=False, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0.35, 1.38, 1.40), 3.48, 1.68, 0.48, curve_sag=0.24, mat_idx=0, ridge_mat_idx=0, hip=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_xinyu_bridge_clan.glb")


# 14. [闽南泉州] 红砖镜面墙燕尾脊“皇宫起”古厝 (vernacular_minnan_redbrick.glb)
def build_minnan_redbrick():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.4, 5.2, 0.16), 0.008, 0)  # Quanzhou white granite slab courtyard (泉州白石埕)
    add_box(bm_base, (0, 0.15, 0.22), (4.65, 4.15, 0.12), 0.006, 1)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"]])

    bm_wall = bmesh.new()
    # Two-advance Minnan Red-Brick Mansion + Left/Right Hul厝 wings ("三间张双护龙")!
    add_box(bm_wall, (0, 1.25, 0.88), (2.78, 1.18, 1.22), 0.005, 0)
    add_box(bm_wall, (0, -0.95, 0.78), (2.78, 0.98, 1.02), 0.005, 0)
    # Recessed TaZiShou Porch (凹寿门厅!)
    add_lattice_bay(bm_wall, 0, -1.45, 0.76, 1.18, 0.88, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-1.85, 1.85):
        add_box(bm_wall, (sx, 0.15, 0.76), (0.76, 3.35, 0.98), 0.004, 0)
    finish_mesh(bm_wall, "YZ_Walls", [mats["minnan_red_brick"], mats["marble_white"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for sx in (-0.65, 0.65):
        add_cyl(bm_tim, (sx, -1.42, 0.28), (sx, -1.42, 1.26), 0.038, 0.035, 12, True, 0)
        add_cyl(bm_tim, (sx, 0.62, 0.28), (sx, 0.62, 1.46), 0.042, 0.038, 12, True, 0)
    add_palace_lantern(bm_tim, -0.52, -1.52, 1.22, frame_mat=0, glow_mat=1, scale=0.82)
    add_palace_lantern(bm_tim, 0.52, -1.52, 1.22, frame_mat=0, glow_mat=1, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Iconic Minnan Red-Tile Curved Roofs with Soaring Bifurcated Swallowtail Ridge Horns (高翘双叉燕尾脊)!
    for ry, rz, rh in ((1.25, 1.48, 0.48), (-0.95, 1.28, 0.38)):
        add_pitched_roof(bm_roof, (0, ry, rz), 3.05, 1.42, rh, curve_sag=0.38, mat_idx=0, ridge_mat_idx=1, hip=False, finial_mat_idx=1)
        for sx in (-1.52, 1.52):
            add_cyl(bm_roof, (sx * 0.92, ry, rz + rh + 0.04), (sx * 1.12, ry, rz + rh + 0.38), 0.038, 0.010, 8, True, 1)
    for sx in (-1.85, 1.85):
        add_pitched_roof(bm_roof, (sx, 0.15, 1.25), 0.96, 3.55, 0.32, curve_sag=0.25, mat_idx=0, ridge_mat_idx=2, hip=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["minnan_red_brick"], mats["gilt"], mats["tile_grey"]])

    export_glb("vernacular_minnan_redbrick.glb")


# 15. [雪域西藏] 拉萨藏式梯形收分白石红宫碉房宗堡 (vernacular_tibet_dzong.glb)
def build_tibet_dzong():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.4, 5.2, 0.16), 0.008, 0)
    add_box(bm_base, (0, 0.35, 0.42), (4.55, 3.65, 0.52), 0.01, 0)  # Mountain rock terrace
    # Zigzag Tibetan pilgrimage stone stairs ("之字形登城石阶")!
    add_stairs(bm_base, -0.65, -2.08, -1.48, 0.16, 0.68, 0.68, steps=8, tread_mat=1, cheek_mat=0)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"]])

    bm_wall = bmesh.new()
    # Iconic battered trapezoidal white-stone fortress walls + Upper Crimson Baima-Grass Frieze (白石梯形收分高墙 + 绛红白玛草墙带)!
    add_cyl(bm_wall, (0, 0.35, 0.68), (0, 0.35, 2.08), 2.15, 1.86, 4, False, 0)  # Rotated or box-battered
    bm_wall.clear()
    # Battered lower White Palace + upper Red Palace core!
    tmp = bmesh.new()
    v_bot = [tmp.verts.new((sx * 1.95, 0.35 + sy * 1.45, 0.68)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    v_top = [tmp.verts.new((sx * 1.72, 0.35 + sy * 1.28, 2.06)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        j = (i + 1) % 4
        f = tmp.faces.new((v_bot[i], v_bot[j], v_top[j], v_top[i]))
        f.material_index = 0
    f_cap = tmp.faces.new(v_top)
    f_cap.material_index = 0
    vmap = {v: bm_wall.verts.new(v.co) for v in tmp.verts}
    for f in tmp.faces:
        nf = bm_wall.faces.new([vmap[v] for v in f.verts])
        nf.material_index = 0
    tmp.free()

    # Crimson Baima-grass frieze + Central Red Palace (红宫) + Black trapezoidal window surrounds!
    add_box(bm_wall, (0, 0.35, 2.18), (3.48, 2.60, 0.24), 0.004, 1)
    add_box(bm_wall, (0, 0.45, 2.68), (1.92, 1.52, 0.78), 0.005, 1)
    for wx in (-1.05, 0.0, 1.05):
        for wz in (1.28, 1.78):
            add_box(bm_wall, (wx, -1.04, wz), (0.34, 0.06, 0.38), 0.002, 3)  # Black yak-hair trapezoidal frame!
            add_box(bm_wall, (wx, -1.06, wz), (0.24, 0.04, 0.28), 0.001, 2)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["tibet_crimson"], mats["window_silk"], mats["stone_dark"]])

    bm_tim = bmesh.new()
    # Internal dense Tibetan Aga-earth flat-roof timber pillar grid + Gilt Dhvaja Victory Banners (鎏金经幢胜利幢)!
    for sx in (-0.65, 0.65):
        for sy in (-0.15, 0.95):
            add_cyl(bm_tim, (sx, sy, 0.68), (sx, sy, 2.95), 0.048, 0.044, 12, True, 0)
    for sx in (-1.58, 1.58):
        add_cyl(bm_tim, (sx, -0.85, 2.30), (sx, -0.85, 2.72), 0.075, 0.065, 14, True, 1)
    add_palace_lantern(bm_tim, 0, -1.12, 1.65, frame_mat=0, glow_mat=2, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["gilt"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Crowning Gilded Tibetan JinDing Canopy (藏式汉藏合璧鎏金歇山金顶) atop the flat Aga-earth roof!
    add_box(bm_roof, (0, 0.45, 3.10), (1.98, 1.58, 0.08), 0.003, 1)
    add_pitched_roof(bm_roof, (0, 0.45, 3.14), 1.78, 1.38, 0.44, curve_sag=0.28, mat_idx=0, ridge_mat_idx=0, hip=True, tile_ribs=False, finial_mat_idx=0)
    finish_mesh(bm_roof, "YZ_Roof", [mats["gilt"], mats["rammed_earth"]])

    export_glb("vernacular_tibet_dzong.glb")


# 16. [云贵大理] 白族“三坊一照壁”水墨彩绘院落 (vernacular_yunnan_bai.glb)
def build_yunnan_bai():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.07), (5.2, 5.2, 0.14), 0.008, 0)
    add_box(bm_base, (0, -0.25, 0.15), (1.85, 1.25, 0.025), 0.002, 2)  # Courtyard reflection pool before Screen Wall!
    add_oriental_pine(bm_base, 0.0, -0.95, 0.15, scale=0.82, trunk_mat=3, leaf_mat=4)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["marble_white"], mats["water"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Three 2-story white-walled Bai wings (北主房 + 东西耳坊) + South Giant Sunlight-Reflecting Screen Wall ("一照壁"!)
    add_box(bm_wall, (0, 1.55, 0.88), (2.75, 1.15, 1.46), 0.005, 0)
    add_lattice_bay(bm_wall, 0, 0.96, 0.82, 1.85, 1.05, frame_mat=1, silk_mat=2, along_x=True)
    for sx in (-1.82, 1.82):
        add_box(bm_wall, (sx, 0.05, 0.82), (0.92, 2.65, 1.34), 0.005, 0)
    # Iconic Three-Section Upturned Bai Zhaobi Screen Wall on South (-Y) reflecting Cangshan afternoon sun into North Hall!
    add_box(bm_wall, (0, -1.78, 0.82), (2.45, 0.18, 1.36), 0.005, 0)
    add_box(bm_wall, (0, -1.76, 0.86), (1.65, 0.21, 0.78), 0.003, 3)  # Cangshan marble painting frame
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["dark_timber"], mats["window_silk"], mats["marble_white"]])

    bm_tim = bmesh.new()
    for sx in (-1.28, 1.28):
        for sy in (-0.85, 0.15, 0.95):
            add_cyl(bm_tim, (sx, sy, 0.14), (sx, sy, 1.42), 0.034, 0.032, 10, True, 0)
    add_palace_lantern(bm_tim, -0.68, 0.88, 1.38, frame_mat=0, glow_mat=1, scale=0.80)
    add_palace_lantern(bm_tim, 0.68, 0.88, 1.38, frame_mat=0, glow_mat=1, scale=0.80)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["dark_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    add_pitched_roof(bm_roof, (0, 1.55, 1.60), 3.12, 1.52, 0.52, curve_sag=0.30, mat_idx=0, ridge_mat_idx=0, hip=False, finial_mat_idx=1)
    for sx in (-1.82, 1.82):
        add_pitched_roof(bm_roof, (sx, 0.05, 1.48), 1.22, 2.92, 0.42, curve_sag=0.26, mat_idx=0, ridge_mat_idx=0, hip=False)
    add_pitched_roof(bm_roof, (0, -1.78, 1.50), 2.75, 0.52, 0.24, curve_sag=0.34, mat_idx=0, ridge_mat_idx=0, hip=False, tile_ribs=False, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("vernacular_yunnan_bai.glb")


# 17. [丝路西北] 敦煌莫高窟依崖多檐木构飞阁 (vernacular_dunhuang_cliff.glb)
def build_dunhuang_cliff():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.2, 5.0, 0.16), 0.008, 0)
    # Towering Mingsha Sandstone Cliff Face (+Y) carved with Buddhist Grotto Niches!
    add_box(bm_base, (0, 1.35, 1.95), (4.65, 1.65, 3.58), 0.02, 1)
    add_box(bm_base, (-1.65, 1.15, 1.55), (1.12, 1.85, 2.78), 0.02, 1)
    add_box(bm_base, (1.65, 1.15, 1.55), (1.12, 1.85, 2.78), 0.02, 1)
    add_oriental_pine(bm_base, -1.85, -1.45, 0.16, scale=0.92, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["dunhuang_cliff"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Multi-tier crimson cliffside pavilion core + side grotto portals!
    for sx in (-1.65, 1.65):
        for gz in (0.68, 1.68):
            add_cyl(bm_wall, (sx, 0.20, gz), (sx, 0.36, gz), 0.28, 0.28, 16, True, 2)
    tiers_z = [(0.56, 2.25), (1.28, 1.95), (1.98, 1.65), (2.68, 1.35), (3.32, 1.05)]
    for zc, wt in tiers_z:
        add_box(bm_wall, (0, 0.32, zc), (wt, 0.72, 0.62), 0.004, 0)
        add_lattice_bay(bm_wall, 0, -0.05, zc, wt * 0.68, 0.48, frame_mat=0, silk_mat=1, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["palace_red_wall"], mats["window_silk"], mats["stone_dark"]])

    bm_tim = bmesh.new()
    for zc, wt in tiers_z:
        for sx in (-wt * 0.45, wt * 0.45):
            add_cyl(bm_tim, (sx, -0.12, zc - 0.30), (sx, -0.12, zc + 0.32), 0.036, 0.032, 10, True, 0)
        add_balustrade(bm_tim, (-wt * 0.46, -0.14, 0), (wt * 0.46, -0.14, 0), zc - 0.28, 0.14, 4, 0)
    add_palace_lantern(bm_tim, -0.95, -0.28, 0.88, frame_mat=0, glow_mat=1, scale=0.88)
    add_palace_lantern(bm_tim, 0.95, -0.28, 0.88, frame_mat=0, glow_mat=1, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # 5 cascading crimson-raftered flying eaves clinging dramatically to the desert cliff + crowning Xieshan top!
    for idx, (zc, wt) in enumerate(tiers_z):
        if idx < 4:
            add_pitched_roof(bm_roof, (0, 0.12, zc + 0.28), wt + 0.56, 1.05, 0.24, curve_sag=0.28, mat_idx=0, ridge_mat_idx=2, hip=False, finial_mat_idx=1)
        else:
            add_pitched_roof(bm_roof, (0, 0.22, zc + 0.28), wt + 0.62, 1.18, 0.52, curve_sag=0.34, mat_idx=0, ridge_mat_idx=2, hip=True, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"], mats["tile_green"]])

    export_glb("vernacular_dunhuang_cliff.glb")


# 18. [胶东半岛] 山东荣成虎皮石高脊海草房院落 (vernacular_shandong_seaweed.glb)
def build_shandong_seaweed():
    reset_scene()
    mats = init_extended_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.0, 5.0, 0.16), 0.008, 0)
    add_oriental_pine(bm_base, 1.85, -1.45, 0.16, scale=0.88, trunk_mat=1, leaf_mat=2)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # Thick coastal granite rubble stone walls ("虎皮石厚墙御海风") arranged in cozy fisherfolk courtyard!
    add_box(bm_wall, (0, 1.15, 0.72), (3.15, 1.38, 1.12), 0.008, 0)
    add_lattice_bay(bm_wall, -0.65, 0.45, 0.72, 0.78, 0.68, frame_mat=1, silk_mat=2, along_x=True)
    add_lattice_bay(bm_wall, 0.65, 0.45, 0.72, 0.78, 0.68, frame_mat=1, silk_mat=2, along_x=True)
    add_box(bm_wall, (-1.68, -0.45, 0.64), (1.12, 2.25, 0.96), 0.008, 0)
    add_box(bm_wall, (0, -1.85, 0.52), (3.85, 0.18, 0.72), 0.005, 0)
    add_box(bm_wall, (0.55, -1.85, 0.72), (0.86, 0.28, 1.12), 0.005, 1)
    finish_mesh(bm_wall, "YZ_Walls", [mats["stone_grey"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    for ix in range(-2, 3):
        add_cyl(bm_tim, (ix * 0.65, 1.15, 1.28), (ix * 0.65, 1.15, 2.18), 0.038, 0.032, 10, True, 0)
    add_palace_lantern(bm_tim, 0.55, -2.02, 1.18, frame_mat=1, glow_mat=2, scale=0.82)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["tung_timber"], mats["cinnabar_col"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # Iconic 60-degree ultra-thick rounded Zostera Seaweed Thatch Roof ("高脊厚苫海草顶 · 冬暖夏凉百年不腐")!
    add_pitched_roof(bm_roof, (0, 1.15, 1.26), 3.42, 1.72, 1.06, curve_sag=-0.12, mat_idx=0, ridge_mat_idx=1, hip=False, tile_ribs=False)
    add_pitched_roof(bm_roof, (-1.68, -0.45, 1.12), 1.36, 2.48, 0.78, curve_sag=-0.10, mat_idx=0, ridge_mat_idx=1, hip=False, tile_ribs=False)
    add_pitched_roof(bm_roof, (0.55, -1.85, 1.28), 1.08, 0.58, 0.34, curve_sag=0.15, mat_idx=1, ridge_mat_idx=1, hip=False, tile_ribs=False)
    finish_mesh(bm_roof, "YZ_Roof", [mats["seaweed_thatch"], mats["tile_grey"]])

    export_glb("vernacular_shandong_seaweed.glb")


def render_shot_09_monument_gems():
    s = setup_cycles_studio()
    imp_model("monument_song_yingxian_pagoda.glb", (-5.8, 0.4, 0), rz=14, sc=0.86)
    imp_model("monument_mingqing_qiniandian.glb", (-1.9, -0.3, 0), rz=12, sc=0.88)
    imp_model("monument_song_jinci_hall.glb", (2.2, 0.4, 0), rz=-14, sc=0.86)
    imp_model("monument_modern_jingdezhen_vault.glb", (6.1, -0.3, 0), rz=-18, sc=0.86)

    cd = bpy.data.cameras.new("Cam09")
    cd.lens = 33.0
    co = bpy.data.objects.new("Cam09", cd)
    s.collection.objects.link(co)
    co.location = (0.1, -14.6, 6.4)
    co.rotation_euler = (Vector((0.1, 0.2, 1.45)) - co.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    s.camera = co
    s.render.filepath = os.path.join(RENDER_DIR, "render_09_pagoda_qiniandian_vault_showcase.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered Shot 09!")


def render_shot_10_ethnic_atlas():
    s = setup_cycles_studio()
    imp_model("vernacular_tibet_dzong.glb", (-5.4, 0.5, 0), rz=16, sc=0.86)
    imp_model("vernacular_dunhuang_cliff.glb", (-1.8, -0.4, 0), rz=10, sc=0.86)
    imp_model("vernacular_minnan_redbrick.glb", (1.9, 0.5, 0), rz=-14, sc=0.86)
    imp_model("vernacular_xinyu_bridge_clan.glb", (5.5, -0.4, 0), rz=-18, sc=0.86)

    cd = bpy.data.cameras.new("Cam10")
    cd.lens = 33.0
    co = bpy.data.objects.new("Cam10", cd)
    s.collection.objects.link(co)
    co.location = (0.0, -14.2, 6.2)
    co.rotation_euler = (Vector((0, 0.2, 1.35)) - co.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    s.camera = co
    s.render.filepath = os.path.join(RENDER_DIR, "render_10_pan_china_ethnic_compounds.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered Shot 10!")


if __name__ == "__main__":
    build_han_watchtower_manor()
    build_han_gaoyi_que()
    build_tang_daming_hanyuan()
    build_tang_dayanta()
    build_song_yingxian_pagoda()
    build_song_jinci_hall()
    build_mingqing_qiniandian()
    build_mingqing_belltower()
    build_modern_jingdezhen_vault()
    build_modern_crown_pavilion()

    build_jx_jian_ancestral()
    build_jx_yingtan_tianshi()
    build_jx_xinyu_bridge()
    build_minnan_redbrick()
    build_tibet_dzong()
    build_yunnan_bai()
    build_dunhuang_cliff()
    build_shandong_seaweed()

    render_shot_09_monument_gems()
    render_shot_10_ethnic_atlas()
