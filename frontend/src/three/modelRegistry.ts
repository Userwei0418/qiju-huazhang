import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import {
  getMasonryBumpTexture,
  getMasonryTexture,
  getRammedEarthTexture,
  getRattanTexture,
  getRoofTileBumpTexture,
  getRoofTileTexture,
  getWoodGrainTexture,
} from './proceduralTextures'

export interface ModelSpec {
  url: string
  bbox: [number, number, number] // [widthX, heightY, depthZ]
  tabletopY?: number             // surface height above floor base for tabletop props
  isTabletopProp?: boolean       // auto-elevates onto tables/stands
  isWallMount?: boolean          // hanging scrolls & plaques at y = 1.72m against inner wall
  isFloorRug?: boolean           // flat rug at y = 0.082m without AABB furniture collision
  isWallAperture?: boolean       // 9 wall-embedded windows & lattice doors
  isNightLamp?: boolean          // emits warm 2700K glow at dusk/night
  lampHeightY?: number
}

export const TABLETOP_PROP_CODES = new Set<string>([
  'celadon_vase',
  'taihu_bonsai',
  'song_tea_whisk_set',
  'song_ding_lotus',
  'lamp_suzhou_silk',
  'plant_orchid_rock',
  'han_boshan_censer',
  'tang_sancai_camel',
  'tang_bronze_mirror',
  'ai_bluewhite_speaker',
  'mortise_luban_lock',
])

export const WALL_HANGING_CODES = new Set<string>([
  'wall_landscape_scroll',
  'wall_calligraphy_plaque',
])

export const FLOOR_RUG_CODES = new Set<string>([
  'modern_floor_rug_ink',
])

export const WALL_APERTURE_CODES = new Set<string>([
  'win_icecrack',
  'win_begonia',
  'win_song_lattice',
  'win_wanzi_fret',
  'win_turtle_hex',
  'win_moon_round',
  'win_guang_manzhou',
  'win_tang_pozi',
  'door_gefan_four',
])

