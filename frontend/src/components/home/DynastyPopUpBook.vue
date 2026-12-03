<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js'
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js'
import { loadGlbClone } from '@/three/modelRegistry'
import {
  AUTHORITATIVE_REFERENCES,
  PROVINCE_TIMBER_CLUSTERS,
  SONG_YUAN_BOOK_SPREADS,
  type BookDynastySpread,
  type PopUpModelOption,
} from '@/constants/songYuanTimberCanon'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import ClassicalOrnament from '@/components/common/ClassicalOrnament.vue'

const props = withDefaults(
  defineProps<{
    pageIndex: number
    active?: boolean
  }>(),
  {
    active: true,
  },
)

const emit = defineEmits<{
  (e: 'select-page', idx: number): void
}>()

const router = useRouter()
const spreads = SONG_YUAN_BOOK_SPREADS

const clampedPage = computed(() =>
  Math.max(0, Math.min(spreads.length - 1, props.pageIndex)),
)

const selectedModelCodeBySpread = ref<Record<string, string>>({
  tang: 'tang_foguang',
  wudai: 'wudai_hualin',
  song: 'song_monidian',
  liaojin: 'song_yingxian_pagoda',
  yuan: 'yuan_yonglegong',
  mingqing_jiangxi: 'mingqing_taihe',
})

const currentSpread = computed<BookDynastySpread>(
  () => spreads[clampedPage.value] || spreads[0],
)

const currentModel = computed<PopUpModelOption>(() => {
  const sp = currentSpread.value
  const code = selectedModelCodeBySpread.value[sp.id]
  return sp.models.find((m) => m.code === code) || sp.models[0]
})

const bookXrayRoof = ref(false)
const loadingModel = ref(false)
const showCanonIndexDrawer = ref(false)
const indexTab = ref<'ERA' | 'PROVINCE'>('ERA')

function selectModelOption(spreadId: string, modelCode: string) {
  selectedModelCodeBySpread.value = {
    ...selectedModelCodeBySpread.value,
    [spreadId]: modelCode,
  }
}

function jumpFromIndexEntry(spreadIdx: number, glbUrl?: string) {
  emit('select-page', spreadIdx)
  if (glbUrl) {
    const sp = spreads[spreadIdx]
    const matched = sp?.models.find((m) => m.glbUrl === glbUrl)
    if (matched) {
      selectModelOption(sp.id, matched.code)
    }
  }
  showCanonIndexDrawer.value = false
}

// ============================================================================
// 真 · Three.js WebGL 曲面柔性翻页立体古籍剧场 (True 3D Curved-Page Pop-Up Tome)
// ============================================================================
const stageWrapEl = ref<HTMLElement | null>(null)
const canvasHostEl = ref<HTMLElement | null>(null)

const PAGE_W = 3.08
const PAGE_H = 4.06
const SEG_X = 44
const SEG_Z = 12

interface CurvedLeafRuntime {
  index: number
  group: THREE.Group
  frontGeo: THREE.PlaneGeometry
  backGeo: THREE.PlaneGeometry
  frontMesh: THREE.Mesh
  backMesh: THREE.Mesh
  currentT: number
  startT: number
  targetT: number
  turnStartAt: number
  turnDurationMs: number
}

let renderer: THREE.WebGLRenderer | null = null
let composer: EffectComposer | null = null
let pmrem: THREE.PMREMGenerator | null = null
let envRT: THREE.WebGLRenderTarget | null = null
let scene: THREE.Scene | null = null
let camera: THREE.PerspectiveCamera | null = null
let controls: OrbitControls | null = null
let resizeObs: ResizeObserver | null = null
let rafId = 0
let loadToken = 0

let bookRoot: THREE.Group | null = null
let leftStackMesh: THREE.Mesh | null = null
let rightStackMesh: THREE.Mesh | null = null
let rightTopMat: THREE.MeshStandardMaterial | null = null
const rightBlueprintTextures: THREE.CanvasTexture[] = []
const createdTextures: THREE.Texture[] = []
const leafRuntimes: CurvedLeafRuntime[] = []

// 破书升起立体烫样与青绿山水折纸屏
const popStageAnchor = new THREE.Group()
const popBuildingHolder = new THREE.Group()
const kirigamiGroup = new THREE.Group()
let explodeLinesGroup: THREE.Group | null = null
let pulseRingMesh: THREE.Mesh | null = null
let dustPoints: THREE.Points | null = null

let activeGlbGroup: THREE.Group | null = null
let roofParts: { obj: THREE.Object3D; baseY: number }[] = []
let frameParts: { obj: THREE.Object3D; baseY: number }[] = []
let wallParts: { obj: THREE.Object3D; baseY: number }[] = []

const TURN_DURATION_MS = 1820
const UNFOLD_DURATION_MS = 1380
const FOLD_DURATION_MS = 640

let popPhase: 'IDLE' | 'FOLDING' | 'UNFOLDING' = 'IDLE'
let popPhaseStartAt = 0
let pulseProgress = 1
let explodeProgress = 0
let bookSettleStartAt = 0
let pointerX = 0
let pointerY = 0
let smoothPx = 0
let smoothPy = 0

/**
 * 厚重线装熟宣巨帙翻页阻尼曲线：
 * 前段缓慢蓄力揭起书角（克服纸张自重），中段凌空舒展大弧，末段受书页下气垫缓冲沉稳落定。
 */
function heavyFolioEase(p: number): number {
  if (p <= 0) return 0
  if (p >= 1) return 1
  return p < 0.44
    ? 0.5 * Math.pow(p / 0.44, 2.55)
    : 1 - 0.5 * Math.pow((1 - p) / 0.56, 2.95)
}

/**
 * 庄重沉稳的古建木构立起曲线（摒弃轻浮回弹，呈千钧木骨徐徐擎天之势）
 */
function monumentalUnfoldEase(t: number): number {
  const c = Math.max(0, Math.min(1, t))
  return 1 - Math.pow(1 - c, 3.15)
}

/**
 * 绘制高清熟宣雕版左页纹理（朱丝栏、朝代水印、竖排书名与篆印）
 */
