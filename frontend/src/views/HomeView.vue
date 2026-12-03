<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import WholeBuildingStage, {
  type StageLightMood,
  type StageViewPreset,
} from '@/components/common/WholeBuildingStage.vue'
import DynastyPopUpBook from '@/components/home/DynastyPopUpBook.vue'
import HomeDeconstructStage from '@/components/home/HomeDeconstructStage.vue'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import ClassicalOrnament from '@/components/common/ClassicalOrnament.vue'
import {
  DECONSTRUCT_SUBJECTS,
  formatShichen,
  type DeconstructSubjectMeta,
} from '@/constants/orientalTheme'
import {
  ProceduralIslandStage,
  type SolarTelemetryInfo,
} from '@/three/ProceduralIslandStage'
import type { IslandSceneJson, OpeningType } from '@/types/api'
import { useMentorStore } from '@/stores/useMentorStore'

const router = useRouter()
const mentorStore = useMentorStore()

// ── 00. 首次会话沉檀盘长开卷序幕（1.05s 极简金石印信，点击或滚轮即刻揭幕） ──
const INTRO_SESSION_KEY = 'qiju_scroll_intro_seen_v4'
const introVisible = ref(false)
const introProgress = ref(0)
const introGlyphIndex = ref(0)
const introGlyphs = ['仰观', '展册', '筑居']
let introTimer: ReturnType<typeof setInterval> | null = null

function dismissIntro() {
  if (!introVisible.value) return
  introVisible.value = false
  if (typeof sessionStorage !== 'undefined') {
    sessionStorage.setItem(INTRO_SESSION_KEY, '1')
  }
  if (introTimer) {
    clearInterval(introTimer)
    introTimer = null
  }
}

// ── 10 步一镜到底滚轮编排：0 苍穹大殿 -> 1 靛青总序 -> 2..7 六卷 WebGL 曲面立体书 -> 8 素绢格物 -> 9 昼夜拉帘终章 ──
const TOTAL_STEPS = 10
const activeStep = ref(0)

const deckSlideIndex = computed(() => {
  if (activeStep.value <= 1) return activeStep.value
  if (activeStep.value <= 7) return 2
  return activeStep.value - 5
})

const bookPageIndex = computed(() => {
  if (activeStep.value < 2) return 0
  if (activeStep.value > 7) return 5
  return activeStep.value - 2
})

interface SpineNavNode {
  step: number
  shortLabel: string
  subHint: string
  isBookLeaf?: boolean
}

const spineNodes: SpineNavNode[] = [
  { step: 0, shortLabel: '卷首', subHint: '苍穹金殿' },
  { step: 1, shortLabel: '总序', subHint: '时序七域' },
  { step: 2, shortLabel: '册·唐', subHint: '佛光南禅', isBookLeaf: true },
  { step: 3, shortLabel: '册·五代', subHint: '福州华林', isBookLeaf: true },
  { step: 4, shortLabel: '册·北宋', subHint: '正定摩尼', isBookLeaf: true },
  { step: 5, shortLabel: '册·辽金', subHint: '应县独乐', isBookLeaf: true },
  { step: 6, shortLabel: '册·蒙元', subHint: '永乐三清', isBookLeaf: true },
  { step: 7, shortLabel: '册·今传', subHint: '样式雷脉', isBookLeaf: true },
  { step: 8, shortLabel: '卷贰', subHint: '江右格物' },
  { step: 9, shortLabel: '终章', subHint: '昼夜今居' },
]

function goToStep(target: number) {
  activeStep.value = Math.max(0, Math.min(TOTAL_STEPS - 1, target))
}

function stepBy(delta: number) {
  goToStep(activeStep.value + delta)
}

function handleBookSelectPage(pageIdx: number) {
  goToStep(2 + Math.max(0, Math.min(5, pageIdx)))
}

// ── 01. 首屏苍穹金殿（含最新 Blender 精雕宋元原构国宝！） ──
const heroStageRef = ref<InstanceType<typeof WholeBuildingStage> | null>(null)
const heroXray = ref(false)
const heroLightMood = ref<StageLightMood>('DUSK')
const heroViewPreset = ref<StageViewPreset>('AERIAL')

interface HeroMasterpiece {
  code: string
  eraBadge: string
  shortTitle: string
  fullName: string
  glbUrl: string
  caption: string
}

const heroMasterpieces: HeroMasterpiece[] = [
  {
    code: 'tang_foguang',
    eraBadge: '唐 · 857',
    shortTitle: '佛光寺东大殿',
    fullName: '山西五台 · 佛光寺东大殿（唐代殿堂最高范本）',
    glbUrl: '/models/monument_tang_foguang.glb',
    caption: '七间单檐庑殿 · 七铺作双杪双下昂 · 出檐近四米',
  },
  {
    code: 'song_monidian',
    eraBadge: '北宋 · 1052',
    shortTitle: '正定摩尼殿',
    fullName: '河北正定 · 隆兴寺摩尼殿（十字四面抱厦孤品）',
    glbUrl: '/models/monument_song_monidian.glb',
    caption: '重檐歇山绿琉璃剪边 · 四面山花向前龟头屋抱厦',
  },
  {
    code: 'liao_yingxian',
    eraBadge: '辽 · 1056',
    shortTitle: '朔州应县木塔',
    fullName: '山西应县 · 佛宫寺释迦塔（67.31米世界最高纯木塔）',
    glbUrl: '/models/monument_song_yingxian_pagoda.glb',
    caption: '五明四暗八角九层 · 外檐三杪无昂 · 五十四种斗拱',
  },
  {
    code: 'tang_nanchan',
    eraBadge: '唐 · 782',
    shortTitle: '五台南禅寺',
    fullName: '山西五台 · 南禅寺大殿（中国现存最古老原构木殿）',
    glbUrl: '/models/monument_tang_nanchan.glb',
    caption: '建中三年遗珍 · 殿内彻上无柱 · 五铺作双抄偷心造',
  },
  {
    code: 'mingqing_taihe',
    eraBadge: '明清官式',
    shortTitle: '紫禁太和金殿',
    fullName: '北京中轴 · 紫禁城三台重檐太和殿（样式雷烫样极则）',
    glbUrl: '/models/monument_mingqing_palace.glb',
    caption: '三层汉白玉须弥座 · 十一间重檐庑殿 · 斗口模数巅峰',
  },
]

const heroSelectedIdx = ref(0)
const currentHeroPalace = computed(
  () => heroMasterpieces[heroSelectedIdx.value] || heroMasterpieces[0],
)

function selectHeroIdx(idx: number) {
  heroSelectedIdx.value = idx
  heroXray.value = false
}

function toggleHeroPreset() {
  const next: StageViewPreset = heroViewPreset.value === 'AWE' ? 'AERIAL' : 'AWE'
  heroViewPreset.value = next
  heroStageRef.value?.setCameraPreset(next)
}

// ── 02. 故宫特展无框丹青导言厅（悬停四维长廊实时切换全幅背景光追画卷） ──
interface PrefaceGalleryColumn {
  num: string
  seal: string
  icon: 'dougong' | 'map' | 'mortise' | 'pagoda'
  title: string
  desc: string
  muralImg: string
  action: () => void
}

const prefaceSteps: PrefaceGalleryColumn[] = [
  {
    num: '壹',
    seal: '时序正脉',
    icon: 'dougong',
    title: '唐宋辽金元 · 原构六纪',
    desc: '自 782 五台南禅寺至元代永乐宫，以立体折页古籍重现斗拱由雄大如翼至大额减柱的千年铁律。',
    muralImg: '/renders/render_11_song_yuan_timber_canon.jpg',
    action: () => goToStep(2),
  },
  {
    num: '贰',
    seal: '地理星火',
    icon: 'map',
    title: '华北核心 · 南方孤点 · 江右风土',
    desc: '山西独占早期原构七成，闽浙粤存华林、保国、祖庙孤品，江西十一市承样式雷与天井围屋。',
    muralImg: '/renders/render_08_jiangxi_four_landmarks.jpg',
    action: () => router.push('/chronicle?tab=atlas'),
  },
  {
    num: '叁',
    seal: '样式雷脉',
    icon: 'mortise',
    title: '五层烫样 · 材分斗口解剖',
    desc: '复刻江西永修样式雷进呈御览之立体烫样，逐层悬浮拆解台基、柱网、双杪下昂铺作与屋盖。',
    muralImg: '/renders/render_06_jiangxi_yangshilei_showcase.jpg',
    action: () => router.push('/deconstruct'),
  },
  {
    num: '肆',
    seal: '古器今居',
    icon: 'pagoda',
    title: '由殿入室 · 咫尺四时日影',
    desc: '将千年大木气韵化为宋案明椅、冰裂花窗与二十四节气天光，安放进当代青年的二十平米居室。',
    muralImg: '/renders/render_01_spring_icecrack_sun.jpg',
    action: () => router.push('/studio'),
  },
]