export const MODEL_SPECS: Record<string, ModelSpec> = {
  // Base Plinth (1)
  plinth_24_solar_terms: {
    url: '/models/plinth_24_solar_terms.glb',
    bbox: [7.84, 0.40, 7.84],
  },

  // 1.1 Architectural Sections (7 — led by Jiangxi Ganpai & Hakka Weiwu!)
  arch_ganpai_skywell: {
    url: '/models/arch_ganpai_skywell.glb',
    bbox: [2.80, 3.18, 2.86],
  },
  arch_hakka_weiwu: {
    url: '/models/arch_hakka_weiwu.glb',
    bbox: [3.10, 2.88, 3.10],
  },
  arch_pavilion_section: {
    url: '/models/arch_pavilion_section.glb',
    bbox: [2.40, 2.95, 2.40],
  },
  arch_huizhou_skywell: {
    url: '/models/arch_huizhou_skywell.glb',
    bbox: [2.80, 3.10, 2.80],
  },
  arch_siheyuan_chuihua: {
    url: '/models/arch_siheyuan_chuihua.glb',
    bbox: [2.50, 3.05, 2.20],
  },
  arch_tang_dougong: {
    url: '/models/arch_tang_dougong.glb',
    bbox: [2.10, 2.35, 2.10],
  },
  arch_moon_gate_wall: {
    url: '/models/arch_moon_gate_wall.glb',
    bbox: [2.60, 2.55, 1.40],
  },

  // 1.2 Explodable Furniture & Luban Lock Masterpieces (7)
  song_pingtouan: {
    url: '/models/mortise_song_table.glb',
    bbox: [1.72, 0.80, 0.72],
    tabletopY: 0.80,
  },
  mortise_song_table: {
    url: '/models/mortise_song_table.glb',
    bbox: [1.72, 0.80, 0.72],
    tabletopY: 0.80,
  },
  ming_quanyi: {
    url: '/models/mortise_ming_chair.glb',
    bbox: [0.64, 0.96, 0.52],
  },
  mortise_ming_chair: {
    url: '/models/mortise_ming_chair.glb',
    bbox: [0.64, 0.96, 0.52],
  },
  mortise_babu_bed: {
    url: '/models/mortise_babu_bed.glb',
    bbox: [2.20, 2.18, 1.85],
  },
  mortise_luban_lock: {
    url: '/models/mortise_luban_lock.glb',
    bbox: [0.56, 0.56, 0.56],
    isTabletopProp: true,
  },
  mortise_jiaoyi_chair: {
    url: '/models/mortise_jiaoyi_chair.glb',
    bbox: [0.68, 0.98, 0.58],
  },
  mortise_guantou_cabinet: {
    url: '/models/mortise_guantou_cabinet.glb',
    bbox: [0.96, 1.82, 0.48],
  },
  mortise_fangjiao_stand: {
    url: '/models/mortise_fangjiao_stand.glb',
    bbox: [0.52, 0.88, 0.52],
    tabletopY: 0.88,
  },

  // 2.1 Traditional Windows, Lattice Doors & Moon-Gate Partition (10)
  win_icecrack: {
    url: '/models/win_icecrack.glb',
    bbox: [1.92, 1.56, 0.06],
    isWallAperture: true,
  },
  win_begonia: {
    url: '/models/win_begonia.glb',
    bbox: [1.92, 1.56, 0.06],
    isWallAperture: true,
  },
  win_song_lattice: {
    url: '/models/win_song_lattice.glb',
    bbox: [1.92, 1.56, 0.28],
    isWallAperture: true,
  },
  win_wanzi_fret: {
    url: '/models/win_wanzi_fret.glb',
    bbox: [1.92, 1.56, 0.06],
    isWallAperture: true,
  },
  win_turtle_hex: {
    url: '/models/win_turtle_hex.glb',
    bbox: [1.92, 1.56, 0.06],
    isWallAperture: true,
  },
  win_moon_round: {
    url: '/models/win_moon_round.glb',
    bbox: [1.92, 1.56, 0.08],
    isWallAperture: true,
  },
  win_guang_manzhou: {
    url: '/models/win_guang_manzhou.glb',
    bbox: [1.92, 1.56, 0.07],
    isWallAperture: true,
  },
  win_tang_pozi: {
    url: '/models/win_tang_pozi.glb',
    bbox: [1.92, 1.56, 0.08],
    isWallAperture: true,
  },
  door_gefan_four: {
    url: '/models/door_gefan_four.glb',
    bbox: [1.80, 2.20, 0.08],
    isWallAperture: true,
  },
  partition_moon_gate: {
    url: '/models/partition_moon_gate.glb',
    bbox: [2.20, 2.15, 0.32],
  },

  // 2.2 Qin-Han Low-Mat Artifacts (5)
  era_han_low_mat: {
    url: '/models/era_han_low_mat.glb',
    bbox: [1.65, 0.44, 1.15],
    tabletopY: 0.31,
  },
  han_pingji_armrest: {
    url: '/models/han_pingji_armrest.glb',
    bbox: [0.78, 0.36, 0.28],
  },
  han_boshan_censer: {
    url: '/models/han_boshan_censer.glb',
    bbox: [0.26, 0.34, 0.26],
    isTabletopProp: true,
  },
  han_lianhe_drum: {
    url: '/models/han_lianhe_drum.glb',
    bbox: [0.68, 0.86, 0.32],
  },
  han_eating_an: {
    url: '/models/han_eating_an.glb',
    bbox: [0.92, 0.26, 0.54],
    tabletopY: 0.26,
  },

  // 2.3 Tang Dynasty Artifacts (5)
  tang_box_bed: {
    url: '/models/tang_box_bed.glb',
    bbox: [1.88, 0.52, 1.06],
    tabletopY: 0.50,
  },
  tang_crescent_stool: {
    url: '/models/tang_crescent_stool.glb',
    bbox: [0.52, 0.44, 0.40],
  },
  tang_sancai_camel: {
    url: '/models/tang_sancai_camel.glb',
    bbox: [0.42, 0.52, 0.22],
    isTabletopProp: true,
  },
  tang_pipa_stand: {
    url: '/models/tang_pipa_stand.glb',
    bbox: [0.44, 1.08, 0.36],
  },
  tang_bronze_mirror: {
    url: '/models/tang_bronze_mirror.glb',
    bbox: [0.36, 0.48, 0.24],
    isTabletopProp: true,
  },

  // 2.4 Song Literati Artifacts (7)
  song_guqin_table: {
    url: '/models/song_guqin_table.glb',
    bbox: [1.48, 0.78, 0.54],
    tabletopY: 0.76,
  },
  song_rose_chair: {
    url: '/models/song_rose_chair.glb',
    bbox: [0.58, 0.86, 0.48],
  },
  song_tea_whisk_set: {
    url: '/models/song_tea_whisk_set.glb',
    bbox: [0.48, 0.24, 0.32],
    isTabletopProp: true,
  },
  song_incense_stand: {
    url: '/models/song_incense_stand.glb',
    bbox: [0.44, 0.92, 0.44],
    tabletopY: 0.90,
  },
  song_scroll_rack: {
    url: '/models/song_scroll_rack.glb',
    bbox: [0.38, 0.68, 0.38],
  },
  celadon_vase: {
    url: '/models/celadon_vase.glb',
    bbox: [0.28, 0.52, 0.22],
    isTabletopProp: true,
  },
  song_ding_lotus: {
    url: '/models/song_ding_lotus.glb',
    bbox: [0.34, 0.22, 0.34],
    isTabletopProp: true,
  },

  // 2.5 Ming-Qing Hardwood Classics (8)
  qiaotou_table: {
    url: '/models/qiaotou_table.glb',
    bbox: [1.56, 0.84, 0.44],
    tabletopY: 0.82,
  },
  luohan_bed: {
    url: '/models/luohan_bed.glb',
    bbox: [1.92, 0.78, 0.92],
  },
  duobaoge_shelf: {
    url: '/models/duobaoge_shelf.glb',
    bbox: [1.08, 1.96, 0.32],
  },
  screen_silk: {
    url: '/models/screen_silk.glb',
    bbox: [1.32, 1.78, 0.28],
  },
  ming_official_hat_chair: {
    url: '/models/ming_official_hat_chair.glb',
    bbox: [0.62, 1.12, 0.52],
  },
  ming_drum_stool: {
    url: '/models/ming_drum_stool.glb',
    bbox: [0.40, 0.48, 0.40],
  },
  ming_painting_cabinet: {
    url: '/models/ming_painting_cabinet.glb',
    bbox: [0.98, 1.88, 0.44],
  },
  qing_zitan_throne_screen: {
    url: '/models/qing_zitan_throne_screen.glb',
    bbox: [1.68, 1.62, 0.36],
  },

  // 2.6 Heritage Lamps, Plants & Wall Scrolls (8)
  lantern_bamboo: {
    url: '/models/lantern_bamboo.glb',
    bbox: [0.38, 1.52, 0.38],
    isNightLamp: true,
    lampHeightY: 1.28,
  },
  lamp_palace_hex: {
    url: '/models/lamp_palace_hex.glb',
    bbox: [0.46, 1.76, 0.46],
    isNightLamp: true,
    lampHeightY: 1.46,
  },
  lamp_suzhou_silk: {
    url: '/models/lamp_suzhou_silk.glb',
    bbox: [0.30, 0.46, 0.18],
    isTabletopProp: true,
    isNightLamp: true,
    lampHeightY: 0.32,
  },
  taihu_bonsai: {
    url: '/models/taihu_bonsai.glb',
    bbox: [0.52, 0.62, 0.38],
    isTabletopProp: true,
  },
  plant_orchid_rock: {
    url: '/models/plant_orchid_rock.glb',
    bbox: [0.36, 0.44, 0.28],
    isTabletopProp: true,
  },
  plant_bamboo_trough: {
    url: '/models/plant_bamboo_trough.glb',
    bbox: [1.15, 1.85, 0.36],
  },
  wall_landscape_scroll: {
    url: '/models/wall_landscape_scroll.glb',
    bbox: [1.56, 0.68, 0.05],
    isWallMount: true,
  },
  wall_calligraphy_plaque: {
    url: '/models/wall_calligraphy_plaque.glb',
    bbox: [1.42, 1.28, 0.06],
    isWallMount: true,
  },

  // 2.7 Modern Neo-Chinese & AI Cultural Crafts (9)
  modern_lounge: {
    url: '/models/modern_lounge.glb',
    bbox: [0.72, 0.72, 0.70],
  },
  modern_cloud_sofa: {
    url: '/models/modern_cloud_sofa.glb',
    bbox: [2.16, 0.76, 0.92],
  },
  modern_tea_island: {
    url: '/models/modern_tea_island.glb',
    bbox: [1.82, 0.75, 0.78],
    tabletopY: 0.75,
  },
  modern_floor_rug_ink: {
    url: '/models/modern_floor_rug_ink.glb',
    bbox: [2.20, 0.02, 2.20],
    isFloorRug: true,
  },
  ai_dunhuang_lamp: {
    url: '/models/ai_dunhuang_lamp.glb',
    bbox: [0.42, 1.50, 0.42],
    isNightLamp: true,
    lampHeightY: 1.30,
  },
  ai_bronze_table: {
    url: '/models/ai_bronze_table.glb',
    bbox: [0.52, 0.54, 0.52],
    tabletopY: 0.54,
  },
  ai_sanxingdui_lamp: {
    url: '/models/ai_sanxingdui_lamp.glb',
    bbox: [0.48, 1.38, 0.48],
    isNightLamp: true,
    lampHeightY: 1.16,
  },
  ai_bluewhite_speaker: {
    url: '/models/ai_bluewhite_speaker.glb',
    bbox: [0.32, 0.42, 0.32],
    isTabletopProp: true,
  },
  ai_mortise_cat_tree: {
    url: '/models/ai_mortise_cat_tree.glb',
    bbox: [0.78, 1.56, 0.68],
  },

  // 3.1 Five Dynasties Whole-Building Representative Monuments (5)
  monument_han_weiyang: {
    url: '/models/monument_han_weiyang.glb',
    bbox: [5.60, 2.77, 5.20],
  },
  monument_tang_foguang: {
    url: '/models/monument_tang_foguang.glb',
    bbox: [5.80, 2.71, 4.50],
  },
  monument_song_tengwang: {
    url: '/models/monument_song_tengwang.glb',
    bbox: [5.50, 4.18, 5.50],
  },
  monument_mingqing_palace: {
    url: '/models/monument_mingqing_palace.glb',
    bbox: [6.00, 3.53, 5.40],
  },
  monument_modern_museum: {
    url: '/models/monument_modern_museum.glb',
    bbox: [5.80, 2.45, 5.20],
  },

  // 3.2 Ten Regional & Jiangxi Whole-Compound Vernacular Complexes (10)
  vernacular_ganpai_compound: {
    url: '/models/vernacular_ganpai_compound.glb',
    bbox: [4.80, 2.72, 5.50],
  },
  vernacular_hakka_weiwu_full: {
    url: '/models/vernacular_hakka_weiwu_full.glb',
    bbox: [5.50, 2.75, 5.50],
  },
  vernacular_bailudong_academy: {
    url: '/models/vernacular_bailudong_academy.glb',
    bbox: [5.40, 2.11, 5.00],
  },
  vernacular_beijing_siheyuan: {
    url: '/models/vernacular_beijing_siheyuan.glb',
    bbox: [5.40, 1.95, 5.60],
  },
  vernacular_shanxi_yaodong: {
    url: '/models/vernacular_shanxi_yaodong.glb',
    bbox: [5.00, 3.03, 5.20],
  },
  vernacular_suzhou_waterhouse: {
    url: '/models/vernacular_suzhou_waterhouse.glb',
    bbox: [5.40, 2.07, 5.20],
  },
  vernacular_huizhou_residence: {
    url: '/models/vernacular_huizhou_residence.glb',
    bbox: [5.20, 2.51, 5.20],
  },
  vernacular_fujian_tulou: {
    url: '/models/vernacular_fujian_tulou.glb',
    bbox: [5.20, 2.38, 5.20],
  },
  vernacular_lingnan_wokhouse: {
    url: '/models/vernacular_lingnan_wokhouse.glb',
    bbox: [5.00, 2.46, 5.00],
  },
  vernacular_sichuan_stilthouse: {
    url: '/models/vernacular_sichuan_stilthouse.glb',
    bbox: [5.00, 2.95, 4.80],
  },

  // 3.3 Extended 100-GLB Milestone Pack: 10 Additional Dynasty Monuments + 8 Pan-China & Jiangxi Compounds (18)
  monument_han_watchtower_manor: {
    url: '/models/monument_han_watchtower_manor.glb',
    bbox: [5.20, 3.65, 5.00],
  },
  monument_han_gaoyi_que: {
    url: '/models/monument_han_gaoyi_que.glb',
    bbox: [5.40, 2.35, 5.00],
  },
  monument_tang_daming_hanyuan: {
    url: '/models/monument_tang_daming_hanyuan.glb',
    bbox: [6.20, 3.10, 5.40],
  },
  monument_tang_dayanta: {
    url: '/models/monument_tang_dayanta.glb',
    bbox: [5.20, 4.85, 5.00],
  },
  monument_song_yingxian_pagoda: {
    url: '/models/monument_song_yingxian_pagoda.glb',
    bbox: [5.20, 4.75, 5.20],
  },
  monument_song_jinci_hall: {
    url: '/models/monument_song_jinci_hall.glb',
    bbox: [5.60, 2.85, 5.40],
  },
  monument_mingqing_qiniandian: {
    url: '/models/monument_mingqing_qiniandian.glb',
    bbox: [5.60, 4.05, 5.60],
  },
  monument_mingqing_belltower: {
    url: '/models/monument_mingqing_belltower.glb',
    bbox: [5.40, 4.20, 5.40],
  },
  monument_modern_jingdezhen_vault: {
    url: '/models/monument_modern_jingdezhen_vault.glb',
    bbox: [5.80, 1.95, 5.20],
  },
  monument_modern_crown_pavilion: {
    url: '/models/monument_modern_crown_pavilion.glb',
    bbox: [5.80, 3.55, 5.60],
  },
  vernacular_jian_ancestral: {
    url: '/models/vernacular_jian_ancestral.glb',
    bbox: [5.20, 2.65, 5.40],
  },
  vernacular_yingtan_tianshi: {
    url: '/models/vernacular_yingtan_tianshi.glb',
    bbox: [5.40, 2.55, 5.40],
  },
  vernacular_xinyu_bridge_clan: {
    url: '/models/vernacular_xinyu_bridge_clan.glb',
    bbox: [5.60, 2.15, 5.00],
  },
  vernacular_minnan_redbrick: {
    url: '/models/vernacular_minnan_redbrick.glb',
    bbox: [5.40, 2.35, 5.20],
  },
  vernacular_tibet_dzong: {
    url: '/models/vernacular_tibet_dzong.glb',
    bbox: [5.40, 3.65, 5.20],
  },
  vernacular_yunnan_bai: {
    url: '/models/vernacular_yunnan_bai.glb',
    bbox: [5.20, 2.25, 5.20],
  },
  vernacular_dunhuang_cliff: {
    url: '/models/vernacular_dunhuang_cliff.glb',
    bbox: [5.20, 4.15, 5.00],
  },
  vernacular_shandong_seaweed: {
    url: '/models/vernacular_shandong_seaweed.glb',
    bbox: [5.00, 2.45, 5.00],
  },
}