function createLeftFolioTexture(sp: BookDynastySpread): THREE.CanvasTexture {
  const cw = 1024
  const ch = 1360
  const canvas = document.createElement('canvas')
  canvas.width = cw
  canvas.height = ch
  const ctx = canvas.getContext('2d')!

  // 陈年熟宣底色与书脊阴影渐变
  const bgGrad = ctx.createLinearGradient(0, 0, cw, 0)
  bgGrad.addColorStop(0, '#e3d6bc')
  bgGrad.addColorStop(0.12, '#efe5d2')
  bgGrad.addColorStop(0.88, '#ebe0ca')
  bgGrad.addColorStop(1, '#cfc0a4')
  ctx.fillStyle = bgGrad
  ctx.fillRect(0, 0, cw, ch)

  // 宣纸纤维微噪斑
  ctx.fillStyle = 'rgba(120, 86, 42, 0.035)'
  for (let i = 0; i < 420; i++) {
    const rx = (i * 173) % cw
    const ry = (i * 293) % ch
    ctx.fillRect(rx, ry, (i % 5) + 1, 1.5)
  }

  // 外双阑朱丝框（宋刻本规制）
  ctx.strokeStyle = 'rgba(139, 34, 29, 0.68)'
  ctx.lineWidth = 6
  ctx.strokeRect(58, 64, cw - 116, ch - 128)
  ctx.lineWidth = 2
  ctx.strokeRect(70, 76, cw - 140, ch - 152)

  // 竖排朱丝界栏
  ctx.strokeStyle = 'rgba(139, 34, 29, 0.16)'
  ctx.lineWidth = 1.5
  for (let col = 1; col <= 7; col++) {
    const x = 70 + ((cw - 140) / 8) * col
    ctx.beginPath()
    ctx.moveTo(x, 76)
    ctx.lineTo(x, ch - 76)
    ctx.stroke()
  }

  // 巨幅淡朱砂朝代水印
  ctx.save()
  ctx.fillStyle = 'rgba(143, 36, 31, 0.085)'
  ctx.font = 'bold 340px "STZhongsong", "Noto Serif SC", serif'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillText(sp.watermark.slice(0, 2), cw * 0.44, ch * 0.54)
  ctx.restore()

  // 右起第一栏：竖排大字卷名（古籍自右向左竖排规制！）
  ctx.fillStyle = '#241912'
  ctx.font = 'bold 64px "STZhongsong", "Noto Serif SC", serif'
  ctx.textAlign = 'center'
  const cleanTitle = sp.folioTitle.replace(/\s+/g, '')
  for (let i = 0; i < cleanTitle.length; i++) {
    ctx.fillText(cleanTitle[i], cw - 138, 175 + i * 74)
  }

  // 右起第二栏：断代纪年与存世孤例题记
  ctx.fillStyle = '#8b221d'
  ctx.font = 'bold 30px "STZhongsong", "Noto Serif SC", serif'
  const subChars = sp.headline.replace(/\s+/g, '')
  for (let i = 0; i < subChars.length; i++) {
    ctx.fillText(subChars[i], cw - 252, 185 + i * 44)
  }

  // 中左区域：横排考据眉批与学术铁律摘要（便于透视斜角清晰辨读）
  ctx.textAlign = 'left'
  ctx.fillStyle = '#8b221d'
  ctx.fillRect(108, 132, 230, 44)
  ctx.fillStyle = '#faf1e2'
  ctx.font = 'bold 24px "STZhongsong", "Noto Serif SC", serif'
  ctx.fillText(`${sp.pageNo} · ${sp.eraSpan}`, 124, 162)

  ctx.fillStyle = '#5a4634'
  ctx.font = 'bold 25px "Noto Serif SC", serif'
  ctx.fillText(sp.survivingStat.slice(0, 22), 108, 228)

  // 自动断行绘制学术规律正文
  ctx.fillStyle = '#2c2018'
  ctx.font = '26px "Noto Serif SC", serif'
  const text = sp.academicLaw
  const maxCols = 17
  let lineIdx = 0
  for (let p = 0; p < text.length; p += maxCols) {
    ctx.fillText(text.slice(p, p + maxCols), 108, 305 + lineIdx * 46)
    lineIdx++
  }

  // 底部左角：篆刻朱文方印「营造国宝」
  ctx.strokeStyle = '#982520'
  ctx.lineWidth = 4
  ctx.strokeRect(112, ch - 236, 118, 118)
  ctx.fillStyle = 'rgba(152, 37, 32, 0.9)'
  ctx.fillRect(120, ch - 228, 102, 102)
  ctx.fillStyle = '#fbf1e2'
  ctx.font = 'bold 36px "STZhongsong", serif'
  ctx.textAlign = 'center'
  ctx.fillText('木构', 171, ch - 182)
  ctx.fillText('正典', 171, ch - 140)

  // 底部引典题跋
  ctx.textAlign = 'left'
  ctx.fillStyle = '#6c5640'
  ctx.font = '22px "Noto Serif SC", serif'
  ctx.fillText(sp.canonCite.slice(0, 24), 254, ch - 156)

  const tex = new THREE.CanvasTexture(canvas)
  tex.colorSpace = THREE.SRGBColorSpace
  tex.anisotropy = 8
  createdTextures.push(tex)
  return tex
}

/**
 * 绘制高清素绢样式雷罗盘经纬右页纹理（承托破书而出的三维大殿！）
 */
function createRightBlueprintTexture(sp: BookDynastySpread): THREE.CanvasTexture {
  const cw = 1024
  const ch = 1360
  const canvas = document.createElement('canvas')
  canvas.width = cw
  canvas.height = ch
  const ctx = canvas.getContext('2d')!

  const bgGrad = ctx.createLinearGradient(0, 0, cw, 0)
  bgGrad.addColorStop(0, '#d2c3a8')
  bgGrad.addColorStop(0.1, '#f2ead9')
  bgGrad.addColorStop(0.9, '#efe5d1')
  bgGrad.addColorStop(1, '#dfd1b7')
  ctx.fillStyle = bgGrad
  ctx.fillRect(0, 0, cw, ch)

  // 样式雷材分方格暗网
  ctx.strokeStyle = 'rgba(138, 97, 30, 0.12)'
  ctx.lineWidth = 1
  for (let x = 80; x < cw - 60; x += 64) {
    ctx.beginPath()
    ctx.moveTo(x, 76)
    ctx.lineTo(x, ch - 76)
    ctx.stroke()
  }
  for (let y = 80; y < ch - 60; y += 64) {
    ctx.beginPath()
    ctx.moveTo(68, y)
    ctx.lineTo(cw - 68, y)
    ctx.stroke()
  }

  // 外双框
  ctx.strokeStyle = 'rgba(138, 97, 30, 0.62)'
  ctx.lineWidth = 5
  ctx.strokeRect(58, 64, cw - 116, ch - 128)
  ctx.lineWidth = 1.8
  ctx.strokeRect(70, 76, cw - 140, ch - 152)

  // 中央二十四节气泥金罗盘底图
  const cx = cw * 0.52
  const cy = ch * 0.56
  for (const [r, col, dash] of [
    [360, 'rgba(138, 97, 30, 0.42)', []],
    [312, 'rgba(143, 36, 31, 0.34)', [10, 8]],
    [238, 'rgba(28, 44, 66, 0.28)', []],
    [160, 'rgba(138, 97, 30, 0.3)', [6, 6]],
  ] as [number, string, number[]][]) {
    ctx.save()
    ctx.strokeStyle = col
    ctx.lineWidth = 2.2
    ctx.setLineDash(dash)
    ctx.beginPath()
    ctx.arc(cx, cy, r, 0, Math.PI * 2)
    ctx.stroke()
    ctx.restore()
  }

  // 二十四方位刻度线
  ctx.strokeStyle = 'rgba(138, 97, 30, 0.36)'
  ctx.lineWidth = 1.6
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2
    const r0 = i % 6 === 0 ? 150 : 312
    ctx.beginPath()
    ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0)
    ctx.lineTo(cx + Math.cos(a) * 360, cy + Math.sin(a) * 360)
    ctx.stroke()
  }

  // 右上角题签印记
  ctx.fillStyle = '#1c2c42'
  ctx.fillRect(cw - 360, 108, 252, 46)
  ctx.fillStyle = '#f6ecda'
  ctx.font = 'bold 23px "STZhongsong", serif'
  ctx.textAlign = 'center'
  ctx.fillText('样式雷立体折页烫样图', cw - 234, 139)

  // 底部模数标尺刻字
  ctx.fillStyle = '#6c563d'
  ctx.font = 'bold 24px "STZhongsong", serif'
  ctx.fillText(
    `斗拱比 ${sp.dougongRatioPct}%  ·  出檐 ${sp.overhangMeters}m  ·  举折 ${sp.pitchPct}%`,
    cx,
    ch - 118,
  )

  const tex = new THREE.CanvasTexture(canvas)
  tex.colorSpace = THREE.SRGBColorSpace
  tex.anisotropy = 8
  createdTextures.push(tex)
  return tex
}

/**
 * 创建初始位于右页 (+X) 平面、且支持正反独立 UV 的双面网格几何体
 */
function makeBookSheetGeometry(flipBackUv: boolean): THREE.PlaneGeometry {
  const geo = new THREE.PlaneGeometry(PAGE_W, PAGE_H, SEG_X, SEG_Z)
  geo.rotateX(-Math.PI / 2)
  geo.translate(PAGE_W * 0.5, 0, 0)

  // 存储原始 (u, z0) 到 userData 以便每帧精确执行 S 型卷页变形
  const pos = geo.attributes.position
  const uArr = new Float32Array(pos.count)
  const zArr = new Float32Array(pos.count)
  for (let i = 0; i < pos.count; i++) {
    uArr[i] = Math.max(0, Math.min(1, pos.getX(i) / PAGE_W))
    zArr[i] = pos.getZ(i)
  }
  geo.userData.uArr = uArr
  geo.userData.zArr = zArr

  if (flipBackUv) {
    const uv = geo.attributes.uv
    for (let i = 0; i < uv.count; i++) {
      uv.setX(i, 1 - uv.getX(i))
    }
    uv.needsUpdate = true
  }
  return geo
}

/**
 * 顶点级柔性 S 型卷页变形算法：
 * t = 0 时自然拱卧于右叠页之上；0 < t < 1 时书角先行翘起呈优美 S 弧凌空翻越书脊；t = 1 时服帖落于左叠页之上！
 */
