import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

sys.path.append("/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/blender-pipeline")
from export_monuments_and_compounds import (
    OUT_DIR,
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
)


def init_canon_mats():
    m = init_arch_mats()
    m["song_green_trim"] = make_mat("M_SongGreenGlazeTrim", "#236852", metallic=0.12, roughness=0.22, coat=0.82)
    m["yuan_peacock_ridge"] = make_mat("M_YuanPeacockGlaze", "#196778", metallic=0.18, roughness=0.20, coat=0.86)
    m["aged_tang_wood"] = make_mat("M_AgedTangTimber", "#5C281E", roughness=0.56)
    m["white_marble"] = make_mat("M_WhiteMarble", "#E8E0D0", roughness=0.34)
    return m


# 1. 唐建中三年 (782) · 山西五台【南禅寺大殿】 (中国现存最古老原构木建筑)
def build_tang_nanchan():
    reset_scene()
    mats = init_canon_mats()

    bm_base = bmesh.new()
    # 方形崇高砖包台基 + 前踏道月台 + 古松石灯幢
    add_box(bm_base, (0, 0, 0.08), (5.0, 4.8, 0.16), 0.008, 0)
    add_box(bm_base, (0, 0.22, 0.36), (3.45, 3.05, 0.42), 0.008, 1)
    add_box(bm_base, (0, -1.48, 0.28), (1.85, 0.72, 0.26), 0.006, 1)
    add_stairs(bm_base, 0.0, -2.12, -1.80, 0.16, 0.41, 0.86, steps=5, tread_mat=0, cheek_mat=1)
    # 唐代八角石经幢立于庭前
    add_cyl(bm_base, (-1.35, -1.55, 0.16), (-1.35, -1.55, 0.88), 0.09, 0.075, 8, False, 0)
    add_cyl(bm_base, (-1.35, -1.55, 0.88), (-1.35, -1.55, 1.02), 0.14, 0.03, 8, False, 0)
    add_oriental_pine(bm_base, 1.92, -1.35, 0.16, scale=1.02, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # 面阔三间 11.75m × 进深三间 9.9m 比例微缩：厚重土朱山墙 + 前檐板门与直棂破子窗
    add_box(bm_wall, (0, 0.28, 1.04), (2.46, 2.04, 0.94), 0.004, 0)
    add_box(bm_wall, (0, -0.75, 0.98), (0.62, 0.06, 0.82), 0.003, 1)
    for sx in (-0.82, 0.82):
        add_lattice_bay(bm_wall, sx, -0.75, 1.06, 0.56, 0.52, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["aged_tang_wood"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # 12 根檐柱（无内柱！无普拍枋！仅施阑额）+ 硕大五铺作双抄偷心造柱头斗拱（无补间铺作！）
    xs = [-1.24, -0.44, 0.44, 1.24]
    ys = [-0.76, -0.06, 0.62, 1.32]
    for ix, x in enumerate(xs):
        for iy, y in enumerate(ys):
            if 0 < ix < 3 and 0 < iy < 3:
                continue  # 殿内无柱！
            corner_rise = 0.025 if (ix in (0, 3) and iy in (0, 3)) else 0.0
            add_cyl(bm_tim, (x, y, 0.57), (x * 0.99, y * 0.99, 1.50 + corner_rise), 0.068, 0.058, 14, True, 0)
            jx = -0.22 if ix == 0 else (0.22 if ix == 3 else 0.0)
            jy = -0.24 if iy == 0 else (0.24 if iy == 3 else 0.0)
            add_dougong_cluster(bm_tim, x, y, 1.50 + corner_rise, scale=1.18, jump_x=jx, jump_y=jy, mat_red=0, mat_wood=1)
    # 阑额 (无平板枋，唐建中三年古法特征)
    add_box(bm_tim, (0, -0.76, 1.48), (2.56, 0.07, 0.09), 0.002, 0)
    add_box(bm_tim, (0, 1.32, 1.48), (2.56, 0.07, 0.09), 0.002, 0)
    add_box(bm_tim, (-1.24, 0.28, 1.48), (0.07, 2.14, 0.09), 0.002, 0)
    add_box(bm_tim, (1.24, 0.28, 1.48), (0.07, 2.14, 0.09), 0.002, 0)
    add_palace_lantern(bm_tim, -0.58, -0.92, 1.52, frame_mat=0, glow_mat=2, scale=0.85)
    add_palace_lantern(bm_tim, 0.58, -0.92, 1.52, frame_mat=0, glow_mat=2, scale=0.85)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["aged_tang_wood"], mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # 平缓雄古单檐歇山灰瓦顶（举高约 1/5.1，出檐深远，两端唐式劲健鸱吻）
    add_pitched_roof(
        bm_roof,
        (0, 0.28, 1.72),
        3.56,
        3.08,
        0.64,
        curve_sag=0.14,
        mat_idx=0,
        ridge_mat_idx=0,
        hip=True,
        tile_ribs=True,
        finial_mat_idx=1,
    )
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("monument_tang_nanchan.glb")


# 2. 五代 (964) · 福建福州【华林寺大殿】 (江南现存最古老木构 · 大佛样之源)
def build_wudai_hualin():
    reset_scene()
    mats = init_canon_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.2, 4.9, 0.16), 0.008, 0)
    add_box(bm_base, (0, 0.15, 0.32), (3.65, 3.35, 0.34), 0.008, 0)
    add_stairs(bm_base, 0.0, -1.82, -1.50, 0.16, 0.49, 1.05, steps=5, tread_mat=0, cheek_mat=0)
    add_oriental_pine(bm_base, -2.02, -1.35, 0.16, scale=1.05, trunk_mat=1, leaf_mat=2)
    add_oriental_pine(bm_base, 2.05, 1.45, 0.16, scale=0.95, trunk_mat=1, leaf_mat=2)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    add_box(bm_wall, (0, 0.15, 1.06), (2.58, 2.28, 1.12), 0.004, 0)
    for sx in (-0.84, 0.0, 0.84):
        add_lattice_bay(bm_wall, sx, -1.00, 1.05, 0.64, 0.82, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # 圆浑梭柱 + 超大七铺作双杪双下昂（斗拱高逾柱高之半！江南高耸抗台风构造）
    xs = [-1.32, -0.45, 0.45, 1.32]
    ys = [-1.02, -0.24, 0.54, 1.32]
    for ix, x in enumerate(xs):
        for iy, y in enumerate(ys):
            if 0 < ix < 3 and 0 < iy < 3:
                continue
            # 梭柱上下收分
            add_cyl(bm_tim, (x, y, 0.49), (x, y, 1.12), 0.072, 0.082, 14, True, 0)
            add_cyl(bm_tim, (x, y, 1.12), (x, y, 1.62), 0.082, 0.064, 14, True, 0)
            jx = -0.26 if ix == 0 else (0.26 if ix == 3 else 0.0)
            jy = -0.28 if iy == 0 else (0.28 if iy == 3 else 0.0)
            add_dougong_cluster(bm_tim, x, y, 1.62, scale=1.34, jump_x=jx, jump_y=jy, mat_red=0, mat_wood=1)
    add_box(bm_tim, (0, -1.02, 1.60), (2.72, 0.08, 0.10), 0.002, 0)
    add_box(bm_tim, (0, 1.32, 1.60), (2.72, 0.08, 0.10), 0.002, 0)
    add_palace_lantern(bm_tim, -0.68, -1.22, 1.68, frame_mat=0, glow_mat=2, scale=0.92)
    add_palace_lantern(bm_tim, 0.68, -1.22, 1.68, frame_mat=0, glow_mat=2, scale=0.92)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # 南方高峻九脊歇山瓦顶（举折陡峻利排水，翼角轻盈起翘）
    add_pitched_roof(
        bm_roof,
        (0, 0.15, 1.90),
        3.88,
        3.56,
        0.96,
        curve_sag=0.28,
        mat_idx=0,
        ridge_mat_idx=0,
        hip=True,
        tile_ribs=True,
        finial_mat_idx=1,
    )
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("monument_wudai_hualin.glb")


# 3. 北宋皇祐四年 (1052) · 河北正定【隆兴寺摩尼殿】 (十字对称四面龟头屋抱厦重檐歇山绝品！)
def build_song_monidian():
    reset_scene()
    mats = init_canon_mats()

    bm_base = bmesh.new()
    # 十字形崇台月台 + 四面踏跺
    add_box(bm_base, (0, 0, 0.08), (5.8, 5.8, 0.16), 0.008, 0)
    add_box(bm_base, (0, 0, 0.30), (3.85, 3.85, 0.30), 0.008, 1)
    add_box(bm_base, (0, 0, 0.30), (4.75, 1.92, 0.30), 0.006, 1)
    add_box(bm_base, (0, 0, 0.30), (1.92, 4.75, 0.30), 0.006, 1)
    add_stairs(bm_base, 0.0, -2.74, -2.38, 0.16, 0.45, 1.12, steps=5, tread_mat=0, cheek_mat=1)
    add_stairs(bm_base, 0.0, 2.74, 2.38, 0.16, 0.45, 1.12, steps=5, tread_mat=0, cheek_mat=1)
    add_oriental_pine(bm_base, -2.28, -2.18, 0.16, scale=1.0, trunk_mat=2, leaf_mat=3)
    add_oriental_pine(bm_base, 2.28, -2.18, 0.16, scale=1.0, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["white_marble"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # 七间方形副阶殿身 + 四面凸出抱厦墙体与宋式破子棂窗/版门
    add_box(bm_wall, (0, 0, 0.98), (3.12, 3.12, 1.06), 0.004, 0)
    add_box(bm_wall, (0, 0, 1.66), (2.28, 2.28, 0.68), 0.004, 0)
    # 四面十字抱厦前轩
    add_box(bm_wall, (0, -1.86, 0.92), (1.36, 0.68, 0.94), 0.004, 1)
    add_box(bm_wall, (0, 1.86, 0.92), (1.36, 0.68, 0.94), 0.004, 1)
    add_box(bm_wall, (-1.86, 0, 0.92), (0.68, 1.36, 0.94), 0.004, 1)
    add_box(bm_wall, (1.86, 0, 0.92), (0.68, 1.36, 0.94), 0.004, 1)
    for sx in (-1.06, 1.06):
        add_lattice_bay(bm_wall, sx, -1.57, 0.98, 0.62, 0.66, frame_mat=1, silk_mat=2, along_x=True)
    add_lattice_bay(bm_wall, 0.0, -2.21, 0.92, 0.86, 0.72, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # 副阶檐柱 + 上檐五铺作单杪单下昂 + 四面抱厦山花向前的柱列与斗拱
    for s1 in (-1.58, -0.82, 0.82, 1.58):
        for s2 in (-1.58, 1.58):
            add_cyl(bm_tim, (s1, s2, 0.45), (s1, s2, 1.38), 0.056, 0.050, 12, True, 0)
            add_dougong_cluster(bm_tim, s1, s2, 1.38, scale=0.92, jump_y=(-0.18 if s2 < 0 else 0.18), mat_red=0, mat_wood=1)
            add_cyl(bm_tim, (s2, s1, 0.45), (s2, s1, 1.38), 0.056, 0.050, 12, True, 0)
    # 四面抱厦前檐双柱与斗拱
    for sign in (-1, 1):
        for off in (-0.64, 0.64):
            add_cyl(bm_tim, (off, sign * 2.22, 0.45), (off, sign * 2.22, 1.36), 0.058, 0.050, 12, True, 0)
            add_dougong_cluster(bm_tim, off, sign * 2.22, 1.36, scale=0.96, jump_y=sign * 0.2, mat_red=0, mat_wood=1)
            add_cyl(bm_tim, (sign * 2.22, off, 0.45), (sign * 2.22, off, 1.36), 0.058, 0.050, 12, True, 0)
            add_dougong_cluster(bm_tim, sign * 2.22, off, 1.36, scale=0.96, jump_x=sign * 0.2, mat_red=0, mat_wood=1)
    # 主殿上檐斗拱群
    for sx in (-1.16, -0.4, 0.4, 1.16):
        for sy in (-1.16, 1.16):
            add_dougong_cluster(bm_tim, sx, sy, 1.98, scale=1.05, jump_y=(-0.22 if sy < 0 else 0.22), mat_red=0, mat_wood=1)
    add_palace_lantern(bm_tim, -0.64, -2.36, 1.36, frame_mat=0, glow_mat=2, scale=0.88)
    add_palace_lantern(bm_tim, 0.64, -2.36, 1.36, frame_mat=0, glow_mat=2, scale=0.88)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # 下层副阶四面披檐 + 四座山花向前的歇山抱厦绿琉璃剪边顶 + 中央重檐大歇山主顶！
    add_pitched_roof(bm_roof, (0, 0, 1.42), 3.92, 3.92, 0.42, curve_sag=0.22, mat_idx=0, ridge_mat_idx=1, hip=True, tile_ribs=True, finial_mat_idx=2)
    # 南北抱厦（纵向长、山花朝南北！）
    add_pitched_roof(bm_roof, (0, -1.94, 1.44), 1.82, 1.24, 0.48, curve_sag=0.26, mat_idx=1, ridge_mat_idx=1, hip=True, tile_ribs=True, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (0, 1.94, 1.44), 1.82, 1.24, 0.48, curve_sag=0.26, mat_idx=1, ridge_mat_idx=1, hip=True, tile_ribs=True, finial_mat_idx=2)
    # 东西抱厦
    add_pitched_roof(bm_roof, (-1.94, 0, 1.44), 1.24, 1.82, 0.48, curve_sag=0.26, mat_idx=1, ridge_mat_idx=1, hip=True, tile_ribs=True, finial_mat_idx=2)
    add_pitched_roof(bm_roof, (1.94, 0, 1.44), 1.24, 1.82, 0.48, curve_sag=0.26, mat_idx=1, ridge_mat_idx=1, hip=True, tile_ribs=True, finial_mat_idx=2)
    # 中央高耸重檐大歇山主顶（灰瓦心、绿琉璃剪边正脊）
    add_pitched_roof(bm_roof, (0, 0, 2.06), 3.28, 3.12, 0.88, curve_sag=0.28, mat_idx=0, ridge_mat_idx=1, hip=True, tile_ribs=True, finial_mat_idx=2)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["song_green_trim"], mats["gilt"]])

    export_glb("monument_song_monidian.glb")


# 4. 辽统和二年 (984) · 天津蓟州【独乐寺观音阁】 (中国现存最古老高层木构楼阁 · 明二暗三叉柱造)
def build_liao_dulesi():
    reset_scene()
    mats = init_canon_mats()

    bm_base = bmesh.new()
    add_box(bm_base, (0, 0, 0.08), (5.4, 4.8, 0.16), 0.008, 0)
    add_box(bm_base, (0, 0.12, 0.34), (4.15, 2.95, 0.36), 0.008, 1)
    add_stairs(bm_base, 0.0, -1.72, -1.36, 0.16, 0.52, 1.15, steps=6, tread_mat=0, cheek_mat=1)
    add_oriental_pine(bm_base, -2.18, -1.42, 0.16, scale=1.08, trunk_mat=2, leaf_mat=3)
    add_oriental_pine(bm_base, 2.18, -1.42, 0.16, scale=1.04, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # 面阔五间进深四间：底层殿身 + 暗层夹层 + 上层五间明楼与直棂窗
    add_box(bm_wall, (0, 0.12, 0.98), (3.32, 2.18, 0.94), 0.004, 0)
    add_box(bm_wall, (0, 0.12, 1.72), (2.96, 1.88, 0.56), 0.004, 1)
    add_box(bm_wall, (0, 0.12, 2.42), (2.86, 1.82, 0.86), 0.004, 0)
    for sx in (-1.05, 0.0, 1.05):
        add_lattice_bay(bm_wall, sx, -0.98, 0.98, 0.68, 0.72, frame_mat=1, silk_mat=2, along_x=True)
        add_lattice_bay(bm_wall, sx, -0.80, 2.42, 0.62, 0.66, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # 底层檐柱 + 腰檐平坐暗层勾栏（叉柱造退入半柱径！）+ 上层檐柱与七铺作双杪双下昂 + 李白「观音之阁」匾
    xs_low = [-1.72, -0.86, 0.0, 0.86, 1.72]
    for x in xs_low:
        for y in (-1.02, 1.26):
            add_cyl(bm_tim, (x, y, 0.52), (x, y, 1.44), 0.062, 0.054, 12, True, 0)
            add_dougong_cluster(bm_tim, x, y, 1.44, scale=1.08, jump_y=(-0.22 if y < 0 else 0.22), mat_red=0, mat_wood=1)
    # 二层平坐勾栏回廊
    add_box(bm_tim, (0, 0.12, 1.98), (3.36, 2.26, 0.08), 0.003, 0)
    add_balustrade(bm_tim, (-1.66, -1.00, 0), (1.66, -1.00, 0), 2.02, 0.18, 8, 1)
    add_balustrade(bm_tim, (-1.66, 1.24, 0), (1.66, 1.24, 0), 2.02, 0.18, 8, 1)
    # 叉柱造上层柱列与顶层雄大斗拱
    xs_up = [-1.52, -0.76, 0.0, 0.76, 1.52]
    for x in xs_up:
        for y in (-0.84, 1.08):
            add_cyl(bm_tim, (x, y, 2.02), (x * 0.99, y, 2.86), 0.058, 0.050, 12, True, 0)
            add_dougong_cluster(bm_tim, x, y, 2.86, scale=1.18, jump_y=(-0.26 if y < 0 else 0.26), mat_red=0, mat_wood=1)
    # 「观音之阁」泥金陡匾悬于上层明间檐下
    add_box(bm_tim, (0, -0.96, 2.82), (0.58, 0.05, 0.26), 0.003, 3, rot=(0.18, 0, 0))
    add_palace_lantern(bm_tim, -0.86, -1.16, 1.46, frame_mat=0, glow_mat=2, scale=0.92)
    add_palace_lantern(bm_tim, 0.86, -1.16, 1.46, frame_mat=0, glow_mat=2, scale=0.92)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"], mats["gilt"]])

    bm_roof = bmesh.new()
    # 腰檐四面披水瓦檐 + 顶层五间九脊重檐歇山巨顶（深远出檐，雄浑辽代曲线）
    add_pitched_roof(bm_roof, (0, 0.12, 1.52), 4.22, 3.04, 0.42, curve_sag=0.18, mat_idx=0, ridge_mat_idx=0, hip=True, tile_ribs=True, finial_mat_idx=1)
    add_pitched_roof(bm_roof, (0, 0.12, 2.96), 4.08, 2.96, 0.92, curve_sag=0.22, mat_idx=0, ridge_mat_idx=0, hip=True, tile_ribs=True, finial_mat_idx=1)
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["gilt"]])

    export_glb("monument_liao_dulesi.glb")


# 5. 元中统三年 (1262) · 山西芮城【永乐宫三清殿】 (元代七间单檐庑殿顶顶级官式巨构)
def build_yuan_yonglegong():
    reset_scene()
    mats = init_canon_mats()

    bm_base = bmesh.new()
    # 恢弘工字形崇台月台 + 汉白玉/青石望柱栏板
    add_box(bm_base, (0, 0, 0.08), (5.8, 5.2, 0.16), 0.008, 0)
    add_box(bm_base, (0, 0.35, 0.36), (4.68, 2.86, 0.40), 0.008, 1)
    add_box(bm_base, (0, -1.32, 0.32), (2.46, 1.12, 0.32), 0.008, 1)
    add_stairs(bm_base, 0.0, -2.28, -1.88, 0.16, 0.48, 1.18, steps=6, tread_mat=0, cheek_mat=1)
    add_balustrade(bm_base, (-1.18, -1.84, 0), (-0.62, -1.84, 0), 0.48, 0.18, 3, 0)
    add_balustrade(bm_base, (0.62, -1.84, 0), (1.18, -1.84, 0), 0.48, 0.18, 3, 0)
    add_oriental_pine(bm_base, -2.32, -1.55, 0.16, scale=1.08, trunk_mat=2, leaf_mat=3)
    add_oriental_pine(bm_base, 2.32, -1.55, 0.16, scale=1.05, trunk_mat=2, leaf_mat=3)
    finish_mesh(bm_base, "YZ_Base", [mats["stone_grey"], mats["rammed_earth"], mats["dark_timber"], mats["foliage"]])

    bm_wall = bmesh.new()
    # 七间四阿大殿厚墙（内绘《朝元图》巨幅壁画殿堂体量）+ 前檐五间格扇门窗
    add_box(bm_wall, (0, 0.35, 1.12), (3.96, 2.08, 1.12), 0.004, 0)
    for sx in (-1.32, -0.66, 0.0, 0.66, 1.32):
        add_lattice_bay(bm_wall, sx, -0.70, 1.08, 0.56, 0.84, frame_mat=1, silk_mat=2, along_x=True)
    finish_mesh(bm_wall, "YZ_Walls", [mats["white_lime"], mats["cinnabar_col"], mats["window_silk"]])

    bm_tim = bmesh.new()
    # 八柱七开间前檐柱列 + 元代粗犷大额（由额垫板+大阑额）+ 六铺作单抄双下昂补间斜拱
    xs = [-2.02, -1.36, -0.68, 0.0, 0.68, 1.36, 2.02]
    for ix, x in enumerate(xs):
        for y in (-0.72, 1.42):
            add_cyl(bm_tim, (x, y, 0.56), (x * 0.995, y, 1.66), 0.064, 0.056, 12, True, 0)
            jy = -0.24 if y < 0 else 0.24
            add_dougong_cluster(bm_tim, x, y, 1.66, scale=1.05, jump_y=jy, mat_red=0, mat_wood=1)
    # 元代标志性粗壮大阑额与普拍枋
    add_box(bm_tim, (0, -0.72, 1.62), (4.14, 0.09, 0.14), 0.002, 0)
    add_box(bm_tim, (0, 1.42, 1.62), (4.14, 0.09, 0.14), 0.002, 0)
    add_palace_lantern(bm_tim, -0.96, -0.92, 1.68, frame_mat=0, glow_mat=2, scale=0.95)
    add_palace_lantern(bm_tim, 0.96, -0.92, 1.68, frame_mat=0, glow_mat=2, scale=0.95)
    finish_mesh(bm_tim, "YZ_TimberFrame", [mats["cinnabar_col"], mats["tung_timber"], mats["lantern_glow"]])

    bm_roof = bmesh.new()
    # 七间单檐庑殿巨顶 + 元代孔雀蓝琉璃正脊与三米高耸琉璃鸱吻！
    add_pitched_roof(
        bm_roof,
        (0, 0.35, 1.84),
        4.92,
        3.16,
        0.96,
        curve_sag=0.24,
        mat_idx=0,
        ridge_mat_idx=1,
        hip=True,
        tile_ribs=True,
        finial_mat_idx=2,
    )
    finish_mesh(bm_roof, "YZ_Roof", [mats["tile_grey"], mats["yuan_peacock_ridge"], mats["gilt"]])

    export_glb("monument_yuan_yonglegong.glb")


if __name__ == "__main__":
    build_tang_nanchan()
    build_wudai_hualin()
    build_song_monidian()
    build_liao_dulesi()
    build_yuan_yonglegong()
    print("=== ALL 5 SONG-YUAN ORIGINAL TIMBER CANON MONUMENTS EXPORTED ===")