const loader = new GLTFLoader()
const templateCache = new Map<string, Promise<THREE.Group>>()

export function resolveModelSpec(code: string, customGlbUrl?: string, customBbox?: [number, number, number]): ModelSpec {
  const base = MODEL_SPECS[code]
  if (base) {
    return {
      ...base,
      url: customGlbUrl || base.url,
      bbox: customBbox || base.bbox,
    }
  }
  return {
    url: customGlbUrl || `/models/${code}.glb`,
    bbox: customBbox || [0.75, 0.85, 0.65],
    isTabletopProp: TABLETOP_PROP_CODES.has(code),
    isWallMount: WALL_HANGING_CODES.has(code),
    isFloorRug: FLOOR_RUG_CODES.has(code),
    isWallAperture: WALL_APERTURE_CODES.has(code),
  }
}

export function enhanceOrientalMaterials(root: THREE.Object3D, cloneMaterials = true): void {
  const nanmuTex = getWoodGrainTexture('nanmu', '#7C502B', '#4B2B13', 2)
  const hualiTex = getWoodGrainTexture('huali', '#80371B', '#3E1507', 2)
  const walnutTex = getWoodGrainTexture('walnut', '#4A2E1E', '#241309', 2)
  const cinnabarTex = getWoodGrainTexture('cinnabar_lacquer', '#8F1F18', '#5E100B', 2)
  const rattanTex = getRattanTexture()

  const greyTileTex = getRoofTileTexture('grey', '#2B3138', '#414952', '#171B20')
  const goldTileTex = getRoofTileTexture('imperial_gold', '#CE8B1E', '#F0B64C', '#8C560A')
  const greenTileTex = getRoofTileTexture('celadon_green', '#1F6D54', '#389173', '#104232')
  const blueTileTex = getRoofTileTexture('lazuli_blue', '#1B4D8E', '#336EB8', '#0D2A54')
  const minnanTileTex = getRoofTileTexture('minnan_red', '#AE3B28', '#CB523E', '#722014')
  const tileBump = getRoofTileBumpTexture()

  const bluestoneTex = getMasonryTexture('bluestone', '#4D555C', '#434A51', '#2B3136', 1.8)
  const ganBrickTex = getMasonryTexture('gan_brick', '#3E464E', '#353C44', '#252A30', 2.8)
  const redStoneTex = getMasonryTexture('red_sandstone', '#823326', '#722A1E', '#4F1B12', 2.2)
  const kilnBrickTex = getMasonryTexture('kiln_red_brick', '#9E3E2B', '#883120', '#581E13', 3.2)
  const minnanBrickTex = getMasonryTexture('minnan_brick', '#B23D2A', '#9A3120', '#E5DDD0', 3.0)
  const marbleTex = getMasonryTexture('hanbaiyu', '#EDE8DD', '#E3DDD0', '#C8C0B0', 1.6)
  const stoneBump = getMasonryBumpTexture(2.0)
  const rammedTex = getRammedEarthTexture()

  root.traverse((obj) => {
    const mesh = obj as THREE.Mesh
    if (!mesh.isMesh) return
    mesh.castShadow = true
    mesh.receiveShadow = true

    if (cloneMaterials) {
      mesh.material = Array.isArray(mesh.material)
        ? mesh.material.map((m) => m.clone())
        : mesh.material.clone()
    }

    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
    for (const m of mats) {
      const std = m as THREE.MeshStandardMaterial
      if (!std) continue
      const mName = std.name || ''
      if (mName === 'M_SongNanmu' || mName === 'M_NanmuBurl' || mName === 'M_TungTimber') {
        std.map = nanmuTex
        std.roughness = 0.36
        std.needsUpdate = true
      } else if (mName === 'M_Huanghuali') {
        std.map = hualiTex
        std.needsUpdate = true
      } else if (mName === 'M_Walnut' || mName === 'M_Zitan' || mName === 'M_DarkTimber') {
        std.map = walnutTex
        std.roughness = 0.4
        std.needsUpdate = true
      } else if (mName === 'M_CinnabarTimber') {
        std.map = cinnabarTex
        std.color.setHex(0xffffff)
        std.roughness = 0.32
        std.needsUpdate = true
      } else if (mName === 'M_GreyTile') {
        std.map = greyTileTex
        std.bumpMap = tileBump
        std.bumpScale = 0.035
        std.color.setHex(0xffffff)
        std.roughness = 0.46
        std.needsUpdate = true
      } else if (mName === 'M_ImperialGoldTile') {
        std.map = goldTileTex
        std.bumpMap = tileBump
        std.bumpScale = 0.032
        std.color.setHex(0xffffff)
        std.roughness = 0.22
        std.metalness = 0.24
        std.needsUpdate = true
      } else if (mName === 'M_GlazeGreenTile' || mName === 'M_HanGreenGlaze') {
        std.map = greenTileTex
        std.bumpMap = tileBump
        std.bumpScale = 0.03
        std.color.setHex(0xffffff)
        std.roughness = 0.25
        std.needsUpdate = true
      } else if (mName === 'M_LazuliBlueTile') {
        std.map = blueTileTex
        std.bumpMap = tileBump
        std.bumpScale = 0.032
        std.color.setHex(0xffffff)
        std.roughness = 0.2
        std.metalness = 0.22
        std.needsUpdate = true
      } else if (mName === 'M_KilnRedBrick') {
        std.map = kilnBrickTex
        std.bumpMap = stoneBump
        std.bumpScale = 0.028
        std.color.setHex(0xffffff)
        std.needsUpdate = true
      } else if (mName === 'M_MinnanRedBrick') {
        std.map = minnanBrickTex
        std.bumpMap = tileBump
        std.bumpScale = 0.022
        std.color.setHex(0xffffff)
        std.needsUpdate = true
      } else if (mName === 'M_DunhuangSandCliff') {
        std.map = rammedTex
        std.bumpMap = stoneBump
        std.bumpScale = 0.03
        std.needsUpdate = true
      } else if (mName === 'M_SeaweedThatch') {
        std.bumpMap = tileBump
        std.bumpScale = 0.045
        std.roughness = 0.92
        std.needsUpdate = true
      } else if (mName === 'M_Bluestone') {
        std.map = bluestoneTex
        std.bumpMap = stoneBump
        std.bumpScale = 0.02
        std.color.setHex(0xffffff)
        std.needsUpdate = true
      } else if (mName === 'M_GanBlueBrick') {
        std.map = ganBrickTex
        std.bumpMap = stoneBump
        std.bumpScale = 0.024
        std.color.setHex(0xffffff)
        std.needsUpdate = true
      } else if (mName === 'M_JxRedSandstone') {
        std.map = redStoneTex
        std.bumpMap = stoneBump
        std.bumpScale = 0.026
        std.color.setHex(0xffffff)
        std.needsUpdate = true
      } else if (mName === 'M_Hanbaiyu') {
        std.map = marbleTex
        std.bumpMap = stoneBump
        std.bumpScale = 0.012
        std.color.setHex(0xffffff)
        std.roughness = 0.34
        std.needsUpdate = true
      } else if (mName === 'M_RammedEarth') {
        std.map = rammedTex
        std.color.setHex(0xffffff)
        std.roughness = 0.85
        std.needsUpdate = true
      } else if (mName === 'M_CourtyardWater') {
        std.color.setHex(0x184750)
        std.roughness = 0.05
        std.metalness = 0.68
        std.needsUpdate = true
      } else if (mName === 'M_LanternGlow') {
        std.emissive = new THREE.Color(0xffae42)
        std.emissiveIntensity = 2.4
        std.needsUpdate = true
      } else if (mName === 'M_WindowWarmSilk') {
        std.emissive = new THREE.Color(0xf2be6b)
        std.emissiveIntensity = 0.48
        std.needsUpdate = true
      } else if (mName === 'M_Rattan' || mName === 'M_BambooWeave') {
        std.map = rattanTex
        std.needsUpdate = true
      } else if (mName === 'M_XuanSilk' || mName.includes('Glass') || mName.includes('Stained')) {
        std.transparent = true
        if (std.opacity >= 0.99) std.opacity = mName === 'M_XuanSilk' ? 0.91 : 0.72
        std.side = THREE.DoubleSide
      }
    }
  })
}

export async function loadGlbClone(url: string, cloneMaterials = true): Promise<THREE.Group> {
  if (!templateCache.has(url)) {
    const promise = new Promise<THREE.Group>((resolve, reject) => {
      loader.load(
        url,
        (gltf) => {
          enhanceOrientalMaterials(gltf.scene, false)
          resolve(gltf.scene)
        },
        undefined,
        (err) => {
          templateCache.delete(url)
          reject(err)
        },
      )
    })
    templateCache.set(url, promise)
  }

  const template = await templateCache.get(url)!
  const cloned = template.clone(true)
  if (cloneMaterials) {
    cloned.traverse((obj) => {
      const mesh = obj as THREE.Mesh
      if (mesh.isMesh) {
        mesh.castShadow = true
        mesh.receiveShadow = true
        mesh.material = Array.isArray(mesh.material)
          ? mesh.material.map((m) => m.clone())
          : mesh.material.clone()
      }
    })
  }
  return cloned
}