function deformSheetGeometry(
  geo: THREE.PlaneGeometry,
  t: number,
  rightBaseY: number,
  leftBaseY: number,
  normalOffset: number,
) {
  const pos = geo.attributes.position
  const uArr = geo.userData.uArr as Float32Array
  const zArr = geo.userData.zArr as Float32Array

  const theta = t * Math.PI
  const bend = Math.sin(t * Math.PI) // 翻至正中 90° 时达峰值 1.0
  const stackY = rightBaseY * (1 - t) + leftBaseY * t

  for (let i = 0; i < pos.count; i++) {
    const u = uArr[i]
    const z0 = zArr[i]

    // 厚重熟宣滞后角与凌空柔美大弧：起页时书角先卷，过脊时饱满分量感，落页时气垫柔降
    const lag = bend * Math.sin(u * Math.PI * 0.88) * 0.56 * Math.cos(t * Math.PI)
    const localAngle = theta - lag
    const r = u * PAGE_W

    const restArch = Math.sin(u * Math.PI) * 0.095
    const cornerCurl = bend * Math.pow(u, 1.65) * (0.1 + (z0 / (PAGE_H * 0.5)) * 0.07)
    const turnLift = bend * Math.sin(u * Math.PI) * 0.44

    const nx = -Math.sin(localAngle) * normalOffset
    const ny = Math.cos(localAngle) * normalOffset

    const vx = Math.cos(localAngle) * r + nx
    const vy = stackY + Math.sin(localAngle) * r + restArch + turnLift + cornerCurl + ny

    pos.setXYZ(i, vx, vy, z0)
  }

  pos.needsUpdate = true
  geo.computeVertexNormals()
}

/**
 * 构建千里江山青绿泥金立体折纸远山祥云屏（随翻页同步折叠与弹立！）
 */
function buildKirigamiPopUpScreens() {
  kirigamiGroup.clear()

  const makePeakShape = (pts: [number, number][]) => {
    const shape = new THREE.Shape()
    shape.moveTo(pts[0][0], pts[0][1])
    for (let i = 1; i < pts.length; i++) {
      shape.lineTo(pts[i][0], pts[i][1])
    }
    shape.closePath()
    return shape
  }

  // 后层石青远山折纸屏
  const backPts: [number, number][] = [
    [-1.25, 0],
    [-0.92, 0.72],
    [-0.54, 0.42],
    [-0.08, 1.18],
    [0.42, 0.58],
    [0.86, 0.94],
    [1.25, 0],
  ]
  const backGeo = new THREE.ExtrudeGeometry(makePeakShape(backPts), {
    depth: 0.018,
    bevelEnabled: false,
  })
  const backMat = new THREE.MeshStandardMaterial({
    color: 0x1d3f54,
    roughness: 0.55,
    metalness: 0.15,
  })
  const backMesh = new THREE.Mesh(backGeo, backMat)
  backMesh.position.set(0, 0, -1.18)
  backMesh.castShadow = true
  kirigamiGroup.add(backMesh)

  // 泥金描边轮廓线
  const backEdges = new THREE.LineSegments(
    new THREE.EdgesGeometry(backGeo),
    new THREE.LineBasicMaterial({ color: 0xe6cb8e, transparent: true, opacity: 0.7 }),
  )
  backEdges.position.copy(backMesh.position)
  kirigamiGroup.add(backEdges)

  // 中层石绿云山折纸屏
  const midPts: [number, number][] = [
    [-1.08, 0],
    [-0.72, 0.52],
    [-0.32, 0.28],
    [0.22, 0.78],
    [0.68, 0.36],
    [1.08, 0],
  ]
  const midGeo = new THREE.ExtrudeGeometry(makePeakShape(midPts), {
    depth: 0.016,
    bevelEnabled: false,
  })
  const midMat = new THREE.MeshStandardMaterial({
    color: 0x2c6458,
    roughness: 0.52,
    metalness: 0.12,
  })
  const midMesh = new THREE.Mesh(midGeo, midMat)
  midMesh.position.set(0, 0, -0.92)
  midMesh.castShadow = true
  kirigamiGroup.add(midMesh)

  const midEdges = new THREE.LineSegments(
    new THREE.EdgesGeometry(midGeo),
    new THREE.LineBasicMaterial({ color: 0xd8b268, transparent: true, opacity: 0.65 }),
  )
  midEdges.position.copy(midMesh.position)
  kirigamiGroup.add(midEdges)
}