const activePrefaceHover = ref(0)
const currentPrefaceMural = computed(
  () => prefaceSteps[activePrefaceHover.value]?.muralImg || prefaceSteps[0].muralImg,
)

const countersAnimated = ref(false)
const statValues = ref([0, 0, 0, 0])
const statDefs = [
  { target: 105, suffix: '套', label: '米制三维古建与器物' },
  { target: 28, suffix: '座', label: '宋元原构国宝入录' },
  { target: 70, suffix: '%+', label: '山西早期木构核心占比' },
  { target: 11, suffix: '市', label: '江西赣鄱风土全覆盖' },
]

function triggerCountersOnce() {
  if (countersAnimated.value) return
  countersAnimated.value = true
  const start = performance.now()
  const dur = 1100
  const tick = (now: number) => {
    const t = Math.min(1, (now - start) / dur)
    const ease = 1 - Math.pow(1 - t, 3)
    statValues.value = statDefs.map((d) => Math.round(d.target * ease))
    if (t < 1) requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}

watch(activeStep, (step) => {
  if (step === 1) triggerCountersOnce()
  finaleStage?.setPaused(step !== 9)
})

// ── 08. 卷贰 · 样式雷格物天工（全屏实时 Three.js 五层凌空爆炸烫样剧场） ──
interface HomeSpecimenTab {
  code: string
  eraBadge: string
  shortTitle: string
  subject: DeconstructSubjectMeta
}

const FEATURED_SPECIMEN_DEFS: { code: string; eraBadge: string; shortTitle: string }[] = [
  { code: 'arch_ganpai_skywell', eraBadge: '江右赣派', shortTitle: '赣派流坑天井' },
  { code: 'arch_tang_dougong', eraBadge: '盛唐大木', shortTitle: '唐代柱头斗拱' },
  { code: 'arch_hakka_weiwu', eraBadge: '客家巨堡', shortTitle: '赣南九井围屋' },
  { code: 'song_pingtouan', eraBadge: '两宋小木', shortTitle: '宋式夹头榫案' },
  { code: 'ming_quanyi', eraBadge: '明式硬木', shortTitle: '明式黄花梨椅' },
  { code: 'mortise_luban_lock', eraBadge: '几何母体', shortTitle: '六子鲁班锁芯' },
]

const deconstructTabs: HomeSpecimenTab[] = FEATURED_SPECIMEN_DEFS.map((def) => {
  const found =
    DECONSTRUCT_SUBJECTS.find((s) => s.code === def.code) || DECONSTRUCT_SUBJECTS[0]
  return {
    code: found.code,
    eraBadge: def.eraBadge,
    shortTitle: def.shortTitle,
    subject: found,
  }
})

const activeSpecimenIdx = ref(0)
const homeExplodeAmount = ref(0.74)
const homeWireframe = ref(false)
const hoveredPartOrder = ref<number | null>(null)

const currentSpecimenTab = computed(
  () => deconstructTabs[activeSpecimenIdx.value] || deconstructTabs[0],
)
const currentDeconstructSubject = computed(() => currentSpecimenTab.value.subject)

const inspectedPart = computed(() => {
  const parts = currentDeconstructSubject.value.parts
  if (hoveredPartOrder.value !== null) {
    const hit = parts.find((p) => p.order === hoveredPartOrder.value)
    if (hit) return hit
  }
  return parts[parts.length - 1] || parts[0]
})

function selectHomeSpecimen(idx: number) {
  activeSpecimenIdx.value = idx
  hoveredPartOrder.value = null
  if (homeExplodeAmount.value < 0.25) {
    homeExplodeAmount.value = 0.74
  }
}

function toggleExplodeSnap() {
  homeExplodeAmount.value = homeExplodeAmount.value > 0.35 ? 0 : 0.78
}

// ── 09. 终章 · 由殿入室：全屏实时二十四节气花窗日影雅居剧场 ──
const finaleStageHostEl = ref<HTMLElement | null>(null)
let finaleStage: ProceduralIslandStage | null = null

const finaleSolarTerm = ref('春分')
const finaleSolarHour = ref(15.6)
const finaleWindowType = ref<OpeningType>('win_icecrack')
const finalePalette = ref('tianqing')
const activeFinalePresetId = ref('spring_icecrack')
const activeGatewayHover = ref(0)

const finaleTelemetry = ref<SolarTelemetryInfo>({
  elevationDeg: 38.4,
  isNight: false,
  shichenText: formatShichen(15.6),
  telemetryText: '太阳高度角 38.4° · 冰裂花窗竹影实时投射',
})

interface FinaleMoodPreset {
  id: string
  label: string
  sub: string
  term: string
  hour: number
  winType: OpeningType
  palette: string
}

const finalePresets: FinaleMoodPreset[] = [
  {
    id: 'spring_icecrack',
    label: '春分 · 冰裂斜阳',
    sub: '汝窑天青 · 申时碎玉竹影',
    term: '春分',
    hour: 15.6,
    winType: 'win_icecrack',
    palette: 'tianqing',
  },
  {
    id: 'summer_manzhou',
    label: '小满 · 满洲琉璃',
    sub: '广作五彩套色 · 胭脂宝蓝光斑',
    term: '小满',
    hour: 16.2,
    winType: 'win_guang_manzhou',
    palette: 'qiuxiang',
  },
  {
    id: 'autumn_tang',
    label: '秋分 · 盛唐直棂',
    sub: '佛光寺朱漆三棱破子窗 · 暮霞',
    term: '秋分',
    hour: 17.3,
    winType: 'win_tang_pozi',
    palette: 'tang_jin',
  },
  {
    id: 'winter_night',
    label: '冬至 · 竹灯夜读',
    sub: '松烟霁月 · 东阳竹编暖灯',
    term: '冬至',
    hour: 21.0,
    winType: 'win_icecrack',
    palette: 'songyan',
  },
]

function buildFinaleScene(): IslandSceneJson {
  return {
    walls: [
      [-2.35, -2.0],
      [-2.35, 2.0],
      [2.35, 2.0],
      [2.35, -2.0],
    ],
    openings: [
      { wallIndex: 0, offset: 0.5, width: 1.92, type: finaleWindowType.value },
      { wallIndex: 2, offset: 0.75, width: 0.95, type: 'door_open' },
    ],
    palette: finalePalette.value,
    solarTerm: finaleSolarTerm.value,
    solarHour: finaleSolarHour.value,
    items: [
      { uid: 'fn_rug', code: 'modern_floor_rug_ink', x: -0.38, z: -0.02, rotY: 0 },
      { uid: 'fn_table', code: 'song_pingtouan', x: -0.45, z: -0.05, rotY: 0 },
      { uid: 'fn_chair', code: 'ming_quanyi', x: -0.45, z: -0.88, rotY: -4 },
      { uid: 'fn_shelf', code: 'duobaoge_shelf', x: 0.96, z: -1.68, rotY: 0 },
      { uid: 'fn_screen', code: 'screen_silk', x: 1.24, z: 0.66, rotY: -36 },
      { uid: 'fn_vase', code: 'celadon_vase', x: -0.92, z: -0.05, rotY: 10 },
      { uid: 'fn_tea', code: 'song_tea_whisk_set', x: -0.2, z: -0.05, rotY: 0 },
      { uid: 'fn_lamp', code: 'lantern_bamboo', x: -1.75, z: -1.42, rotY: 0 },
      { uid: 'fn_scroll', code: 'wall_landscape_scroll', x: -0.35, z: -1.91, rotY: 0 },
    ],
  }
}

function applyFinalePreset(preset: FinaleMoodPreset) {
  activeFinalePresetId.value = preset.id
  const winChanged = finaleWindowType.value !== preset.winType
  finaleSolarTerm.value = preset.term
  finaleSolarHour.value = preset.hour
  finaleWindowType.value = preset.winType
  finalePalette.value = preset.palette

  if (!finaleStage) return
  if (winChanged) {
    finaleStage.applyScene(buildFinaleScene(), false)
  } else {
    finaleStage.applyPalette(preset.palette)
    finaleStage.setSolarState(preset.term, preset.hour)
  }
}

function onFinaleHourSlide(ev: Event) {
  const val = parseFloat((ev.target as HTMLInputElement).value)
  if (Number.isNaN(val)) return
  finaleSolarHour.value = val
  activeFinalePresetId.value = ''
  finaleStage?.setSolarState(finaleSolarTerm.value, val)
}

interface FinaleGatewayEntry {
  vol: string
  title: string
  icon: 'pagoda' | 'branch' | 'ruler' | 'compass'
  desc: string
  action: () => void
}

const finaleGateways: FinaleGatewayEntry[] = [
  {
    vol: '卷叁',
    title: '方寸筑屿 · 三维营造台',
    icon: 'pagoda',
    desc: '自定义真实户型墙线、九式古窗与二十四节气实时日轨，支持扫码 AR 投射。',
    action: () => router.push('/studio'),
  },
  {
    vol: '卷肆',
    title: '万家雅集 · 共创群岛',
    icon: 'branch',
    desc: '漫游全站 16 座东方微缩雅居，一键「借景套入」智能缩放适配自家户型。',
    action: () => router.push('/archipelago'),
  },
  {
    vol: '卷伍',
    title: '器脉万象 · 数据图谱',
    icon: 'ruler',
    desc: '九州民居六维平行坐标、梁思成五朝雷达与营造古籍双层知识图谱。',
    action: () => router.push('/insights'),
  },
  {
    vol: '司南',
    title: '营造司南 · 古籍问对',
    icon: 'compass',
    desc: '合参《营造法式》《长物志》《园冶》语料，实时品鉴居室动线、留白与设色。',
    action: () => mentorStore.openDrawer('ask'),
  },
]

// ── 精准防连跳滚轮 / 触控板 / 键盘编排器（兼容内部可滚动抽屉 data-inner-scroll） ──
let lastStepTime = 0
let prevWheelAbs = 0
let wheelQuietTimer: ReturnType<typeof setTimeout> | null = null
let touchStartY = 0

function handleWheel(e: WheelEvent) {
  if (introVisible.value) {
    e.preventDefault()
    dismissIntro()
    return
  }
  if (window.innerWidth < 960 || window.innerHeight < 620) return

  // 若鼠标位于双索引名录抽屉等内部滚动容器，允许其自然滚动！
  const target = e.target as HTMLElement | null
  const innerScroll = target?.closest('[data-inner-scroll]') as HTMLElement | null
  if (innerScroll && innerScroll.scrollHeight > innerScroll.clientHeight + 4) {
    const canUp = e.deltaY < 0 && innerScroll.scrollTop > 1
    const canDown =
      e.deltaY > 0 &&
      innerScroll.scrollTop + innerScroll.clientHeight < innerScroll.scrollHeight - 2
    if (canUp || canDown) return
  }

  const abs = Math.abs(e.deltaY)
  e.preventDefault()
  if (abs < 7) return

  const now = performance.now()
  const elapsed = now - lastStepTime
  const inBookFlipZone = activeStep.value >= 2 && activeStep.value <= 7
  const minLockMs = inBookFlipZone ? 1480 : 880
  const isFreshImpulse =
    elapsed > (inBookFlipZone ? 1050 : 480) && abs > prevWheelAbs * 1.75
  prevWheelAbs = abs

  if (wheelQuietTimer) clearTimeout(wheelQuietTimer)
  wheelQuietTimer = setTimeout(() => {
    prevWheelAbs = 0
  }, 190)

  if (elapsed < minLockMs && !isFreshImpulse) return

  lastStepTime = now
  stepBy(e.deltaY > 0 ? 1 : -1)
}

function handleKeydown(e: KeyboardEvent) {
  const tag = (e.target as HTMLElement | null)?.tagName
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return

  if (introVisible.value && (e.key === 'Enter' || e.key === ' ' || e.key === 'Escape')) {
    e.preventDefault()
    dismissIntro()
    return
  }

  if (e.key === 'ArrowDown' || e.key === 'PageDown' || e.key === ' ') {
    e.preventDefault()
    stepBy(1)
  } else if (e.key === 'ArrowUp' || e.key === 'PageUp') {
    e.preventDefault()
    stepBy(-1)
  } else if (e.key === 'ArrowRight' && activeStep.value >= 2 && activeStep.value < 7) {
    e.preventDefault()
    stepBy(1)
  } else if (e.key === 'ArrowLeft' && activeStep.value > 2 && activeStep.value <= 7) {
    e.preventDefault()
    stepBy(-1)
  }
}

function handleTouchStart(e: TouchEvent) {
  touchStartY = e.touches[0]?.clientY ?? 0
}

function handleTouchEnd(e: TouchEvent) {
  if (window.innerWidth < 960) return
  const endY = e.changedTouches[0]?.clientY ?? touchStartY
  const dy = touchStartY - endY
  if (Math.abs(dy) > 48) {
    stepBy(dy > 0 ? 1 : -1)
  }
}

onMounted(() => {
  const seen =
    typeof sessionStorage !== 'undefined' && sessionStorage.getItem(INTRO_SESSION_KEY) === '1'
  if (!seen) {
    introVisible.value = true
    const started = performance.now()
    introTimer = setInterval(() => {
      const p = Math.min(100, Math.round(((performance.now() - started) / 1050) * 100))
      introProgress.value = p
      introGlyphIndex.value = Math.min(2, Math.floor((p / 100) * 3))
      if (p >= 100) dismissIntro()
    }, 45)
  }

  if (finaleStageHostEl.value) {
    finaleStage = new ProceduralIslandStage({
      container: finaleStageHostEl.value,
      interactive: false,
      autoRotate: true,
      enableZoom: false,
      frustumShiftX: 0.16,
      transparentBg: true,
      shadowMapSize: 1536,
      onSolarTelemetry: (info) => {
        finaleTelemetry.value = info
      },
    })
    finaleStage.applyScene(buildFinaleScene(), false)
    finaleStage.setPaused(activeStep.value !== 9)
  }

  window.addEventListener('wheel', handleWheel, { passive: false })
  window.addEventListener('keydown', handleKeydown)
  window.addEventListener('touchstart', handleTouchStart, { passive: true })
  window.addEventListener('touchend', handleTouchEnd, { passive: true })
})

onBeforeUnmount(() => {
  if (introTimer) clearInterval(introTimer)
  if (wheelQuietTimer) clearTimeout(wheelQuietTimer)
  finaleStage?.dispose()
  finaleStage = null
  window.removeEventListener('wheel', handleWheel)
  window.removeEventListener('keydown', handleKeydown)
  window.removeEventListener('touchstart', handleTouchStart)
  window.removeEventListener('touchend', handleTouchEnd)
})
</script>

<template>
  <div class="home-immersive-viewport">
    <!-- ══ 00. 沉檀盘长开卷序幕 ══ -->
    <transition name="veil-fade">
      <div
        v-if="introVisible"
        class="opening-veil"
        role="button"
        tabindex="0"
        @click="dismissIntro"
      >
        <div class="veil-center">
          <ClassicalOrnament type="endless-knot" :size="36" class="veil-knot" />
          <div class="veil-seal-box">
            <span>{{ introGlyphs[introGlyphIndex] }}</span>
          </div>
          <p class="veil-sub">栖 居 华 章 · 千 年 木 骨</p>
          <div class="veil-bar">
            <i :style="{ width: `${introProgress}%` }"></i>
          </div>
          <ClassicalOrnament type="endless-knot" :size="36" :flip="true" class="veil-knot" />
        </div>
      </div>
    </transition>

    <!-- ══ 右侧悬浮书脊导览轨（10 步：卷首 / 总序 / 六纪立体书[唐·五代·宋·辽金·元·今] / 卷贰 / 终章） ══ -->
    <nav class="imperial-spine-rail" aria-label="长卷与立体书页导览">
      <button
        v-for="node in spineNodes"
        :key="node.step"
        type="button"
        class="spine-btn"
        :class="{
          active: activeStep === node.step,
          'is-leaf': node.isBookLeaf,
        }"
        :title="`${node.shortLabel} · ${node.subHint}`"
        @click="goToStep(node.step)"
      >
        <span class="spine-label">{{ node.shortLabel }}</span>
        <span class="spine-diamond"></span>
      </button>
    </nav>

    <!-- ══ 五幕全屏纵向画轴轨道（第 2 幕承载真 WebGL 曲面柔性翻页六卷立体古籍！） ══ -->
    <div
      class="immersive-deck-track"
      :style="{ transform: `translate3d(0, -${deckSlideIndex * 100}vh, 0)` }"
    >
      <!-- ════════════════════════════════════════════════════════════════════
           STAGE 0 (Slide 0) · 苍穹金殿：破晓推镜 + 浑天赤金节气巨环 + 国宝大殿立威
           ════════════════════════════════════════════════════════════════════ -->
      <section class="deck-screen hero-palace-screen">
        <div class="hero-fullbleed-stage">
          <WholeBuildingStage
            ref="heroStageRef"
            :glb-url="currentHeroPalace.glbUrl"
            :accent-hex="'#E6CB8E'"
            :xray-roof="heroXray"
            :light-mood="heroLightMood"
            :wheel-zoom="false"
            :frustum-shift-x="0.16"
            :cinematic-hero="true"
            :paused="activeStep !== 0"
          />
        </div>

        <!-- 极简高反差柔光暗角：左侧衬字，右翼 72% 彻底通透留给大殿与赤金天球仪！ -->
        <div class="hero-left-vignette" aria-hidden="true"></div>

        <div class="hero-foreground">
          <div class="hero-editorial-col">
            <div class="eyebrow-row">
              <span class="cinnabar-seal">宋元原构 · 样式雷脉</span>
              <span class="eyebrow-line"></span>
              <span class="eyebrow-tag">千年木骨 · 咫尺东方</span>
            </div>

            <h1 class="hero-gilt-title">栖居华章</h1>

            <p class="hero-couplet">仰观唐宋辽金大木之威，俯筑今日咫尺四时之居</p>

            <p class="hero-brief">
              融汇国家文物局国保名录与潘谷西《中国建筑史》<strong>28 座宋元原构木殿谱系</strong>、江西永修<strong>「样式雷」立体烫样</strong>与当代青年居室四时日影。
            </p>

            <div class="hero-cta-row">
              <button type="button" class="cta-imperial-plaque" @click="goToStep(2)">
                <span class="cta-imperial-inner">
                  <OrientalIcon name="scroll" :size="16" />
                  <span>开启六纪立体折页古籍</span>
                  <OrientalIcon name="arrow-right" :size="15" />
                </span>
              </button>

              <button
                type="button"
                class="hero-xray-cta"
                :class="{ active: heroXray }"
                @click="heroXray = !heroXray"
              >
                <OrientalIcon name="layers" :size="15" />
                <span>{{ heroXray ? '合拢大殿屋盖' : '一念揭顶 · 观千年木骨' }}</span>
              </button>
            </div>
          </div>

          <!-- 底部贯穿式五座镇馆国宝丝绸切换带 + 天光视角控台 -->
          <div class="hero-bottom-bar">
            <div class="masterpiece-strip">
              <button
                v-for="(mp, idx) in heroMasterpieces"
                :key="mp.code"
                type="button"
                class="mp-tab"
                :class="{ active: heroSelectedIdx === idx }"
                @click="selectHeroIdx(idx)"
              >
                <span class="mp-era">{{ mp.eraBadge }}</span>
                <strong>{{ mp.shortTitle }}</strong>
              </button>
            </div>

            <div class="hero-Quick-controls">
              <span class="active-mp-caption">{{ currentHeroPalace.caption }}</span>
              <button type="button" class="hq-btn" @click="toggleHeroPreset">
                <OrientalIcon :name="heroViewPreset === 'AWE' ? 'aerial' : 'awe'" :size="13" />
                <span>{{ heroViewPreset === 'AWE' ? '鸟瞰' : '丹陛仰视' }}</span>
              </button>
              <button
                type="button"
                class="hq-btn"
                :class="{ active: heroLightMood === 'DUSK' }"
                @click="heroLightMood = 'DUSK'"
              >
                丹霞
              </button>
              <button
                type="button"
                class="hq-btn"
                :class="{ active: heroLightMood === 'NIGHT' }"
                @click="heroLightMood = 'NIGHT'"
              >
                夜阑
              </button>
            </div>
          </div>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════════════
           STAGE 1 (Slide 1) · 故宫特展级无框丹青导言厅（告别方框堆砌，气韵留白！）
           ════════════════════════════════════════════════════════════════════ -->
      <section class="deck-screen curatorial-prologue-screen">
        <!-- 全幅暗金光追长卷底幕（随下方四维长廊悬停丝滑叠化） -->
        <div class="prologue-mural-backdrop" aria-hidden="true">
          <img :key="currentPrefaceMural" :src="currentPrefaceMural" alt="" class="mural-bg-img" />
          <div class="mural-chiaroscuro"></div>
        </div>

        <div class="prologue-gallery-shell">
          <!-- 上半：左竖排书法金石立轴 × 右策展导言与无框鎏金大字 -->
          <div class="prologue-upper">
            <div class="prologue-calligraphy-axis">
              <span class="axis-zhuwen-stamp">总序</span>
              <i class="axis-gilt-thread"></i>
              <h2 class="axis-vertical-zhongsong">千秋木骨</h2>
            </div>

            <div class="prologue-statement">
              <div class="eyebrow-row">
                <span class="cinnabar-seal">开卷立意</span>
                <span class="eyebrow-line"></span>
                <span class="eyebrow-tag">潘谷西《中国建筑史》· 国保木构普查 · 永修样式雷图档</span>
              </div>

              <h3 class="prologue-grand-heading">自千年原构殿堂，至咫尺东方今居</h3>

              <p class="prologue-poetic-lead">
                自唐建中三年五台南禅寺至元代永乐宫，华夏早期原构木殿<strong>七成聚于三晋</strong>，高阶孤品散落闽、浙、粤；至明清江西永修<strong>「样式雷」</strong>以立体烫样统摄皇家大木，赣鄱十一市天井围屋承接民间烟火——本卷循此正脉，邀你先展立体古籍观万象木骨，再入方寸雅室安四时清欢。
              </p>

              <!-- 无框金石大字纪事（以 1px 泥金短竖线分隔，杜绝廉价统计方盒） -->
              <div class="prologue-unboxed-metrics">
                <div v-for="(st, idx) in statDefs" :key="st.label" class="p-metric">
                  <strong>
                    {{ statValues[idx] }}<small>{{ st.suffix }}</small>
                  </strong>
                  <span>{{ st.label }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 下半：通栏无框一字水墨界尺四维长廊（悬停伸展朱金笔锋并切换背景画卷） -->
          <div class="prologue-scroll-corridor">
            <article
              v-for="(item, idx) in prefaceSteps"
              :key="item.num"
              class="corridor-column"
              :class="{ active: activePrefaceHover === idx }"
              @mouseenter="activePrefaceHover = idx"
              @focus="activePrefaceHover = idx"
              @click="item.action()"
            >
              <span class="col-brush-bar" aria-hidden="true"></span>
              <div class="col-meta-head">
                <span class="col-han-num">卷{{ item.num }} · {{ item.seal }}</span>
                <OrientalIcon :name="item.icon" :size="17" />
              </div>
              <h4>{{ item.title }}</h4>
              <p>{{ item.desc }}</p>
            </article>
          </div>

          <!-- 底部仪式感展卷引线 -->
          <div class="prologue-bottom-cue">
            <button type="button" class="prologue-unfold-btn" @click="goToStep(2)">
              <ClassicalOrnament type="endless-knot" :size="18" />
              <span>继续下滚 · 徐徐展阅《宋元木构六卷立体古籍》</span>
              <OrientalIcon name="arrow-right" :size="14" />
            </button>
          </div>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════════════
           STAGES 2..7 (Slide 2) · 真 Three.js WebGL 曲面折页六卷立体古籍（殿宇破书而出！）
           ════════════════════════════════════════════════════════════════════ -->
      <section class="deck-screen popup-book-screen">
        <DynastyPopUpBook
          :page-index="bookPageIndex"
          :active="activeStep >= 2 && activeStep <= 7"
          @select-page="handleBookSelectPage"
        />
      </section>

      <!-- ════════════════════════════════════════════════════════════════════
           STAGE 8 (Slide 3) · 卷贰：样式雷格物天工（全屏实时 Three.js 五层凌空爆炸烫样剧场）
           ════════════════════════════════════════════════════════════════════ -->
      <section class="deck-screen deconstruct-theater-screen">
        <div class="theater-fullbleed-stage">
          <HomeDeconstructStage
            :subject="currentDeconstructSubject"
            :explode-amount="homeExplodeAmount"
            :wireframe-mode="homeWireframe"
            :highlighted-order="hoveredPartOrder"
            :active="activeStep === 8"
          />
        </div>

        <div class="theater-left-vignette" aria-hidden="true"></div>

        <div class="theater-foreground">
          <div class="deconstruct-editorial-col">
            <div class="eyebrow-row">
              <span class="cinnabar-seal">卷贰 · 样式雷格物</span>
              <span class="eyebrow-line"></span>
              <span class="eyebrow-tag">江西永修烫样世家 · 材分斗口解剖</span>
            </div>

            <h2 class="theater-gilt-heading">一榫一卯皆法度，不施一钉立千秋</h2>

            <p class="theater-sublead">
              <strong>{{ currentSpecimenTab.shortTitle }}</strong>
              <span class="sublead-sep">·</span>
              {{ currentDeconstructSubject.subtitle }}
            </p>

            <!-- 无框泥金细线五层木骨名录（悬停即刻点亮右侧三维对应构件！） -->
            <div
              class="anatomy-layers-list"
              role="list"
              aria-label="五层三维构件解剖索引"
              @mouseleave="hoveredPartOrder = null"
            >
              <button
                v-for="part in currentDeconstructSubject.parts"
                :key="part.nodeName"
                type="button"
                class="anatomy-layer-row"
                :class="{ active: hoveredPartOrder === part.order }"
                @mouseenter="hoveredPartOrder = part.order"
                @focus="hoveredPartOrder = part.order"
                @click="
                  router.push({
                    path: '/deconstruct',
                    query: { code: currentDeconstructSubject.code },
                  })
                "
              >
                <span class="al-tag">{{ part.shortTag }}</span>
                <span class="al-title">{{ part.title }}</span>
                <OrientalIcon name="arrow-right" :size="12" class="al-arrow" />
              </button>
            </div>

            <!-- 定高双行构件法式批注（悬停零抖动） -->
            <div v-if="inspectedPart" class="inspected-part-whisper">
              <span class="ipw-kicker">{{ inspectedPart.shortTag }} · 营造法要</span>
              <p>{{ inspectedPart.desc }}</p>
            </div>

            <!-- 实时榫卯离合滑轨 × 样式雷金线白描切换 -->
            <div class="explode-live-console">
              <label class="elc-slider-wrap">
                <span class="elc-label">榫卯离合 {{ Math.round(homeExplodeAmount * 100) }}%</span>
                <input
                  v-model.number="homeExplodeAmount"
                  type="range"
                  min="0"
                  max="1"
                  step="0.01"
                  class="gilt-range-slider"
                  aria-label="三维榫卯爆炸拆解程度"
                />
              </label>

              <button type="button" class="elc-pill-btn" @click="toggleExplodeSnap">
                <OrientalIcon name="layers" :size="13" />
                <span>{{ homeExplodeAmount > 0.35 ? '严丝合拢' : '凌空拆解' }}</span>
              </button>

              <button
                type="button"
                class="elc-pill-btn"
                :class="{ active: homeWireframe }"
                @click="homeWireframe = !homeWireframe"
              >
                <OrientalIcon name="spark" :size="13" />
                <span>金线白描</span>
              </button>
            </div>

            <div class="theater-cta-row">
              <button
                type="button"
                class="cta-imperial-plaque"
                @click="
                  router.push({
                    path: '/deconstruct',
                    query: { code: currentDeconstructSubject.code },
                  })
                "
              >
                <span class="cta-imperial-inner">
                  <OrientalIcon name="mortise" :size="15" />
                  <span>步入五层拆解与鲁班拼装台</span>
                  <OrientalIcon name="arrow-right" :size="14" />
                </span>
              </button>

              <button
                type="button"
                class="hero-xray-cta"
                @click="router.push('/chronicle?tab=atlas')"
              >
                <OrientalIcon name="map" :size="14" />
                <span>江西十一市与九州舆图</span>
              </button>
            </div>
          </div>

          <!-- 底部贯穿式六具传世木骨与鲁班烫样丝绸切换带 -->
          <div class="hero-bottom-bar">
            <div class="masterpiece-strip">
              <button
                v-for="(item, idx) in deconstructTabs"
                :key="item.code"
                type="button"
                class="mp-tab"
                :class="{ active: activeSpecimenIdx === idx }"
                @click="selectHomeSpecimen(idx)"
              >
                <span class="mp-era">{{ item.eraBadge }}</span>
                <strong>{{ item.shortTitle }}</strong>
              </button>
            </div>

            <div class="hero-Quick-controls">
              <span class="active-mp-caption">
                右侧可拖拽旋观 360° 剖面 · 悬停左栏点亮对应木骨
              </span>
            </div>
          </div>
        </div>
      </section>

      <!-- ════════════════════════════════════════════════════════════════════
           STAGE 9 (Slide 4) · 终章：全屏实时二十四节气花窗日影雅居剧场 + 泥金卷跋
           ════════════════════════════════════════════════════════════════════ -->
      <section class="deck-screen finale-theater-screen">
        <div ref="finaleStageHostEl" class="theater-fullbleed-stage"></div>

        <div class="theater-left-vignette finale-vignette" aria-hidden="true"></div>

        <div class="finale-foreground">
          <div class="finale-editorial-col">
            <div class="eyebrow-row">
              <span class="cinnabar-seal">终章归宿</span>
              <span class="eyebrow-line"></span>
              <span class="eyebrow-tag">由庙堂大木 · 入咫尺今居</span>
            </div>

            <h2 class="theater-gilt-heading">观罢千秋殿宇，且筑一室清欢</h2>

            <p class="theater-sublead">
              千年木构之魂，终归当代起居。拨动下方<strong>二十四节气辰光日轨</strong>，在同一方寸书斋亲历冰裂斜阳、岭南五彩满洲琉璃与冬夜竹灯清辉。
            </p>

            <!-- 实时二十四节气 × 古窗日影推演控台（直接驱动全屏 Three.js 雅居光追！） -->
            <div class="finale-solar-console">
              <div class="fsc-presets">
                <button
                  v-for="pr in finalePresets"
                  :key="pr.id"
                  type="button"
                  class="fsc-preset-btn"
                  :class="{ active: activeFinalePresetId === pr.id }"
                  @click="applyFinalePreset(pr)"
                >
                  {{ pr.label }}
                </button>
              </div>

              <div class="fsc-slider-row">
                <span class="fsc-shichen">
                  <OrientalIcon :name="finaleTelemetry.isNight ? 'moon' : 'sundial'" :size="13" />
                  <span>{{ finaleSolarTerm }} · {{ finaleTelemetry.shichenText }}</span>
                </span>

                <input
                  :value="finaleSolarHour"
                  type="range"
                  min="5.5"
                  max="22.0"
                  step="0.1"
                  class="gilt-range-slider finale-slider"
                  aria-label="推演居室十二时辰日影"
                  @input="onFinaleHourSlide"
                />
              </div>
            </div>

            <!-- 无框一字水墨界尺 2×2 四大门径（与第二屏总序同源美学，彻底摒弃方盒卡片！） -->
            <div class="finale-corridor-grid">
              <article
                v-for="(gw, idx) in finaleGateways"
                :key="gw.vol"
                class="finale-corridor-cell"
                :class="{ active: activeGatewayHover === idx }"
                @mouseenter="activeGatewayHover = idx"
                @focus="activeGatewayHover = idx"
                @click="gw.action()"
              >
                <span class="col-brush-bar" aria-hidden="true"></span>
                <div class="fcc-head">
                  <span class="fcc-vol">{{ gw.vol }} · {{ gw.title }}</span>
                  <OrientalIcon :name="gw.icon" :size="15" />
                </div>
                <p>{{ gw.desc }}</p>
              </article>
            </div>

            <div class="theater-cta-row">
              <button type="button" class="cta-imperial-plaque" @click="router.push('/studio')">
                <span class="cta-imperial-inner">
                  <OrientalIcon name="pagoda" :size="15" />
                  <span>步入「方寸筑屿」亲手筑居</span>
                  <OrientalIcon name="arrow-right" :size="14" />
                </span>
              </button>

              <button type="button" class="hero-xray-cta" @click="mentorStore.openDrawer('ask')">
                <OrientalIcon name="compass" :size="14" />
                <span>唤起「营造司南」古籍品鉴</span>
              </button>
            </div>
          </div>

          <!-- 沉檀泥金一线博物馆级卷跋（取代刺眼红波底栏，首尾气韵浑然一体） -->
          <footer class="finale-museum-colophon">
            <div class="fmc-quote">
              <span class="fmc-verse">「凡构屋之制，皆以材为祖……室雅何须大，花香不在多。」</span>
              <span class="fmc-cite">
                合参潘谷西《中国建筑史》 · 北宋李诫《营造法式》 · 明文震亨《长物志》 · 江西永修样式雷图档
              </span>
            </div>

            <div class="fmc-actions">
              <button type="button" class="fmc-top-btn" @click="goToStep(0)">
                <span>返回卷首苍穹金殿 ↑</span>
              </button>
              <span class="fmc-seal">栖居华章 · 丙午新镌</span>
            </div>
          </footer>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.home-immersive-viewport {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
  background: #140e0b;
}

.immersive-deck-track {
  width: 100%;
  height: 100%;
  will-change: transform;
  transition: transform 0.84s cubic-bezier(0.22, 1, 0.36, 1);
}

.deck-screen {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
}

/* ── 00. 沉檀盘长开卷序幕 ── */
.opening-veil {
  position: fixed;
  inset: 0;
  z-index: 120;
  background: radial-gradient(circle at 50% 45%, #2b1815 0%, #120c0a 75%);
  display: grid;
  place-items: center;
  cursor: pointer;
}
.veil-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
}
.veil-knot {
  color: #c59b4d;
}
.veil-seal-box {
  width: 84px;
  height: 84px;
  padding: 4px;
  border: 2px solid #c59b4d;
  background: #7c1d19;
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.6);
  display: grid;
  place-items: center;
}
.veil-seal-box span {
  width: 100%;
  height: 100%;
  border: 1px solid rgba(248, 236, 212, 0.55);
  display: grid;
  place-items: center;
  font-family: var(--font-serif);
  font-size: 26px;
  font-weight: 700;
  letter-spacing: 0.14em;
  color: #f8efe0;
}
.veil-sub {
  font-family: var(--font-serif);
  font-size: 13px;
  letter-spacing: 0.32em;
  color: #d8c298;
}
.veil-bar {
  width: 160px;
  height: 2px;
  background: rgba(197, 155, 77, 0.22);
  overflow: hidden;
}
.veil-bar i {
  display: block;
  height: 100%;
  background: linear-gradient(90deg, #982621, #e6cb8e);
}
.veil-fade-leave-active {
  transition: opacity 0.55s ease;
}
.veil-fade-leave-to {
  opacity: 0;
}

/* ── 右侧悬浮书脊导览轨 ── */
.imperial-spine-rail {
  position: fixed;
  right: 14px;
  top: 50%;
  transform: translateY(-50%);
  z-index: 55;
  padding: 9px 7px;
  border-radius: 4px;
  background: rgba(20, 14, 11, 0.84);
  border: 1px solid rgba(197, 155, 77, 0.34);
  backdrop-filter: blur(10px);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.spine-btn {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 6px;
  padding: 2.5px 4px;
  background: transparent;
  border: none;
  color: rgba(232, 220, 198, 0.55);
  font-family: var(--font-serif);
  font-size: 10.5px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.spine-btn:hover {
  color: #f5ebd6;
}
.spine-diamond {
  width: 6px;
  height: 6px;
  transform: rotate(45deg);
  border: 1px solid rgba(197, 155, 77, 0.65);
  transition: all 0.22s ease;
}
.spine-btn.active {
  color: #f6e3b4;
  font-weight: 700;
}
.spine-btn.active .spine-diamond {
  background: #b83730;
  border-color: #f6e3b4;
  transform: rotate(45deg) scale(1.3);
}

/* ════════════════════════════════════════════════════════════════════
   STAGE 0 · 首屏苍穹金殿（极简留白 + 巨型赤金天球仪大殿）
   ════════════════════════════════════════════════════════════════════ */
.hero-palace-screen {
  background: #140e0b;
}

.hero-fullbleed-stage {
  position: absolute;
  inset: 0;
  z-index: 1;
}

.hero-left-vignette {
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
  background:
    linear-gradient(
      90deg,
      rgba(17, 11, 9, 0.92) 0%,
      rgba(19, 13, 10, 0.74) 26%,
      rgba(19, 13, 10, 0.14) 48%,
      rgba(19, 13, 10, 0) 68%
    ),
    linear-gradient(180deg, transparent 74%, rgba(15, 10, 8, 0.88) 100%);
}

.hero-foreground {
  position: relative;
  z-index: 5;
  max-width: 1520px;
  height: 100%;
  margin: 0 auto;
  padding: calc(var(--header-height) + 28px) 108px 22px 48px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  pointer-events: none;
}

.hero-editorial-col {
  margin-top: auto;
  margin-bottom: auto;
  max-width: 490px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  pointer-events: auto;
}

.hero-gilt-title {
  font-family: var(--font-serif);
  font-size: clamp(54px, 6vw, 82px);
  font-weight: 700;
  letter-spacing: 0.16em;
  line-height: 1.05;
  background: linear-gradient(180deg, #fff9ec 0%, #f1dfc0 56%, #cfa55c 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 12px 32px rgba(0, 0, 0, 0.72));
}

.hero-couplet {
  font-family: var(--font-serif);
  font-size: 18.5px;
  letter-spacing: 0.1em;
  color: #ebd098;
  border-left: 3px solid #b83730;
  padding-left: 14px;
}

.hero-brief {
  font-size: 13.5px;
  line-height: 1.82;
  color: #cfc0a8;
}
.hero-brief strong {
  color: #f6e7c6;
  font-family: var(--font-serif);
}

.hero-cta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-top: 4px;
}

.hero-xray-cta {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  border-radius: 4px;
  border: 1px solid rgba(230, 203, 142, 0.52);
  background: rgba(24, 17, 13, 0.78);
  backdrop-filter: blur(10px);
  color: #f5e6c8;
  font-family: var(--font-serif);
  font-size: 13.5px;
  font-weight: 700;
  letter-spacing: 0.08em;
  cursor: pointer;
  transition: all 0.24s ease;
}
.hero-xray-cta:hover,
.hero-xray-cta.active {
  background: linear-gradient(180deg, #982621 0%, #641613 100%);
  border-color: #ffe3aa;
  color: #fff8eb;
  box-shadow: 0 8px 26px rgba(152, 38, 33, 0.52);
}

/* 底部五座国宝切换丝带 */
.hero-bottom-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 14px;
  border-radius: 4px;
  background: rgba(20, 14, 11, 0.82);
  border: 1px solid rgba(197, 155, 77, 0.3);
  backdrop-filter: blur(14px);
  pointer-events: auto;
}

.masterpiece-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.mp-tab {
  display: flex;
  align-items: baseline;
  gap: 7px;
  padding: 6px 13px;
  border-radius: 3px;
  border: 1px solid rgba(197, 155, 77, 0.24);
  background: rgba(32, 23, 18, 0.76);
  color: #c9b99f;
  cursor: pointer;
  transition: all 0.2s ease;
}
.mp-tab:hover {
  border-color: #e6cb8e;
  color: #faf0de;
}
.mp-tab.active {
  background: linear-gradient(135deg, #8b221d 0%, #561411 100%);
  border-color: #f0d59c;
  color: #fff6e6;
}
.mp-era {
  font-size: 10.5px;
  color: #dfc084;
  font-family: var(--font-serif);
}
.mp-tab strong {
  font-family: var(--font-serif);
  font-size: 13px;
}

.hero-Quick-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}
.active-mp-caption {
  font-size: 11.5px;
  color: #b8a78e;
  margin-right: 6px;
}
.hq-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 11px;
  border-radius: 3px;
  border: 1px solid rgba(197, 155, 77, 0.34);
  background: rgba(28, 20, 16, 0.86);
  color: #ebd6ae;
  font-family: var(--font-serif);
  font-size: 11.5px;
  cursor: pointer;
}
.hq-btn.active {
  background: #c59b4d;
  color: #191108;
  font-weight: 700;
}

/* ════════════════════════════════════════════════════════════════════
   STAGE 1 · 故宫特展级无框丹青导言厅（沉檀暗金底 + 光追画卷叠化 + 通栏界尺长廊）
   ════════════════════════════════════════════════════════════════════ */
.curatorial-prologue-screen {
  position: relative;
  background: #150f0c;
  color: #f4ecdc;
  display: flex;
  align-items: center;
  padding: calc(var(--header-height) + 24px) 108px 26px 56px;
}

.prologue-mural-backdrop {
  position: absolute;
  inset: 0;
  z-index: 1;
  overflow: hidden;
  pointer-events: none;
}

.mural-bg-img {
  position: absolute;
  right: -4%;
  top: -4%;
  width: 76%;
  height: 82%;
  object-fit: cover;
  opacity: 0.36;
  filter: saturate(0.92) contrast(1.06);
  animation: muralSlowBreath 1.1s var(--ease-ink) forwards;
}

@keyframes muralSlowBreath {
  from {
    opacity: 0.14;
    transform: scale(1.035);
  }
  to {
    opacity: 0.36;
    transform: scale(1);
  }
}

.mural-chiaroscuro {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(
      90deg,
      #150f0c 0%,
      rgba(21, 15, 12, 0.94) 36%,
      rgba(21, 15, 12, 0.52) 72%,
      rgba(21, 15, 12, 0.88) 100%
    ),
    linear-gradient(
      180deg,
      rgba(21, 15, 12, 0.72) 0%,
      rgba(21, 15, 12, 0.18) 38%,
      rgba(21, 15, 12, 0.92) 76%,
      #150f0c 100%
    ),
    radial-gradient(ellipse at 22% 26%, rgba(126, 30, 26, 0.24) 0%, transparent 54%);
}

.prologue-gallery-shell {
  position: relative;
  z-index: 2;
  max-width: 1340px;
  width: 100%;
  height: 100%;
  max-height: 690px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 22px;
}

.prologue-upper {
  display: grid;
  grid-template-columns: 76px 1fr;
  gap: 40px;
  align-items: start;
}

/* 左侧无框金石竖排书法立轴 */
.prologue-calligraphy-axis {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  padding-top: 4px;
}

.axis-zhuwen-stamp {
  width: 38px;
  height: 38px;
  border: 1.5px solid #e6cb8e;
  background: linear-gradient(180deg, #96241f 0%, #681613 100%);
  color: #fbf1e2;
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  display: grid;
  place-items: center;
  box-shadow: 0 8px 22px rgba(92, 22, 19, 0.45);
}

.axis-gilt-thread {
  width: 1px;
  height: 44px;
  background: linear-gradient(180deg, #e6cb8e, rgba(230, 203, 142, 0.18));
}

.axis-vertical-zhongsong {
  writing-mode: vertical-rl;
  font-family: var(--font-serif);
  font-size: 34px;
  font-weight: 700;
  letter-spacing: 0.36em;
  color: #f6ecda;
  text-shadow: 0 8px 28px rgba(0, 0, 0, 0.65);
}

/* 右侧策展导言与无框大字纪事 */
.prologue-statement {
  max-width: 860px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.prologue-grand-heading {
  font-family: var(--font-serif);
  font-size: clamp(30px, 3.3vw, 46px);
  font-weight: 700;
  letter-spacing: 0.09em;
  line-height: 1.18;
  background: linear-gradient(180deg, #fff9ed 0%, #ebd7b2 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.prologue-poetic-lead {
  font-size: 14.5px;
  line-height: 1.95;
  color: #d4c5ae;
  letter-spacing: 0.02em;
}
.prologue-poetic-lead strong {
  color: #f4d99e;
  font-family: var(--font-serif);
  font-weight: 700;
}

.prologue-unboxed-metrics {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 38px;
  padding-top: 10px;
}

.p-metric {
  position: relative;
  padding-right: 38px;
}
.p-metric:not(:last-child)::after {
  content: '';
  position: absolute;
  right: 0;
  top: 8px;
  bottom: 6px;
  width: 1px;
  background: linear-gradient(180deg, transparent, rgba(230, 203, 142, 0.38), transparent);
}
.p-metric strong {
  display: block;
  font-family: var(--font-serif);
  font-size: clamp(30px, 2.8vw, 40px);
  font-weight: 700;
  color: #f2d79c;
  line-height: 1.02;
}
.p-metric strong small {
  font-size: 14px;
  margin-left: 4px;
  color: #c9ae78;
}
.p-metric span {
  display: block;
  margin-top: 5px;
  font-size: 12px;
  letter-spacing: 0.06em;
  color: #a99982;
}

/* 下半：无框一字水墨界尺四维长廊（取代生硬方盒卡片！） */
.prologue-scroll-corridor {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  border-top: 1px solid rgba(214, 178, 106, 0.3);
  border-bottom: 1px solid rgba(214, 178, 106, 0.18);
}

.corridor-column {
  position: relative;
  padding: 20px 24px 20px 20px;
  cursor: pointer;
  transition: background-color 0.32s var(--ease-ink);
}
.corridor-column:not(:last-child) {
  border-right: 1px solid rgba(214, 178, 106, 0.15);
}
.corridor-column:hover,
.corridor-column.active {
  background: linear-gradient(180deg, rgba(152, 38, 33, 0.16) 0%, rgba(197, 155, 77, 0.04) 100%);
}

.col-brush-bar {
  position: absolute;
  top: -1px;
  left: 0;
  height: 2.5px;
  width: 0%;
  background: linear-gradient(90deg, #b83730, #f0d59c);
  transition: width 0.42s var(--ease-ink);
}
.corridor-column:hover .col-brush-bar,
.corridor-column.active .col-brush-bar {
  width: 100%;
}

.col-meta-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #dfc084;
  margin-bottom: 10px;
}
.col-han-num {
  font-family: var(--font-serif);
  font-size: 12px;
  letter-spacing: 0.18em;
  color: #d8b574;
}

.corridor-column h4 {
  font-family: var(--font-serif);
  font-size: 17px;
  color: #faf0df;
  margin-bottom: 7px;
  letter-spacing: 0.05em;
}
.corridor-column p {
  font-size: 12.4px;
  line-height: 1.66;
  color: #b7a790;
}
.corridor-column.active p,
.corridor-column:hover p {
  color: #dfd2bc;
}

.prologue-bottom-cue {
  display: flex;
  justify-content: center;
}

.prologue-unfold-btn {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 9px 24px;
  border-radius: 3px;
  border: 1px solid rgba(230, 203, 142, 0.44);
  background: linear-gradient(90deg, rgba(110, 26, 23, 0.55), rgba(34, 23, 18, 0.78), rgba(110, 26, 23, 0.55));
  color: #f6e6c5;
  font-family: var(--font-serif);
  font-size: 13px;
  letter-spacing: 0.14em;
  cursor: pointer;
  transition: all 0.25s ease;
}
.prologue-unfold-btn:hover {
  border-color: #ffe2a6;
  background: linear-gradient(90deg, #8b221d, #681714);
  transform: translateY(-1px);
  box-shadow: 0 10px 28px rgba(139, 34, 29, 0.45);
}

/* ════════════════════════════════════════════════════════════════════
   STAGES 2..7 · 真三维曲面折页书剧场
   ════════════════════════════════════════════════════════════════════ */
.popup-book-screen {
  background: #130e0b;
}

/* ════════════════════════════════════════════════════════════════════
   STAGE 8 · 卷贰：样式雷格物天工（全屏实时 Three.js 五层凌空爆炸烫样剧场）
   ════════════════════════════════════════════════════════════════════ */
.deconstruct-theater-screen,
.finale-theater-screen {
  position: relative;
  background:
    radial-gradient(ellipse at 68% 46%, rgba(168, 120, 48, 0.14) 0%, transparent 56%),
    radial-gradient(ellipse at 22% 24%, rgba(132, 32, 26, 0.16) 0%, transparent 52%),
    #140e0b;
  color: #f4ecdc;
}

.home-immersive-viewport :deep(.eyebrow-tag) {
  color: #dfc084;
}

.theater-fullbleed-stage {
  position: absolute;
  inset: 0;
  z-index: 1;
}

.theater-left-vignette {
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
  background:
    linear-gradient(
      90deg,
      rgba(16, 11, 9, 0.96) 0%,
      rgba(18, 12, 10, 0.88) 31%,
      rgba(18, 12, 10, 0.28) 52%,
      rgba(18, 12, 10, 0) 72%
    ),
    linear-gradient(180deg, rgba(14, 9, 7, 0.55) 0%, transparent 18%, transparent 78%, rgba(14, 9, 7, 0.9) 100%);
}

.finale-vignette {
  background:
    linear-gradient(
      90deg,
      rgba(15, 10, 8, 0.96) 0%,
      rgba(17, 12, 9, 0.9) 34%,
      rgba(17, 12, 9, 0.34) 55%,
      rgba(17, 12, 9, 0.04) 74%
    ),
    linear-gradient(180deg, rgba(14, 9, 7, 0.55) 0%, transparent 18%, transparent 76%, rgba(13, 9, 7, 0.94) 100%);
}

.theater-foreground,
.finale-foreground {
  position: relative;
  z-index: 5;
  max-width: 1520px;
  height: 100%;
  margin: 0 auto;
  padding: calc(var(--header-height) + 20px) 108px 20px 48px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  pointer-events: none;
}

.deconstruct-editorial-col {
  margin-top: auto;
  margin-bottom: auto;
  max-width: 505px;
  display: flex;
  flex-direction: column;
  gap: 11px;
  pointer-events: auto;
}

.theater-gilt-heading {
  font-family: var(--font-serif);
  font-size: clamp(27px, 2.8vw, 38px);
  font-weight: 700;
  letter-spacing: 0.08em;
  line-height: 1.2;
  background: linear-gradient(180deg, #fff9ec 0%, #edd7b0 65%, #cfa65e 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 8px 24px rgba(0, 0, 0, 0.65));
}

.theater-sublead {
  font-size: 13px;
  line-height: 1.72;
  color: #cabaa2;
}
.theater-sublead strong {
  color: #f4dca6;
  font-family: var(--font-serif);
  font-weight: 700;
}
.sublead-sep {
  margin: 0 6px;
  color: #c59b4d;
}

/* 无框泥金细线五层木骨名录 */
.anatomy-layers-list {
  display: flex;
  flex-direction: column;
  border-top: 1px solid rgba(214, 178, 106, 0.3);
}

.anatomy-layer-row {
  display: grid;
  grid-template-columns: 148px 1fr 16px;
  align-items: center;
  gap: 10px;
  padding: 7px 10px 7px 6px;
  background: transparent;
  border: none;
  border-bottom: 1px solid rgba(214, 178, 106, 0.16);
  color: #d6c8b2;
  text-align: left;
  cursor: pointer;
  transition: all 0.24s var(--ease-ink);
}

.anatomy-layer-row:hover,
.anatomy-layer-row.active {
  background: linear-gradient(90deg, rgba(152, 38, 33, 0.28) 0%, rgba(197, 155, 77, 0.05) 100%);
  padding-left: 12px;
  color: #fff6e6;
}

.al-tag {
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 700;
  color: #e8ca8c;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.al-title {
  font-size: 12px;
  color: #bfb09a;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.anatomy-layer-row:hover .al-title,
.anatomy-layer-row.active .al-title {
  color: #f4e6ce;
}

.al-arrow {
  color: rgba(230, 203, 142, 0.45);
  transition: transform 0.22s ease, color 0.22s ease;
}
.anatomy-layer-row:hover .al-arrow,
.anatomy-layer-row.active .al-arrow {
  color: #f5dcb0;
  transform: translateX(3px);
}

/* 定高双行构件批注（零布局跳动） */
.inspected-part-whisper {
  min-height: 54px;
  padding: 7px 0 7px 12px;
  border-left: 2px solid #b83730;
}
.ipw-kicker {
  display: block;
  font-family: var(--font-serif);
  font-size: 11px;
  letter-spacing: 0.14em;
  color: #dfc084;
  margin-bottom: 3px;
}
.inspected-part-whisper p {
  font-size: 11.8px;
  line-height: 1.56;
  color: #c6b7a0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* 实时榫卯离合滑轨 × 金线白描控台 */
.explode-live-console {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 3px;
  background: rgba(24, 17, 13, 0.76);
  border: 1px solid rgba(214, 178, 106, 0.28);
  backdrop-filter: blur(10px);
}

.elc-slider-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10px;
}

.elc-label {
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: #ebd098;
  white-space: nowrap;
  min-width: 96px;
}

.gilt-range-slider {
  flex: 1;
  height: 3px;
  appearance: none;
  -webkit-appearance: none;
  background: linear-gradient(90deg, #8b221d 0%, #e6cb8e 100%);
  border-radius: 2px;
  outline: none;
  cursor: pointer;
}
.gilt-range-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 13px;
  height: 13px;
  transform: rotate(45deg);
  background: #f8e5b8;
  border: 1.5px solid #8b221d;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.65);
  cursor: pointer;
}

.elc-pill-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: 3px;
  border: 1px solid rgba(214, 178, 106, 0.34);
  background: rgba(34, 24, 18, 0.85);
  color: #e6d2ae;
  font-family: var(--font-serif);
  font-size: 11.5px;
  white-space: nowrap;
  cursor: pointer;
  transition: all 0.2s ease;
}
.elc-pill-btn:hover,
.elc-pill-btn.active {
  background: linear-gradient(180deg, #96241f 0%, #641512 100%);
  border-color: #f6e0ae;
  color: #fff8ea;
}

.theater-cta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-top: 2px;
}

/* ════════════════════════════════════════════════════════════════════
   STAGE 9 · 终章：全屏实时二十四节气雅居剧场 + 无框门径 + 沉檀泥金卷跋
   ════════════════════════════════════════════════════════════════════ */
.finale-editorial-col {
  margin-top: auto;
  margin-bottom: auto;
  max-width: 550px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  pointer-events: auto;
}

.finale-solar-console {
  display: flex;
  flex-direction: column;
  gap: 9px;
  padding: 10px 13px;
  border-radius: 3px;
  background: rgba(22, 15, 12, 0.78);
  border: 1px solid rgba(214, 178, 106, 0.28);
  backdrop-filter: blur(12px);
}

.fsc-presets {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
}

.fsc-preset-btn {
  padding: 5px 6px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.24);
  background: rgba(34, 24, 19, 0.82);
  color: #cbbba1;
  font-family: var(--font-serif);
  font-size: 11.2px;
  white-space: nowrap;
  cursor: pointer;
  transition: all 0.2s ease;
}
.fsc-preset-btn:hover {
  border-color: #e6cb8e;
  color: #faf0de;
}
.fsc-preset-btn.active {
  background: linear-gradient(135deg, #8f241f 0%, #591411 100%);
  border-color: #f2d79e;
  color: #fff7e8;
  font-weight: 700;
}

.fsc-slider-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.fsc-shichen {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: #edd29a;
  white-space: nowrap;
  min-width: 196px;
}

.finale-slider {
  background: linear-gradient(90deg, #4b6594 0%, #f0c97d 52%, #d87b48 76%, #3f537a 100%);
}

/* 无框一字水墨界尺 2×2 四大门径（与 Stage 1 策展长廊完全同宗！） */
.finale-corridor-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  border-top: 1px solid rgba(214, 178, 106, 0.32);
  border-bottom: 1px solid rgba(214, 178, 106, 0.2);
}

.finale-corridor-cell {
  position: relative;
  padding: 12px 16px 12px 12px;
  cursor: pointer;
  transition: background-color 0.28s var(--ease-ink);
}
.finale-corridor-cell:nth-child(odd) {
  border-right: 1px solid rgba(214, 178, 106, 0.16);
}
.finale-corridor-cell:nth-child(-n + 2) {
  border-bottom: 1px solid rgba(214, 178, 106, 0.16);
}
.finale-corridor-cell:hover,
.finale-corridor-cell.active {
  background: linear-gradient(180deg, rgba(152, 38, 33, 0.18) 0%, rgba(197, 155, 77, 0.04) 100%);
}
.finale-corridor-cell:hover .col-brush-bar,
.finale-corridor-cell.active .col-brush-bar {
  width: 100%;
}

.fcc-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #eccf96;
  margin-bottom: 5px;
}
.fcc-vol {
  font-family: var(--font-serif);
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 0.05em;
  color: #faf0df;
}
.finale-corridor-cell p {
  font-size: 11.6px;
  line-height: 1.54;
  color: #bcae97;
}
.finale-corridor-cell:hover p,
.finale-corridor-cell.active p {
  color: #e4d7c2;
}

/* 沉檀泥金一线博物馆级卷跋 */
.finale-museum-colophon {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 11px 16px;
  border-radius: 3px;
  background: rgba(18, 12, 9, 0.82);
  border-top: 1px solid rgba(214, 178, 106, 0.38);
  border-bottom: 1px solid rgba(214, 178, 106, 0.16);
  backdrop-filter: blur(14px);
  pointer-events: auto;
}

.fmc-quote {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 12px;
}

.fmc-verse {
  font-family: var(--font-serif);
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #f6ecda;
}

.fmc-cite {
  font-size: 11.2px;
  color: #b7a488;
}

.fmc-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.fmc-top-btn {
  padding: 5px 13px;
  border-radius: 3px;
  border: 1px solid rgba(230, 203, 142, 0.44);
  background: rgba(34, 22, 18, 0.78);
  color: #f4e4c4;
  font-family: var(--font-serif);
  font-size: 11.5px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.fmc-top-btn:hover {
  background: #8b221d;
  border-color: #ffe2a8;
  color: #fff8eb;
}

.fmc-seal {
  padding: 4px 10px;
  border: 1px solid rgba(230, 203, 142, 0.52);
  background: rgba(124, 29, 25, 0.55);
  font-family: var(--font-serif);
  font-size: 11px;
  letter-spacing: 0.16em;
  color: #f7e8ca;
}

@media (max-width: 959px) {
  .home-immersive-viewport {
    height: auto;
    overflow-y: auto;
  }
  .immersive-deck-track {
    transform: none !important;
  }
  .deck-screen {
    height: auto;
    min-height: 100vh;
  }
  .imperial-spine-rail {
    display: none;
  }
  .hero-foreground,
  .curatorial-prologue-screen,
  .theater-foreground,
  .finale-foreground {
    padding-left: 18px;
    padding-right: 18px;
  }
  .hero-bottom-bar,
  .finale-museum-colophon {
    flex-direction: column;
    align-items: flex-start;
  }
  .prologue-upper,
  .prologue-scroll-corridor,
  .finale-corridor-grid {
    grid-template-columns: 1fr;
  }
  .fsc-presets {
    grid-template-columns: repeat(2, 1fr);
  }
  .fsc-slider-row {
    flex-direction: column;
    align-items: stretch;
  }
  .prologue-calligraphy-axis {
    flex-direction: row;
  }
  .axis-vertical-zhongsong {
    writing-mode: horizontal-tb;
  }
  .axis-gilt-thread {
    width: 36px;
    height: 1px;
  }
}
</style>