function buildThreeBookWorld() {
  if (!scene) return
  bookRoot = new THREE.Group()
  // 赋予微倾书案角，令立体书与高耸大殿同框兼具深邃纵深！
  bookRoot.position.set(0.25, -0.08, 0.12)
  scene.add(bookRoot)

  // 1. 沉檀乌漆玄水镜面长案（倒映金殿与宋锦巨帙）
  const deskDisk = new THREE.Mesh(
    new THREE.CircleGeometry(18, 64),
    new THREE.MeshStandardMaterial({
      color: 0x130d0b,
      roughness: 0.18,
      metalness: 0.48,
    }),
  )
  deskDisk.rotation.x = -Math.PI / 2
  deskDisk.position.y = -0.14
  deskDisk.receiveShadow = true
  bookRoot.add(deskDisk)

  // 2. 四库靛青宋锦硬壳大书封 (#1C2C42) + 四角鎏金铜包角 + 中缝凸起书脊
  const indigoCoverMat = new THREE.MeshStandardMaterial({
    color: 0x1c2c42,
    roughness: 0.58,
    metalness: 0.14,
  })
  const giltBrassMat = new THREE.MeshStandardMaterial({
    color: 0xd8b164,
    roughness: 0.26,
    metalness: 0.82,
  })
  const crimsonSpineMat = new THREE.MeshStandardMaterial({
    color: 0x6e1b18,
    roughness: 0.52,
    metalness: 0.15,
  })

  const coverW = PAGE_W * 2 + 0.36
  const coverH = PAGE_H + 0.32
  const hardcover = new THREE.Mesh(
    new THREE.BoxGeometry(coverW, 0.08, coverH),
    indigoCoverMat,
  )
  hardcover.position.y = -0.05
  hardcover.castShadow = true
  hardcover.receiveShadow = true
  bookRoot.add(hardcover)

  // 鎏金包框与四角如意铜护角
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      const corner = new THREE.Mesh(
        new THREE.BoxGeometry(0.28, 0.095, 0.28),
        giltBrassMat,
      )
      corner.position.set(
        sx * (coverW * 0.5 - 0.11),
        -0.048,
        sz * (coverH * 0.5 - 0.11),
      )
      bookRoot.add(corner)
    }
  }

  // 中央线装锁线书脊梁
  const spineRidge = new THREE.Mesh(
    new THREE.CylinderGeometry(0.085, 0.095, coverH + 0.02, 20),
    crimsonSpineMat,
  )
  spineRidge.rotation.x = Math.PI / 2
  spineRidge.position.set(0, 0.01, 0)
  bookRoot.add(spineRidge)

  for (const zOff of [-1.45, -0.48, 0.48, 1.45]) {
    const clasp = new THREE.Mesh(
      new THREE.BoxGeometry(0.2, 0.03, 0.055),
      giltBrassMat,
    )
    clasp.position.set(0, 0.085, zOff)
    bookRoot.add(clasp)
  }

  // 3. 左右千层宣纸叠页块（随翻页动态消长厚度！）
  const paperBlockMat = new THREE.MeshStandardMaterial({
    color: 0xe2d5bc,
    roughness: 0.78,
    metalness: 0.02,
  })
  leftStackMesh = new THREE.Mesh(
    new THREE.BoxGeometry(PAGE_W - 0.02, 0.16, PAGE_H - 0.02),
    paperBlockMat,
  )
  leftStackMesh.position.set(-PAGE_W * 0.5 - 0.01, 0.04, 0)
  leftStackMesh.castShadow = true
  leftStackMesh.receiveShadow = true
  bookRoot.add(leftStackMesh)

  rightStackMesh = new THREE.Mesh(
    new THREE.BoxGeometry(PAGE_W - 0.02, 0.16, PAGE_H - 0.02),
    paperBlockMat,
  )
  rightStackMesh.position.set(PAGE_W * 0.5 + 0.01, 0.04, 0)
  rightStackMesh.castShadow = true
  rightStackMesh.receiveShadow = true
  bookRoot.add(rightStackMesh)

  // 预生成全部 6 卷的左右宣纸高清纹理
  const leftTextures = spreads.map((sp) => createLeftFolioTexture(sp))
  for (const sp of spreads) {
    rightBlueprintTextures.push(createRightBlueprintTexture(sp))
  }

  // 4. 底层静态左页（第壹卷·唐代左笺）与底层动态右页（当前卷罗盘图纸页）
  const baseLeftGeo = makeBookSheetGeometry(true)
  deformSheetGeometry(baseLeftGeo, 1.0, 0.052, 0.052, 0.002)
  const baseLeftMesh = new THREE.Mesh(
    baseLeftGeo,
    new THREE.MeshStandardMaterial({
      map: leftTextures[0],
      roughness: 0.74,
      metalness: 0.04,
      side: THREE.BackSide,
    }),
  )
  baseLeftMesh.receiveShadow = true
  bookRoot.add(baseLeftMesh)

  const baseRightGeo = makeBookSheetGeometry(false)
  deformSheetGeometry(baseRightGeo, 0.0, 0.175, 0.175, 0.002)
  rightTopMat = new THREE.MeshStandardMaterial({
    map: rightBlueprintTextures[clampedPage.value],
    roughness: 0.72,
    metalness: 0.05,
    side: THREE.FrontSide,
  })
  const baseRightMesh = new THREE.Mesh(baseRightGeo, rightTopMat)
  baseRightMesh.receiveShadow = true
  bookRoot.add(baseRightMesh)

  // 5. 五张可 180° S 型柔性卷曲翻转的双面宣纸书页 (Leaves 0..4，衔接第 1~6 卷！)
  leafRuntimes.length = 0
  for (let i = 0; i < spreads.length - 1; i++) {
    const fGeo = makeBookSheetGeometry(false)
    const bGeo = makeBookSheetGeometry(true)

    const fMat = new THREE.MeshStandardMaterial({
      map: rightBlueprintTextures[i],
      roughness: 0.72,
      metalness: 0.04,
      side: THREE.FrontSide,
    })
    const bMat = new THREE.MeshStandardMaterial({
      map: leftTextures[i + 1],
      roughness: 0.72,
      metalness: 0.04,
      side: THREE.BackSide,
    })

    const fMesh = new THREE.Mesh(fGeo, fMat)
    const bMesh = new THREE.Mesh(bGeo, bMat)
    fMesh.castShadow = true
    fMesh.receiveShadow = true
    bMesh.castShadow = true
    bMesh.receiveShadow = true

    const grp = new THREE.Group()
    grp.add(fMesh)
    grp.add(bMesh)
    bookRoot.add(grp)

    const initT = clampedPage.value > i ? 1 : 0
    const rt: CurvedLeafRuntime = {
      index: i,
      group: grp,
      frontGeo: fGeo,
      backGeo: bGeo,
      frontMesh: fMesh,
      backMesh: bMesh,
      currentT: initT,
      startT: initT,
      targetT: initT,
      turnStartAt: 0,
      turnDurationMs: TURN_DURATION_MS,
    }
    deformSheetGeometry(fGeo, initT, 0.18 - i * 0.02, 0.068 + i * 0.024, 0.0025)
    deformSheetGeometry(bGeo, initT, 0.18 - i * 0.02, 0.068 + i * 0.024, -0.0025)
    grp.visible = initT > 0.001
    leafRuntimes.push(rt)
  }

  // 6. 右页中央破书升起锚点（立于右页拱峰之上，整栋大殿高耸突破书封天际线！）
  popStageAnchor.position.set(PAGE_W * 0.52, 0.24, 0.08)
  bookRoot.add(popStageAnchor)

  buildKirigamiPopUpScreens()
  popStageAnchor.add(kirigamiGroup)
  popStageAnchor.add(popBuildingHolder)

  // 泥金浑天脉冲波纹环（翻页升殿瞬间向外扩散金光！）
  pulseRingMesh = new THREE.Mesh(
    new THREE.RingGeometry(0.95, 1.03, 72),
    new THREE.MeshBasicMaterial({
      color: 0xffe09e,
      transparent: true,
      opacity: 0,
      side: THREE.DoubleSide,
      blending: THREE.AdditiveBlending,
    }),
  )
  pulseRingMesh.rotation.x = -Math.PI / 2
  pulseRingMesh.position.y = 0.02
  popStageAnchor.add(pulseRingMesh)

  // 样式雷四层悬浮揭顶泥金垂准线
  explodeLinesGroup = new THREE.Group()
  const dashMat = new THREE.LineDashedMaterial({
    color: 0xf0d28e,
    dashSize: 0.1,
    gapSize: 0.07,
    transparent: true,
    opacity: 0.62,
  })
  for (const [lx, lz] of [
    [-1.15, -0.95],
    [1.15, -0.95],
    [-1.15, 0.95],
    [1.15, 0.95],
  ]) {
    const lGeo = new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(lx, 0.02, lz),
      new THREE.Vector3(lx, 3.35, lz),
    ])
    const line = new THREE.Line(lGeo, dashMat)
    line.computeLineDistances()
    explodeLinesGroup.add(line)
  }
  explodeLinesGroup.visible = false
  popStageAnchor.add(explodeLinesGroup)

  // 7. 漫天升腾浮金微尘（烘托国宝出世之神圣剧场感）
  const pCount = 110
  const pArr = new Float32Array(pCount * 3)
  for (let i = 0; i < pCount; i++) {
    pArr[i * 3] = (Math.random() - 0.5) * 9.5
    pArr[i * 3 + 1] = 0.1 + Math.random() * 4.2
    pArr[i * 3 + 2] = (Math.random() - 0.5) * 6.8
  }
  const pGeo = new THREE.BufferGeometry()
  pGeo.setAttribute('position', new THREE.BufferAttribute(pArr, 3))
  dustPoints = new THREE.Points(
    pGeo,
    new THREE.PointsMaterial({
      color: 0xf7dca0,
      size: 0.046,
      transparent: true,
      opacity: 0.62,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    }),
  )
  bookRoot.add(dustPoints)

  syncPaperStackHeights(clampedPage.value)
}

function syncPaperStackHeights(pageIdx: number) {
  if (!leftStackMesh || !rightStackMesh) return
  const leftH = 0.036 + pageIdx * 0.022
  const rightH = 0.036 + (spreads.length - 1 - pageIdx) * 0.022
  leftStackMesh.scale.y = leftH / 0.16
  leftStackMesh.position.y = leftH * 0.5 - 0.012
  rightStackMesh.scale.y = rightH / 0.16
  rightStackMesh.position.y = rightH * 0.5 - 0.012

  if (rightTopMat && rightBlueprintTextures[pageIdx]) {
    rightTopMat.map = rightBlueprintTextures[pageIdx]
    rightTopMat.needsUpdate = true
  }
  popStageAnchor.position.y = 0.25
}

async function loadPopUpMonumentGlb(url: string, withPageTurnChoreography = false) {
  if (!scene || !url) return
  const token = ++loadToken
  loadingModel.value = true

  if (withPageTurnChoreography && activeGlbGroup) {
    // 第一阶段 (0~820ms)：随着厚重书页缓缓掀起过脊，先令旧殿与青绿远山从容收折入书心
    popPhase = 'FOLDING'
    popPhaseStartAt = performance.now()
    await new Promise((r) => setTimeout(r, 860))
  }
  if (token !== loadToken || !scene) return

  try {
    const versioned = url.includes('?') ? url : `${url}?v=4`
    const model = await loadGlbClone(versioned, true)
    if (token !== loadToken || !scene) return

    if (activeGlbGroup) {
      popBuildingHolder.remove(activeGlbGroup)
    }

    roofParts = []
    frameParts = []
    wallParts = []

    const box = new THREE.Box3().setFromObject(model)
    const center = box.getCenter(new THREE.Vector3())
    const size = box.getSize(new THREE.Vector3())
    const maxHoriz = Math.max(size.x, size.z, 3.6)
    const fitScale = 2.76 / maxHoriz

    model.position.x -= center.x
    model.position.z -= center.z
    model.position.y -= box.min.y

    const wrapper = new THREE.Group()
    wrapper.add(model)
    wrapper.scale.setScalar(fitScale)

    model.traverse((node) => {
      if (node.name.startsWith('YZ_Roof')) {
        roofParts.push({ obj: node, baseY: node.position.y })
      } else if (node.name.startsWith('YZ_TimberFrame')) {
        frameParts.push({ obj: node, baseY: node.position.y })
      } else if (node.name.startsWith('YZ_Walls')) {
        wallParts.push({ obj: node, baseY: node.position.y })
      }
    })

    activeGlbGroup = wrapper
    popBuildingHolder.add(wrapper)

    // 第三阶段 (1380ms)：待书页翻越中缝露出新卷罗盘图纸，新殿方沉稳厚重地拔地升起！
    popPhase = 'UNFOLDING'
    popPhaseStartAt = performance.now()
    bookSettleStartAt = performance.now() + 420
    pulseProgress = 0
    explodeProgress = bookXrayRoof.value ? 1 : 0
    for (const r of roofParts) r.obj.position.y = r.baseY + explodeProgress * 1.45
    for (const f of frameParts) f.obj.position.y = f.baseY + explodeProgress * 0.56
    for (const w of wallParts) w.obj.position.y = w.baseY + explodeProgress * 0.16
  } catch (err) {
    console.warn('[DynastyPopUpBook] Failed to load GLB:', url, err)
  } finally {
    if (token === loadToken) {
      loadingModel.value = false
    }
  }
}

function applyCameraOffset(w: number, h: number) {
  if (!camera) return
  camera.aspect = w / h
  // 宽屏将立体书与大殿光学中心右移 13%，为左侧悬浮史论铭牌留出通透呼吸区！
  if (w >= 1020) {
    camera.setViewOffset(w, h, -Math.round(w * 0.13), 0, w, h)
  } else {
    camera.clearViewOffset()
  }
  camera.updateProjectionMatrix()
}

function animateBookWorld() {
  rafId = window.requestAnimationFrame(animateBookWorld)
  if (!props.active || !renderer || !scene || !camera || !controls) return

  const now = performance.now()
  const sec = now * 0.001

  // 1. 驱动所有双面宣纸书页按 1820ms 厚重古籍阻尼曲线 S 型卷曲过渡
  for (const lf of leafRuntimes) {
    if (lf.currentT !== lf.targetT) {
      const rBase = 0.18 - lf.index * 0.02
      const lBase = 0.068 + lf.index * 0.024
      const rawP = Math.max(0, Math.min(1, (now - lf.turnStartAt) / lf.turnDurationMs))
      const easedP = heavyFolioEase(rawP)
      lf.currentT = lf.startT + (lf.targetT - lf.startT) * easedP
      if (rawP >= 1) lf.currentT = lf.targetT
      deformSheetGeometry(lf.frontGeo, lf.currentT, rBase, lBase, 0.0025)
      deformSheetGeometry(lf.backGeo, lf.currentT, rBase, lBase, -0.0025)
      lf.group.visible = lf.currentT > 0.0015
    }
  }

  // 2. 驱动古建与青绿山水折纸屏三段式庄重收折/展开（1380ms 无轻浮回弹）
  if (popPhase === 'FOLDING') {
    const p = Math.min(1, (now - popPhaseStartAt) / FOLD_DURATION_MS)
    const remain = Math.max(0.02, 1 - Math.pow(p, 2.1))
    popBuildingHolder.scale.set(0.88 + 0.12 * remain, remain, 0.88 + 0.12 * remain)
    popBuildingHolder.rotation.x = -(1 - remain) * 0.72
    kirigamiGroup.scale.y = Math.max(0.04, remain)
    kirigamiGroup.rotation.x = -(1 - remain) * 1.35
  } else if (popPhase === 'UNFOLDING') {
    const p = Math.min(1, (now - popPhaseStartAt) / UNFOLD_DURATION_MS)
    const eased = Math.max(0.02, monumentalUnfoldEase(p))
    popBuildingHolder.scale.set(0.86 + 0.14 * eased, eased, 0.86 + 0.14 * eased)
    popBuildingHolder.rotation.x = -(1 - eased) * 0.58

    const kiriEased = monumentalUnfoldEase(Math.min(1, p * 1.12))
    kirigamiGroup.scale.y = Math.max(0.04, kiriEased)
    kirigamiGroup.rotation.x = -(1 - kiriEased) * 1.28
    if (p >= 1) popPhase = 'IDLE'
  } else {
    popBuildingHolder.scale.set(1, 1, 1)
    popBuildingHolder.rotation.x = 0
    kirigamiGroup.rotation.x = 0
    kirigamiGroup.scale.y = 1
  }
  // 大殿沉稳缓慢自转
  popBuildingHolder.rotation.y = Math.sin(sec * 0.3) * 0.24

  // 3. 泥金罗盘光波从容扩散
  if (pulseRingMesh && pulseProgress < 1) {
    pulseProgress = Math.min(1, pulseProgress + 0.011)
    const s = 0.35 + pulseProgress * 1.32
    pulseRingMesh.scale.set(s, s, 1)
    const mat = pulseRingMesh.material as THREE.MeshBasicMaterial
    mat.opacity = (1 - pulseProgress) * 0.68
  }

  // 4. 样式雷四层悬浮揭顶平滑插值
  const targetExp = bookXrayRoof.value ? 1 : 0
  if (explodeLinesGroup) explodeLinesGroup.visible = bookXrayRoof.value || explodeProgress > 0.05
  if (Math.abs(explodeProgress - targetExp) > 0.003) {
    explodeProgress += (targetExp - explodeProgress) * 0.11
    for (const r of roofParts) r.obj.position.y = r.baseY + explodeProgress * 1.45
    for (const f of frameParts) f.obj.position.y = f.baseY + explodeProgress * 0.56
    for (const w of wallParts) w.obj.position.y = w.baseY + explodeProgress * 0.16
  }

  // 5. 浮金微尘升腾与书案鼠标微视差呼吸
  if (dustPoints) {
    dustPoints.rotation.y = sec * 0.04
    const pos = dustPoints.geometry.attributes.position
    for (let i = 0; i < pos.count; i++) {
      let y = pos.getY(i) + 0.0045
      if (y > 4.3) y = 0.12
      pos.setY(i, y)
    }
    pos.needsUpdate = true
  }

  if (bookRoot) {
    smoothPx += (pointerX - smoothPx) * 0.04
    smoothPy += (pointerY - smoothPy) * 0.04
    const settleElapsed = (now - bookSettleStartAt) / 680
    const settleDip =
      settleElapsed > 0 && settleElapsed < 1 ? Math.sin(settleElapsed * Math.PI) * -0.016 : 0
    bookRoot.position.y = -0.08 + settleDip
    bookRoot.rotation.y = smoothPx * 0.07
    bookRoot.rotation.x = smoothPy * 0.04
  }

  controls.update()
  if (composer) {
    composer.render()
  } else {
    renderer.render(scene, camera)
  }
}

function handleResize() {
  if (!stageWrapEl.value || !renderer || !camera) return
  const w = Math.max(320, stageWrapEl.value.clientWidth)
  const h = Math.max(280, stageWrapEl.value.clientHeight)
  applyCameraOffset(w, h)
  renderer.setSize(w, h)
  composer?.setSize(w, h)
}

function onPointerMove(e: PointerEvent) {
  pointerX = (e.clientX / Math.max(1, window.innerWidth)) * 2 - 1
  pointerY = (e.clientY / Math.max(1, window.innerHeight)) * 2 - 1
}

let isPageChangingTick = false

watch(
  () => clampedPage.value,
  (nextIdx, prevIdx) => {
    isPageChangingTick = true
    bookXrayRoof.value = false
    const now = performance.now()
    let stepOrder = 0
    const indices =
      typeof prevIdx === 'number' && nextIdx < prevIdx
        ? [...leafRuntimes].reverse()
        : leafRuntimes

    for (const lf of indices) {
      const nextTarget = nextIdx > lf.index ? 1 : 0
      if (lf.targetT !== nextTarget) {
        lf.startT = lf.currentT
        lf.targetT = nextTarget
        lf.turnStartAt = now + stepOrder * 150
        lf.turnDurationMs = TURN_DURATION_MS
        if (nextTarget > 0 || lf.currentT > 0) lf.group.visible = true
        stepOrder++
      }
    }
    syncPaperStackHeights(nextIdx)
    loadPopUpMonumentGlb(currentModel.value.glbUrl, true)
    Promise.resolve().then(() => {
      isPageChangingTick = false
    })
  },
)

watch(
  () => currentModel.value.glbUrl,
  (nextUrl, prevUrl) => {
    // 仅在同一卷内手动切换不同国宝模型时立即加载，绝不抢断翻页三段式收折时序！
    if (!isPageChangingTick && nextUrl && nextUrl !== prevUrl) {
      loadPopUpMonumentGlb(nextUrl, false)
    }
  },
)

onMounted(() => {
  if (!stageWrapEl.value || !canvasHostEl.value) return
  const w = Math.max(320, stageWrapEl.value.clientWidth)
  const h = Math.max(280, stageWrapEl.value.clientHeight)

  scene = new THREE.Scene()
  scene.fog = new THREE.FogExp2(0x130e0b, 0.032)

  camera = new THREE.PerspectiveCamera(35, w / h, 0.1, 80)
  camera.position.set(0.32, 4.38, 6.95)
  applyCameraOffset(w, h)

  renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: true,
    powerPreference: 'high-performance',
  })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.setSize(w, h)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.14
  canvasHostEl.value.appendChild(renderer.domElement)

  pmrem = new THREE.PMREMGenerator(renderer)
  envRT = pmrem.fromScene(new RoomEnvironment(), 0.04)
  scene.environment = envRT.texture
  scene.environmentIntensity = 0.5

  composer = new EffectComposer(renderer)
  composer.addPass(new RenderPass(scene, camera))
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), 0.28, 0.55, 0.82))
  composer.addPass(new OutputPass())

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.065
  controls.enableZoom = false
  controls.enablePan = false
  controls.minAzimuthAngle = -0.58
  controls.maxAzimuthAngle = 0.58
  controls.minPolarAngle = 0.52
  controls.maxPolarAngle = 1.24
  controls.target.set(0.38, 0.78, -0.08)

  const hemi = new THREE.HemisphereLight(0xfff0d6, 0x2c1e16, 1.02)
  scene.add(hemi)

  const keySun = new THREE.DirectionalLight(0xffd89b, 3.15)
  keySun.position.set(5.8, 8.6, 5.6)
  keySun.castShadow = true
  keySun.shadow.mapSize.set(2048, 2048)
  const d = 5.2
  keySun.shadow.camera.left = -d
  keySun.shadow.camera.right = d
  keySun.shadow.camera.top = d
  keySun.shadow.camera.bottom = -d
  keySun.shadow.bias = -0.0004
  scene.add(keySun)

  const crimsonRim = new THREE.DirectionalLight(0xc84434, 0.95)
  crimsonRim.position.set(-6.4, 3.8, -4.5)
  scene.add(crimsonRim)

  const indigoFill = new THREE.PointLight(0x5278b8, 1.15, 14, 1.5)
  indigoFill.position.set(-3.8, 3.2, 3.2)
  scene.add(indigoFill)

  buildThreeBookWorld()
  loadPopUpMonumentGlb(currentModel.value.glbUrl, false)

  resizeObs = new ResizeObserver(() => handleResize())
  resizeObs.observe(stageWrapEl.value)
  window.addEventListener('pointermove', onPointerMove, { passive: true })
  animateBookWorld()
})

onBeforeUnmount(() => {
  window.removeEventListener('pointermove', onPointerMove)
  window.cancelAnimationFrame(rafId)
  resizeObs?.disconnect()
  controls?.dispose()
  composer?.dispose()
  for (const t of createdTextures) t.dispose()
  envRT?.dispose()
  pmrem?.dispose()
  renderer?.dispose()
})
</script>

<template>
  <div ref="stageWrapEl" class="webgl-book-theater">
    <!-- 全幅 100vw×100vh 真三维曲面折页书与破书升殿 WebGL 剧场 -->
    <div ref="canvasHostEl" class="book-webgl-canvas"></div>

    <!-- 左侧柔和暗角衬底（绝不遮挡右侧三维巨帙与高耸大殿） -->
    <div class="book-left-vignette" aria-hidden="true"></div>

    <!-- 顶部题匾与「宋元现存木构 28 座国宝双索引名录」开关 -->
    <header class="theater-top-bar">
      <div class="tt-left">
        <span class="cinnabar-seal">{{ currentSpread.pageNo }} · 立体古籍</span>
        <span class="tt-sub">滚轮轻拨即卷页翻朝 · 拖拽画布可环视破书大殿</span>
      </div>

      <div class="tt-right">
        <button
          type="button"
          class="canon-index-trigger"
          :class="{ active: showCanonIndexDrawer }"
          @click="showCanonIndexDrawer = !showCanonIndexDrawer"
        >
          <OrientalIcon name="scroll" :size="14" />
          <span>宋元及以前现存木构权威双索引（28座国宝）</span>
        </button>

        <button
          type="button"
          class="explode-trigger-btn"
          :class="{ active: bookXrayRoof }"
          @click="bookXrayRoof = !bookXrayRoof"
        >
          <OrientalIcon name="layers" :size="14" />
          <span>{{ bookXrayRoof ? '合拢殿顶' : '书上四层悬浮揭顶' }}</span>
        </button>
      </div>
    </header>

    <!-- 左翼精炼博物馆考据铭牌（与右侧 3D 曲面书遥相呼应） -->
    <aside class="floating-scholar-plaque lacquer-card corner-ornament">
      <div class="plaque-era-row">
        <span class="era-badge">{{ currentSpread.eraSpan }}</span>
        <span class="surviving-pill">{{ currentSpread.survivingStat }}</span>
      </div>

      <h2>{{ currentSpread.folioTitle }}</h2>
      <p class="plaque-headline">{{ currentSpread.headline }}</p>
      <p class="plaque-law">{{ currentSpread.academicLaw }}</p>

      <blockquote class="plaque-quote">
        <p>{{ currentSpread.canonQuote }}</p>
        <cite>—— {{ currentSpread.canonCite }}</cite>
      </blockquote>

      <!-- 梁思成 / 陈明达木构比例标尺 -->
      <div class="plaque-metrics">
        <div class="pm-cell">
          <span>斗拱/柱高</span>
          <strong>{{ currentSpread.dougongRatioPct }}%</strong>
        </div>
        <div class="pm-cell">
          <span>真结构出檐</span>
          <strong>{{ currentSpread.overhangMeters }}m</strong>
        </div>
        <div class="pm-cell">
          <span>屋面举折率</span>
          <strong>{{ currentSpread.pitchPct }}%</strong>
        </div>
      </div>

      <!-- 本卷立体烫样切换（含 782 南禅寺 / 857 佛光寺 / 五代华林寺 / 1052 摩尼殿 / 1056 应县木塔 / 984 独乐寺 / 1262 永乐宫等！） -->
      <div class="model-switch-block">
        <span class="ms-label">当前破书立起国宝（点击秒换三维原构）：</span>
        <div class="ms-pills">
          <button
            v-for="m in currentSpread.models"
            :key="m.code"
            type="button"
            class="ms-pill"
            :class="{ active: currentModel.code === m.code }"
            @click="selectModelOption(currentSpread.id, m.code)"
          >
            {{ m.shortName }}
          </button>
        </div>
        <div class="ms-active-detail">
          <strong>{{ currentModel.fullName }}</strong>
          <small>{{ currentModel.roofSpec }} · {{ currentModel.dougongSpec }}</small>
        </div>
      </div>

      <div class="plaque-cta-row">
        <button
          type="button"
          class="btn-cinnabar"
          @click="router.push({ path: '/chronicle', query: { code: currentModel.code } })"
        >
          <span>进入千秋筑脉全屏考据</span>
          <OrientalIcon name="arrow-right" :size="13" />
        </button>
        <button type="button" class="btn-ghost" @click="router.push('/deconstruct')">
          <OrientalIcon name="mortise" :size="13" />
          <span>拆解五层斗拱榫卯</span>
        </button>
      </div>
    </aside>

    <!-- 右上角正在加载轻提示 -->
    <div v-if="loadingModel" class="book-loading-pill">正在自书脊展开三维国宝木构…</div>

    <!-- ══ 弹出抽屉：《中国现存宋元及以前木构古建筑权威双索引（时序 + 分省地理）》 ══ -->
    <transition name="drawer-slide">
      <aside v-if="showCanonIndexDrawer" class="canon-index-drawer lacquer-card" data-inner-scroll>
        <div class="cid-head">
          <div>
            <span class="brass-kicker">潘谷西《中国建筑史》· 文物局国保定级 · 东南大学普查标准名录</span>
            <h3>中国现存宋元及以前原构木建筑双索引</h3>
          </div>
          <button type="button" class="cid-close" @click="showCanonIndexDrawer = false">收起 ✕</button>
        </div>

        <div class="cid-tabs">
          <button
            type="button"
            :class="{ active: indexTab === 'ERA' }"
            @click="indexTab = 'ERA'"
          >
            第一部分 · 时序年代权威索引（唐→元）
          </button>
          <button
            type="button"
            :class="{ active: indexTab === 'PROVINCE' }"
            @click="indexTab = 'PROVINCE'"
          >
            第二部分 · 分省地理区位索引（北方核心·南方孤点）
          </button>
        </div>

        <!-- 时序索引 -->
        <div v-if="indexTab === 'ERA'" class="cid-scroll-body" data-inner-scroll>
          <div v-for="(sp, sIdx) in spreads" :key="sp.id" class="cid-group">
            <div class="cid-group-title">
              <strong>{{ sp.pageNo }} · {{ sp.folioTitle }}</strong>
              <span>{{ sp.survivingStat }}</span>
            </div>
            <div class="cid-entries">
              <div
                v-for="ent in sp.catalogEntries"
                :key="ent.name"
                class="cid-entry"
                :class="{ clickable: Boolean(ent.glbUrl) }"
                @click="jumpFromIndexEntry(sIdx, ent.glbUrl)"
              >
                <div class="ce-top">
                  <strong>{{ ent.name }}</strong>
                  <span class="ce-year">{{ ent.location }} · {{ ent.yearLabel }}</span>
                  <span v-if="ent.glbUrl" class="ce-3d-tag">点击破书展立 3D ↗</span>
                </div>
                <p>{{ ent.highlight }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- 分省地理索引 -->
        <div v-else class="cid-scroll-body" data-inner-scroll>
          <p class="geo-macro-note">
            地理总览：全国唐、五代、宋、辽、金高阶原构木建筑高度集中于华北（<strong>山西独占早期原构 70%+</strong>，冀津辽拱卫），闽、浙、粤各存珍稀孤例；元代木构山西占全国 80% 以上，与江西永修样式雷及赣鄱风土共同构成完整华夏木作版图。
          </p>
          <div v-for="prov in PROVINCE_TIMBER_CLUSTERS" :key="prov.province" class="cid-prov-card">
            <div class="cp-head">
              <strong>{{ prov.province }}</strong>
              <span class="cp-badge" :class="{ north: prov.isCoreNorth }">{{ prov.badge }}</span>
            </div>
            <small class="cp-note">{{ prov.shareNote }}</small>
            <ul class="cp-list">
              <li v-for="row in prov.erasSummary" :key="row.era">
                <b>{{ row.era }}：</b>{{ row.buildings }}
              </li>
            </ul>
          </div>

          <div class="cid-refs">
            <span class="brass-kicker">权威文献与普查出处</span>
            <span v-for="refTxt in AUTHORITATIVE_REFERENCES" :key="refTxt" class="ref-line">
              · {{ refTxt }}
            </span>
          </div>
        </div>
      </aside>
    </transition>

    <!-- 底部六纪宋锦书签轨与翻页步进器 -->
    <footer class="theater-bottom-bookmarks">
      <button
        type="button"
        class="bm-arrow"
        :disabled="clampedPage === 0"
        @click="emit('select-page', clampedPage - 1)"
      >
        ‹ 上一卷
      </button>

      <div class="bm-ribbon-track">
        <button
          v-for="(sp, idx) in spreads"
          :key="sp.id"
          type="button"
          class="bm-ribbon"
          :class="{ active: clampedPage === idx }"
          @click="emit('select-page', idx)"
        >
          <ClassicalOrnament v-if="clampedPage === idx" type="endless-knot" :size="14" />
          <span>{{ sp.bookmarkLabel }}</span>
        </button>
      </div>

      <button
        type="button"
        class="bm-arrow"
        :disabled="clampedPage === spreads.length - 1"
        @click="emit('select-page', clampedPage + 1)"
      >
        下一卷 ›
      </button>
    </footer>
  </div>
</template>

<style scoped>
.webgl-book-theater {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background:
    radial-gradient(ellipse at 62% 44%, rgba(118, 34, 28, 0.24) 0%, transparent 56%),
    radial-gradient(ellipse at 60% 72%, rgba(197, 155, 77, 0.14) 0%, transparent 50%),
    #130e0b;
}

.book-webgl-canvas {
  position: absolute;
  inset: 0;
  z-index: 1;
  cursor: grab;
}
.book-webgl-canvas:active {
  cursor: grabbing;
}

.book-left-vignette {
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
  background: linear-gradient(
    90deg,
    rgba(17, 12, 9, 0.92) 0%,
    rgba(17, 12, 9, 0.72) 26%,
    rgba(17, 12, 9, 0) 48%
  );
}

.theater-top-bar {
  position: absolute;
  top: calc(var(--header-height) + 12px);
  left: 36px;
  right: 104px;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  pointer-events: none;
}
.tt-left,
.tt-right {
  display: flex;
  align-items: center;
  gap: 10px;
  pointer-events: auto;
}
.tt-sub {
  font-family: var(--font-serif);
  font-size: 12px;
  color: #cbbba1;
  letter-spacing: 0.08em;
}

.canon-index-trigger,
.explode-trigger-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 14px;
  border-radius: 3px;
  border: 1px solid rgba(230, 203, 142, 0.48);
  background: rgba(24, 17, 13, 0.86);
  backdrop-filter: blur(12px);
  color: #f3e4c3;
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.22s ease;
}
.canon-index-trigger:hover,
.canon-index-trigger.active {
  background: #1c2c42;
  border-color: #e6cb8e;
  color: #fff6e5;
}
.explode-trigger-btn:hover,
.explode-trigger-btn.active {
  background: linear-gradient(180deg, #982621 0%, #681714 100%);
  border-color: #f5deb0;
  color: #fff8ec;
}

/* ── 左翼悬浮博物馆考据铭牌 ── */
.floating-scholar-plaque {
  position: absolute;
  left: 36px;
  top: calc(var(--header-height) + 60px);
  bottom: 68px;
  width: min(415px, 34vw);
  z-index: 8;
  padding: 18px 20px;
  border-top: 3px solid var(--cinnabar-bright);
  background: rgba(24, 18, 14, 0.86);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 8px;
  overflow-y: auto;
}

.plaque-era-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.era-badge {
  padding: 2px 8px;
  border-radius: 2px;
  background: rgba(197, 155, 77, 0.18);
  border: 1px solid rgba(197, 155, 77, 0.42);
  color: #ebd098;
  font-family: var(--font-serif);
  font-size: 11px;
}
.surviving-pill {
  font-size: 11px;
  color: #9ec4ba;
}

.floating-scholar-plaque h2 {
  font-family: var(--font-serif);
  font-size: clamp(22px, 2vw, 27px);
  color: #faf0df;
  letter-spacing: 0.08em;
}
.plaque-headline {
  font-family: var(--font-serif);
  font-size: 14px;
  color: #e6cb8e;
  letter-spacing: 0.06em;
}
.plaque-law {
  font-size: 12.2px;
  line-height: 1.62;
  color: #d6c8b2;
}

.plaque-quote {
  padding: 7px 11px;
  border-left: 3px solid #b83730;
  background: rgba(197, 155, 77, 0.07);
}
.plaque-quote p {
  font-family: var(--font-serif);
  font-size: 12px;
  color: #f2e6d0;
  line-height: 1.48;
}
.plaque-quote cite {
  display: block;
  margin-top: 2px;
  font-style: normal;
  font-size: 10.5px;
  color: #a8967d;
}

.plaque-metrics {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.pm-cell {
  padding: 6px 8px;
  border-radius: 3px;
  background: rgba(14, 10, 8, 0.58);
  border: 1px solid rgba(197, 155, 77, 0.22);
  text-align: center;
}
.pm-cell span {
  display: block;
  font-size: 10px;
  color: #a89880;
}
.pm-cell strong {
  display: block;
  margin-top: 2px;
  font-family: var(--font-serif);
  font-size: 15px;
  color: #f0d59c;
}

.model-switch-block {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.ms-label {
  font-size: 11px;
  color: #b8a78e;
}
.ms-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.ms-pill {
  padding: 5px 10px;
  border-radius: 3px;
  border: 1px solid rgba(197, 155, 77, 0.34);
  background: rgba(16, 12, 10, 0.72);
  color: #dfd2bc;
  font-family: var(--font-serif);
  font-size: 11.5px;
  cursor: pointer;
  transition: all 0.18s ease;
}
.ms-pill:hover {
  border-color: #e6cb8e;
}
.ms-pill.active {
  background: linear-gradient(180deg, #982621 0%, #681714 100%);
  border-color: #f0d59c;
  color: #fff6e6;
  font-weight: 700;
}
.ms-active-detail {
  padding: 6px 9px;
  border-radius: 3px;
  background: rgba(28, 44, 66, 0.36);
  border: 1px solid rgba(197, 155, 77, 0.22);
}
.ms-active-detail strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 12px;
  color: #f7ecda;
}
.ms-active-detail small {
  display: block;
  margin-top: 2px;
  font-size: 10.5px;
  color: #b8c6d8;
}

.plaque-cta-row {
  display: flex;
  gap: 8px;
}
.plaque-cta-row button {
  flex: 1;
  padding: 7px 10px;
  font-size: 12px;
}

.book-loading-pill {
  position: absolute;
  right: 64px;
  top: calc(var(--header-height) + 62px);
  z-index: 10;
  padding: 6px 14px;
  border-radius: 3px;
  background: rgba(24, 17, 13, 0.88);
  border: 1px solid rgba(230, 203, 142, 0.45);
  color: #f0d59c;
  font-family: var(--font-serif);
  font-size: 12px;
  pointer-events: none;
}

/* ── 宋元现存木构 28 座国宝双索引抽屉 ── */
.canon-index-drawer {
  position: absolute;
  right: 104px;
  top: calc(var(--header-height) + 58px);
  bottom: 68px;
  width: min(540px, 46vw);
  z-index: 25;
  padding: 16px 18px;
  border-top: 3px solid #c59b4d;
  background: rgba(20, 28, 40, 0.96);
  color: #f2e8d5;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.cid-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}
.cid-head h3 {
  font-family: var(--font-serif);
  font-size: 17px;
  color: #faf0de;
  margin-top: 2px;
}
.cid-close {
  padding: 4px 10px;
  border-radius: 3px;
  border: 1px solid rgba(230, 203, 142, 0.35);
  background: rgba(0, 0, 0, 0.3);
  color: #ebd29d;
  font-size: 12px;
  cursor: pointer;
}
.cid-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}
.cid-tabs button {
  padding: 7px 10px;
  border-radius: 3px;
  border: 1px solid rgba(230, 203, 142, 0.25);
  background: rgba(12, 18, 28, 0.65);
  color: #b8c4d4;
  font-family: var(--font-serif);
  font-size: 11.5px;
  cursor: pointer;
}
.cid-tabs button.active {
  background: #8b221d;
  border-color: #e6cb8e;
  color: #fff6e6;
  font-weight: 700;
}
.cid-scroll-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-right: 4px;
}
.cid-group-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 4px;
  border-bottom: 1px solid rgba(230, 203, 142, 0.24);
  margin-bottom: 6px;
}
.cid-group-title strong {
  font-family: var(--font-serif);
  font-size: 13.5px;
  color: #f0d59c;
}
.cid-group-title span {
  font-size: 10.5px;
  color: #9ec4ba;
}
.cid-entries {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.cid-entry {
  padding: 7px 10px;
  border-radius: 3px;
  background: rgba(11, 17, 26, 0.68);
  border: 1px solid rgba(230, 203, 142, 0.16);
}
.cid-entry.clickable {
  cursor: pointer;
  border-color: rgba(230, 203, 142, 0.36);
}
.cid-entry.clickable:hover {
  background: rgba(139, 34, 29, 0.36);
  border-color: #f0d59c;
}
.ce-top {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.ce-top strong {
  font-family: var(--font-serif);
  font-size: 12.8px;
  color: #faf0df;
}
.ce-year {
  font-size: 11px;
  color: #cbbba1;
}
.ce-3d-tag {
  margin-left: auto;
  padding: 1px 6px;
  border-radius: 2px;
  background: #8b221d;
  color: #fff4e2;
  font-size: 10px;
}
.cid-entry p {
  font-size: 11.2px;
  color: #b8c4d4;
  margin-top: 3px;
  line-height: 1.45;
}

.geo-macro-note {
  font-size: 12px;
  line-height: 1.6;
  color: #d4deec;
  padding: 8px 10px;
  background: rgba(139, 34, 29, 0.24);
  border-left: 3px solid #e6cb8e;
}
.cid-prov-card {
  padding: 9px 11px;
  border-radius: 3px;
  background: rgba(11, 17, 26, 0.72);
  border: 1px solid rgba(230, 203, 142, 0.22);
}
.cp-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.cp-head strong {
  font-family: var(--font-serif);
  font-size: 14px;
  color: #f6e7c6;
}
.cp-badge {
  padding: 1px 7px;
  border-radius: 2px;
  background: rgba(118, 161, 150, 0.25);
  color: #9ed0c4;
  font-size: 10.5px;
}
.cp-badge.north {
  background: rgba(152, 38, 33, 0.45);
  color: #ffd8cf;
}
.cp-note {
  display: block;
  font-size: 11px;
  color: #a8b6c8;
  margin: 3px 0 5px;
}
.cp-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 3px;
  font-size: 11.5px;
  color: #dce4ef;
}
.cp-list b {
  color: #ebd098;
}
.cid-refs {
  padding-top: 6px;
  border-top: 1px solid rgba(230, 203, 142, 0.2);
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ref-line {
  font-size: 11px;
  color: #aebbc9;
}

.drawer-slide-enter-active,
.drawer-slide-leave-active {
  transition: opacity 0.24s ease, transform 0.24s ease;
}
.drawer-slide-enter-from,
.drawer-slide-leave-to {
  opacity: 0;
  transform: translateX(22px);
}

/* ── 底部六纪宋锦书签轨 ── */
.theater-bottom-bookmarks {
  position: absolute;
  left: 36px;
  right: 104px;
  bottom: 14px;
  z-index: 10;
  display: flex;
  align-items: center;
  gap: 10px;
}
.bm-arrow {
  padding: 7px 14px;
  border-radius: 3px;
  border: 1px solid rgba(197, 155, 77, 0.42);
  background: rgba(24, 17, 13, 0.88);
  color: #ebd098;
  font-family: var(--font-serif);
  font-size: 12px;
  cursor: pointer;
}
.bm-arrow:disabled {
  opacity: 0.35;
  cursor: not-allowed;
}
.bm-ribbon-track {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 8px;
}
.bm-ribbon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 7px 8px;
  border-radius: 3px;
  border: 1px solid rgba(197, 155, 77, 0.28);
  background: rgba(22, 16, 13, 0.84);
  backdrop-filter: blur(8px);
  color: #bfb097;
  font-family: var(--font-serif);
  font-size: 12px;
  letter-spacing: 0.06em;
  cursor: pointer;
  transition: all 0.2s ease;
}
.bm-ribbon:hover {
  border-color: #e6cb8e;
  color: #f7ecda;
}
.bm-ribbon.active {
  background: linear-gradient(180deg, #982621 0%, #5e1512 100%);
  border-color: #f0d59c;
  color: #fff6e6;
  font-weight: 700;
  box-shadow: 0 6px 20px rgba(152, 38, 33, 0.5);
}

@media (max-width: 1020px) {
  .floating-scholar-plaque {
    width: calc(100% - 32px);
    left: 16px;
    top: auto;
    bottom: 64px;
    max-height: 44vh;
  }
  .canon-index-drawer {
    left: 16px;
    right: 16px;
    width: auto;
  }
  .bm-ribbon-track {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>
