<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { CSS2DRenderer, CSS2DObject } from 'three/examples/jsm/renderers/CSS2DRenderer.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import {
  DECONSTRUCT_SUBJECTS,
  type DeconstructPartMeta,
  type DeconstructSubjectMeta,
} from '@/constants/orientalTheme'
import type { ArtifactDto } from '@/types/api'
import { loadGlbClone } from '@/three/modelRegistry'
import { apiClient } from '@/api/client'
import { useAuthStore } from '@/stores/useAuthStore'
import { useStudioStore } from '@/stores/useStudioStore'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import { orientalAudio } from '@/utils/orientalAudio'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const studioStore = useStudioStore()

const canvasWrap = ref<HTMLElement | null>(null)
const labelWrap = ref<HTMLElement | null>(null)

const activeGroup = ref<'ARCH_SECTION' | 'MORTISE_FURNITURE'>('ARCH_SECTION')
const activeSubjectCode = ref<string>('arch_ganpai_skywell')
const apiArtifactsMap = ref<Map<string, ArtifactDto>>(new Map())

// Tribute to Jiangxi Yongxiu "样式雷" (Yangshi Lei) 3D Tangyang Blueprint Mode & Modular Ruler!
const yangshiLeiMode = ref<boolean>(false)
const modularSystemMode = ref<'SONG_CAIFEN' | 'QING_DOUKOU'>('SONG_CAIFEN')
const songCaiGrade = ref<number>(1) // 1..8 等材
const qingDoukouRank = ref<number>(1) // 1..11 等斗口

const SONG_CAI_GRADES: { grade: number; label: string; fenMm: number; caiHighMm: number }[] = [
  { grade: 1, label: '一等材（殿堂九至十一间 · 9×6寸）', fenMm: 18.72, caiHighMm: 280.8 },
  { grade: 2, label: '二等材（殿堂五至七间 · 8.25×5.5寸）', fenMm: 17.16, caiHighMm: 257.4 },
  { grade: 3, label: '三等材（殿堂三至五间 · 7.5×5寸）', fenMm: 15.6, caiHighMm: 234.0 },
  { grade: 4, label: '四等材（厅堂三间 · 7.2×4.8寸）', fenMm: 14.98, caiHighMm: 224.6 },
  { grade: 5, label: '五等材（小殿亭榭 · 6.6×4.4寸）', fenMm: 13.73, caiHighMm: 205.9 },
  { grade: 6, label: '六等材（亭轩廊屋 · 6×4寸）', fenMm: 12.48, caiHighMm: 187.2 },
  { grade: 7, label: '七等材（小亭藻井 · 5.25×3.5寸）', fenMm: 10.92, caiHighMm: 163.8 },
  { grade: 8, label: '八等材（殿内小木龛帐 · 4.5×3寸）', fenMm: 9.36, caiHighMm: 140.4 },
]

const QING_DOUKOU_RANKS: { rank: number; label: string; doukouMm: number }[] = [
  { rank: 1, label: '头等斗口（6寸 · 最高皇城规制）', doukouMm: 192.0 },
  { rank: 3, label: '三等斗口（5寸 · 大式殿宇）', doukouMm: 160.0 },
  { rank: 5, label: '五等斗口（4寸 · 城楼垂花门）', doukouMm: 128.0 },
  { rank: 7, label: '七等斗口（3寸 · 园林亭轩）', doukouMm: 96.0 },
  { rank: 9, label: '九等斗口（2寸 · 游廊什锦窗）', doukouMm: 64.0 },
  { rank: 11, label: '十一等斗口（1寸 · 内檐装修）', doukouMm: 32.0 },
]

const explodePercent = ref<number>(78)
const selectedNodeName = ref<string | null>(null)
const speakingTts = ref<boolean>(false)
const liveSubtitle = ref<string>('')
const modelLoadingError = ref<string>('')

// Challenge ("巧匠试炼 · 榫卯拼装闯关") state
const challengeActive = ref<boolean>(false)
const nextOrderStep = ref<number>(1)
const assembledNodes = ref<Set<string>>(new Set())
const challengeFeedback = ref<{ type: 'info' | 'warn' | 'win'; text: string } | null>(null)
const justUnlockedSeal = ref<boolean>(false)

const archSpecimens = computed(() =>
  DECONSTRUCT_SUBJECTS.filter((s) => s.groupType === 'ARCH_SECTION'),
)

const furnitureSpecimens = computed(() =>
  DECONSTRUCT_SUBJECTS.filter((s) => s.groupType === 'MORTISE_FURNITURE'),
)

const visibleSpecimens = computed(() =>
  activeGroup.value === 'ARCH_SECTION' ? archSpecimens.value : furnitureSpecimens.value,
)

// Dynamically merge API artifact.mortiseParts with complete fallback DECONSTRUCT_SUBJECTS metadata!
const currentSubject = computed<DeconstructSubjectMeta>(() => {
  const fallback =
    DECONSTRUCT_SUBJECTS.find((s) => s.code === activeSubjectCode.value) || DECONSTRUCT_SUBJECTS[0]
  const apiArt = apiArtifactsMap.value.get(fallback.artifactCode)
  if (!apiArt) return fallback

  const mergedParts: DeconstructPartMeta[] =
    apiArt.mortiseParts && apiArt.mortiseParts.length > 0
      ? apiArt.mortiseParts
          .map((mp, idx) => {
            const fbPart = fallback.parts.find((fp) => fp.nodeName === mp.id)
            const order = typeof mp.order === 'number' ? mp.order : fbPart?.order ?? idx + 1
            return {
              nodeName: mp.id,
              order,
              shortTag: fbPart?.shortTag || `${idx + 1}. ${mp.name.slice(0, 10)}`,
              badge: mp.badge || fbPart?.badge || `工序第 ${order} 步`,
              title: mp.name || fbPart?.title || mp.id,
              desc: mp.desc || fbPart?.desc || apiArt.craftDetail,
              tts: mp.tts || fbPart?.tts || `我是${mp.name}，${mp.desc || apiArt.summary}`,
              delta: mp.delta || fbPart?.delta || [0, (idx - 2) * 0.2, 0],
              labelOffset: mp.labelOffset || fbPart?.labelOffset,
              hintOnWrongOrder:
                fbPart?.hintOnWrongOrder || `请依营造次序先归位第 ${order} 步构件「${mp.name}」！`,
            }
          })
          .sort((a, b) => a.order - b.order)
      : fallback.parts

  return {
    ...fallback,
    name: apiArt.name || fallback.name,
    glbUrl: apiArt.glbUrl || fallback.glbUrl,
    bbox: apiArt.bbox?.length === 3 ? apiArt.bbox : fallback.bbox,
    overviewDesc: apiArt.craftDetail || fallback.overviewDesc,
    parts: mergedParts,
  }
})

const sortedParts = computed(() =>
  [...currentSubject.value.parts].sort((a, b) => a.order - b.order),
)

const selectedPartMeta = computed<DeconstructPartMeta | null>(() => {
  if (!selectedNodeName.value) return null
  return currentSubject.value.parts.find((p) => p.nodeName === selectedNodeName.value) || null
})

const isSubjectUnlocked = computed(() =>
  authStore.isCodeUnlocked(currentSubject.value.artifactCode, false),
)

const modularReadout = computed(() => {
  const [w, h, d] = currentSubject.value.bbox
  if (modularSystemMode.value === 'SONG_CAIFEN') {
    const g = SONG_CAI_GRADES.find((x) => x.grade === songCaiGrade.value) || SONG_CAI_GRADES[0]
    const wFen = Math.round((w * 1000) / g.fenMm)
    const hFen = Math.round((h * 1000) / g.fenMm)
    const hCai = ((h * 1000) / g.caiHighMm).toFixed(1)
    return {
      unitTitle: `1 分° ≈ ${g.fenMm.toFixed(1)}mm · 单材高 ${g.caiHighMm.toFixed(0)}mm`,
      spanFormula: `面阔 ${wFen} 分° × 通高 ${hFen} 分°（约合 ${hCai} 材高）`,
      tangyangScale: `样式雷百一烫样尺幅：${(w * 10).toFixed(1)}cm × ${(h * 10).toFixed(1)}cm × ${(d * 10).toFixed(1)}cm`,
    }
  } else {
    const q = QING_DOUKOU_RANKS.find((x) => x.rank === qingDoukouRank.value) || QING_DOUKOU_RANKS[2]
    const wDk = ((w * 1000) / q.doukouMm).toFixed(1)
    const hDk = ((h * 1000) / q.doukouMm).toFixed(1)
    return {
      unitTitle: `1 斗口 = ${q.doukouMm.toFixed(0)}mm（清营造尺 1尺=320mm）`,
      spanFormula: `面阔 ${wDk} 斗口 × 通高 ${hDk} 斗口`,
      tangyangScale: `样式雷百一烫样尺幅：${(w * 10).toFixed(1)}cm × ${(h * 10).toFixed(1)}cm × ${(d * 10).toFixed(1)}cm`,
    }
  }
})

function applyYangshiLeiMaterialStyle() {
  for (const rt of partRuntimes.values()) {
    for (const m of rt.meshes) {
      const mats = Array.isArray(m.material) ? m.material : [m.material]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std) continue
        if (!m.userData.origColor && std.color) {
          m.userData.origColor = std.color.getHex()
          m.userData.origRoughness = std.roughness
        }
        std.wireframe = yangshiLeiMode.value
        if (yangshiLeiMode.value) {
          std.color.setHex(0xe8cfa0)
          std.roughness = 0.55
        } else if (typeof m.userData.origColor === 'number') {
          std.color.setHex(m.userData.origColor)
          std.roughness = m.userData.origRoughness ?? 0.42
        }
      }
    }
  }
}

function toggleYangshiLeiMode() {
  yangshiLeiMode.value = !yangshiLeiMode.value
  applyYangshiLeiMaterialStyle()
  selectPartHighlight(selectedNodeName.value)
}

// Three.js Runtime
let renderer: THREE.WebGLRenderer | null = null
let labelRenderer: CSS2DRenderer | null = null
let scene: THREE.Scene | null = null
let camera: THREE.PerspectiveCamera | null = null
let controls: OrbitControls | null = null
let plinthRoot: THREE.Group | null = null
let pmrem: THREE.PMREMGenerator | null = null
let roomEnvTex: THREE.Texture | null = null
let resizeObserver: ResizeObserver | null = null
let rafId = 0
let disposed = false

const subjectGroup = new THREE.Group()
let currentModelRoot: THREE.Group | null = null
let currentLiftOnExplode = 0.24
let smoothExplode = 0.78

interface PartRuntime {
  meta: DeconstructPartMeta
  obj: THREE.Object3D
  restPos: THREE.Vector3
  currentOffset: THREE.Vector3
  targetOffset: THREE.Vector3
  meshes: THREE.Mesh[]
  pinEl: HTMLButtonElement
  labelObj: CSS2DObject
}

const partRuntimes = new Map<string, PartRuntime>()
let camFly: {
  sPos: THREE.Vector3
  ePos: THREE.Vector3
  sTgt: THREE.Vector3
  eTgt: THREE.Vector3
  t: number
} | null = null

function clearPins() {
  for (const rt of partRuntimes.values()) {
    rt.obj.remove(rt.labelObj)
    rt.pinEl.remove()
  }
  partRuntimes.clear()
}

// Auto-frame camera distance & plinth scale based on specimen bbox (from 0.56m Luban Lock to 2.80m Huizhou Skywell!)
function autoFrameByBbox(bbox: [number, number, number]) {
  const [w, h, d] = bbox
  const maxDim = Math.max(w, h, d, 0.5)
  const horizRadius = Math.max(w, d) * 0.5

  // Scale sundial plinth proportionally to specimen footprint
  if (plinthRoot) {
    const pScale = THREE.MathUtils.clamp((horizRadius + 0.35) / 2.65, 0.24, 0.92)
    plinthRoot.scale.set(pScale, Math.max(0.45, pScale), pScale)
  }

  // Compute lift height when exploding so downward base parts stay cleanly above plinth
  currentLiftOnExplode = THREE.MathUtils.clamp(maxDim * 0.14, 0.12, 0.38)

  const targetY = h * 0.48 + currentLiftOnExplode * 0.45
  const dist = Math.max(1.28, maxDim * 1.38)

  if (camera && controls) {
    controls.minDistance = Math.max(0.65, maxDim * 0.55)
    controls.maxDistance = Math.max(6.0, maxDim * 4.5)
    camFly = {
      sPos: camera.position.clone(),
      ePos: new THREE.Vector3(dist * 0.86, targetY + dist * 0.46, dist * 1.02),
      sTgt: controls.target.clone(),
      eTgt: new THREE.Vector3(0, targetY, 0),
      t: 0,
    }
  }
}

async function loadSubjectModel(sub: DeconstructSubjectMeta) {
  if (!scene) return
  clearPins()
  modelLoadingError.value = ''
  while (subjectGroup.children.length > 0) {
    subjectGroup.remove(subjectGroup.children[0])
  }

  challengeActive.value = false
  justUnlockedSeal.value = false
  challengeFeedback.value = null
  assembledNodes.value = new Set()

  autoFrameByBbox(sub.bbox)

  try {
    const model = await loadGlbClone(sub.glbUrl, true)
    if (disposed || sub.code !== activeSubjectCode.value) return
    currentModelRoot = model
    subjectGroup.add(model)

    sub.parts.forEach((partMeta, idx) => {
      const partObj = model.getObjectByName(partMeta.nodeName)
      if (!partObj) return

      const meshes: THREE.Mesh[] = []
      partObj.traverse((ch) => {
        const m = ch as THREE.Mesh
        if (m.isMesh) {
          m.material = Array.isArray(m.material)
            ? m.material.map((mt) => mt.clone())
            : m.material.clone()
          meshes.push(m)
        }
      })

      const pinEl = document.createElement('button')
      pinEl.type = 'button'
      pinEl.className = 'mortise-pin'
      pinEl.textContent = partMeta.shortTag
      pinEl.addEventListener('click', (ev) => {
        ev.stopPropagation()
        handlePartInteraction(partMeta.nodeName)
      })

      const labelObj = new CSS2DObject(pinEl)
      if (partMeta.labelOffset) {
        labelObj.position.set(...partMeta.labelOffset)
      } else {
        // Compute accurate local Box3 anchor alternating left/right so callout pins never overlap!
        const box = new THREE.Box3().setFromObject(partObj)
        const c = new THREE.Vector3()
        const sz = new THREE.Vector3()
        box.getCenter(c)
        box.getSize(sz)
        partObj.worldToLocal(c)
        const sideSign = idx % 2 === 0 ? 1 : -1
        labelObj.position.set(
          c.x + sideSign * (sz.x * 0.44 + 0.08),
          c.y + sz.y * 0.12,
          c.z + sz.z * 0.18,
        )
      }
      partObj.add(labelObj)

      partRuntimes.set(partMeta.nodeName, {
        meta: partMeta,
        obj: partObj,
        restPos: partObj.position.clone(),
        currentOffset: new THREE.Vector3(),
        targetOffset: new THREE.Vector3(),
        meshes,
        pinEl,
        labelObj,
      })
    })

    explodePercent.value = 78
    updatePartTargets()
    applyYangshiLeiMaterialStyle()
    selectPartHighlight(sortedParts.value[0]?.nodeName || null)
  } catch {
    modelLoadingError.value = `标本模型（${sub.glbUrl}）正在生成或加载中，请稍候点击重试。`
  }
}

function updatePartTargets() {
  const p = explodePercent.value / 100
  const maxSpan = Math.max(...currentSubject.value.bbox, 0.6)
  const chalSpread = Math.min(0.28, maxSpan * 0.14)

  for (const [nodeName, rt] of partRuntimes.entries()) {
    if (challengeActive.value) {
      if (assembledNodes.value.has(nodeName)) {
        rt.targetOffset.set(0, 0, 0)
        rt.pinEl.classList.add('assembled')
        rt.pinEl.textContent = `✓ 已归位 · ${rt.meta.shortTag}`
      } else {
        const side = rt.meta.order % 2 === 0 ? chalSpread : -chalSpread
        rt.targetOffset.set(
          rt.meta.delta[0] * 1.15 + side,
          rt.meta.delta[1] * 1.15 + chalSpread * 0.4,
          rt.meta.delta[2] * 1.15,
        )
        rt.pinEl.classList.remove('assembled')
        rt.pinEl.textContent = `待拼合 · ${rt.meta.title.slice(0, 8)}`
      }
      rt.labelObj.visible = true
    } else {
      rt.targetOffset.set(
        rt.meta.delta[0] * p,
        rt.meta.delta[1] * p,
        rt.meta.delta[2] * p,
      )
      rt.pinEl.classList.remove('assembled')
      rt.pinEl.textContent = rt.meta.shortTag
      rt.labelObj.visible = p > 0.14
    }
  }
}

function selectPartHighlight(nodeName: string | null) {
  selectedNodeName.value = nodeName
  for (const [name, rt] of partRuntimes.entries()) {
    const isSel = name === nodeName
    rt.pinEl.classList.toggle('selected', isSel)
    for (const m of rt.meshes) {
      const mats = Array.isArray(m.material) ? m.material : [m.material]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std || !std.emissive) continue
        if (isSel) {
          std.emissive.setHex(0x784212)
          std.emissiveIntensity = 0.65
        } else {
          std.emissive.setHex(0x000000)
          std.emissiveIntensity = 0.0
        }
      }
    }
  }
}

async function handlePartInteraction(nodeName: string) {
  selectPartHighlight(nodeName)

  if (!challengeActive.value) return

  const rt = partRuntimes.get(nodeName)
  if (!rt || assembledNodes.value.has(nodeName)) return

  if (rt.meta.order === nextOrderStep.value) {
    orientalAudio.playWoodMortiseSnap(rt.meta.order)
    assembledNodes.value.add(nodeName)
    nextOrderStep.value += 1
    updatePartTargets()

    const total = currentSubject.value.parts.length
    if (assembledNodes.value.size >= total) {
      challengeActive.value = false
      explodePercent.value = 0
      updatePartTargets()
      orientalAudio.playSealUnlockChord()
      justUnlockedSeal.value = true
      challengeFeedback.value = {
        type: 'win',
        text: `◆ 巧夺天工！${total} 道榫卯构件严丝合缝咬合成功，已盖下朱砂藏印解锁入库！`,
      }
      await apiClient.unlockArtifact(currentSubject.value.artifactCode)
      authStore.markCodeUnlocked(currentSubject.value.artifactCode)
    } else {
      challengeFeedback.value = {
        type: 'info',
        text: `✓ 「${rt.meta.shortTag}」归位严合！请继续点击第 ${nextOrderStep.value} 步构件（共 ${total} 步）。`,
      }
    }
  } else {
    const expected = currentSubject.value.parts.find((p) => p.order === nextOrderStep.value)
    challengeFeedback.value = {
      type: 'warn',
      text: expected?.hintOnWrongOrder || '请按自下而上的营造次序依次归位构件！',
    }
  }
}

function startCraftChallenge() {
  justUnlockedSeal.value = false
  challengeActive.value = true
  nextOrderStep.value = 1
  assembledNodes.value = new Set()
  explodePercent.value = 100
  updatePartTargets()
  const first = sortedParts.value[0]
  challengeFeedback.value = {
    type: 'info',
    text: `◆ 巧匠试炼开始：请依传统营造次序依次点击构件归位！提示第 1 步：${first?.title}`,
  }
}

function exitCraftChallenge() {
  challengeActive.value = false
  challengeFeedback.value = null
  explodePercent.value = 75
  updatePartTargets()
}

function toggleQuickExplode() {
  if (challengeActive.value) exitCraftChallenge()
  explodePercent.value = explodePercent.value > 30 ? 0 : 86
  updatePartTargets()
}

function speakFirstPersonTts() {
  const part = selectedPartMeta.value || sortedParts.value[0]
  if (!part) return
  liveSubtitle.value = `「${part.tts}」`
  speakingTts.value = true

  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel()
    const utter = new SpeechSynthesisUtterance(part.tts)
    utter.lang = 'zh-CN'
    utter.rate = 0.96
    utter.onend = () => {
      speakingTts.value = false
    }
    utter.onerror = () => {
      speakingTts.value = false
    }
    window.speechSynthesis.speak(utter)
  } else {
    setTimeout(() => {
      speakingTts.value = false
    }, 5000)
  }
}

function placeUnlockedInStudio() {
  if (currentSubject.value.groupType === 'MORTISE_FURNITURE') {
    studioStore.addItemToRoom(currentSubject.value.artifactCode)
  }
  router.push('/studio')
}

function selectCategoryGroup(grp: 'ARCH_SECTION' | 'MORTISE_FURNITURE') {
  activeGroup.value = grp
  const firstInGrp = DECONSTRUCT_SUBJECTS.find((s) => s.groupType === grp)
  if (firstInGrp) {
    switchSubject(firstInGrp.code)
  }
}

function switchSubject(code: string) {
  const found = DECONSTRUCT_SUBJECTS.find((s) => s.code === code)
  if (found) activeGroup.value = found.groupType
  activeSubjectCode.value = code
  loadSubjectModel(currentSubject.value)
}

watch(
  () => route.query.subject || route.query.code,
  (qSub) => {
    if (typeof qSub === 'string' && qSub.trim()) {
      const matched = DECONSTRUCT_SUBJECTS.find((s) => s.code === qSub || s.artifactCode === qSub)
      if (matched) {
        modelLoadingError.value = ''
        switchSubject(matched.code)
      } else {
        modelLoadingError.value = `未找到编号「${qSub}」对应的拆解烫样，已为您呈览默认江右标本。`
      }
    }
  },
)

onMounted(async () => {
  const qSub = route.query.subject || route.query.code
  if (typeof qSub === 'string' && qSub.trim()) {
    const matched = DECONSTRUCT_SUBJECTS.find((s) => s.code === qSub || s.artifactCode === qSub)
    if (matched) {
      modelLoadingError.value = ''
      activeGroup.value = matched.groupType
      activeSubjectCode.value = matched.code
    } else {
      modelLoadingError.value = `未找到编号「${qSub}」对应的拆解烫样，已为您呈览默认江右标本。`
    }
  }
  // Fetch live artifacts so dynamic mortiseParts from /api/artifacts override/enrich cleanly
  const allArts = await apiClient.getArtifacts()
  const map = new Map<string, ArtifactDto>()
  allArts.forEach((a) => map.set(a.code, a))
  apiArtifactsMap.value = map

  if (!canvasWrap.value || !labelWrap.value) return
  const w = Math.max(100, canvasWrap.value.clientWidth)
  const h = Math.max(100, canvasWrap.value.clientHeight)

  renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setSize(w, h)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.12
  canvasWrap.value.appendChild(renderer.domElement)

  labelRenderer = new CSS2DRenderer()
  labelRenderer.setSize(w, h)
  labelRenderer.domElement.style.position = 'absolute'
  labelRenderer.domElement.style.inset = '0'
  labelRenderer.domElement.style.pointerEvents = 'none'
  labelWrap.value.appendChild(labelRenderer.domElement)

  scene = new THREE.Scene()
  scene.background = new THREE.Color('#191411')
  scene.fog = new THREE.FogExp2('#191411', 0.022)

  pmrem = new THREE.PMREMGenerator(renderer)
  roomEnvTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
  scene.environment = roomEnvTex
  scene.environmentIntensity = 0.48

  camera = new THREE.PerspectiveCamera(35, w / h, 0.08, 65)
  camera.position.set(3.2, 2.4, 3.6)

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.06
  controls.target.set(0, 1.0, 0)
  controls.maxPolarAngle = Math.PI * 0.49

  const keyLight = new THREE.DirectionalLight(0xffe7c2, 3.6)
  keyLight.position.set(4.5, 6.8, 5.2)
  keyLight.castShadow = true
  keyLight.shadow.mapSize.set(2048, 2048)
  keyLight.shadow.bias = -0.0004
  scene.add(keyLight)

  const crimsonRim = new THREE.DirectionalLight(0xa8382c, 0.58)
  crimsonRim.position.set(-4.2, 2.6, -4.0)
  scene.add(crimsonRim)

  const hemi = new THREE.HemisphereLight(0xd4e4ff, 0x3b2c20, 0.65)
  scene.add(hemi)

  try {
    const plinth = await loadGlbClone('/models/plinth_24_solar_terms.glb', false)
    if (!disposed && scene) {
      plinthRoot = plinth
      plinth.position.y = -0.005
      scene.add(plinth)
    }
  } catch {
    // ignore
  }

  scene.add(subjectGroup)

  const raycaster = new THREE.Raycaster()
  const downPt = new THREE.Vector2()
  renderer.domElement.addEventListener('pointerdown', (e) => downPt.set(e.clientX, e.clientY))
  renderer.domElement.addEventListener('pointerup', (e) => {
    if (!renderer || !camera || Math.hypot(e.clientX - downPt.x, e.clientY - downPt.y) > 5) return
    const rect = renderer.domElement.getBoundingClientRect()
    const ndc = new THREE.Vector2(
      ((e.clientX - rect.left) / rect.width) * 2 - 1,
      -((e.clientY - rect.top) / rect.height) * 2 + 1,
    )
    raycaster.setFromCamera(ndc, camera)
    const hits = raycaster.intersectObjects(subjectGroup.children, true)
    for (const h of hits) {
      let cur: THREE.Object3D | null = h.object
      while (cur) {
        if (partRuntimes.has(cur.name)) {
          handlePartInteraction(cur.name)
          return
        }
        cur = cur.parent
      }
    }
  })

  resizeObserver = new ResizeObserver(() => {
    if (!canvasWrap.value || !renderer || !labelRenderer || !camera) return
    const nw = Math.max(100, canvasWrap.value.clientWidth)
    const nh = Math.max(100, canvasWrap.value.clientHeight)
    camera.aspect = nw / nh
    camera.updateProjectionMatrix()
    renderer.setSize(nw, nh)
    labelRenderer.setSize(nw, nh)
  })
  resizeObserver.observe(canvasWrap.value)

  await loadSubjectModel(currentSubject.value)

  const clock = new THREE.Clock()
  const loop = () => {
    if (disposed) return
    rafId = requestAnimationFrame(loop)
    const dt = Math.min(clock.getDelta(), 0.05)
    const smooth = 1 - Math.exp(-10 * dt)

    const targetExp = challengeActive.value ? 0.65 : explodePercent.value / 100
    smoothExplode = THREE.MathUtils.lerp(smoothExplode, targetExp, smooth)
    if (currentModelRoot) {
      currentModelRoot.position.y = 0.04 + smoothExplode * currentLiftOnExplode
    }

    for (const rt of partRuntimes.values()) {
      rt.currentOffset.lerp(rt.targetOffset, smooth)
      rt.obj.position.copy(rt.restPos).add(rt.currentOffset)
    }

    if (camFly && camera && controls) {
      camFly.t = Math.min(1, camFly.t + dt * 1.5)
      const ease = 1 - Math.pow(1 - camFly.t, 3)
      camera.position.lerpVectors(camFly.sPos, camFly.ePos, ease)
      controls.target.lerpVectors(camFly.sTgt, camFly.eTgt, ease)
      if (camFly.t >= 1) camFly = null
    }

    controls?.update()
    if (renderer && scene && camera) {
      renderer.render(scene, camera)
      labelRenderer?.render(scene, camera)
    }
  }
  loop()
})

onBeforeUnmount(() => {
  disposed = true
  cancelAnimationFrame(rafId)
  if ('speechSynthesis' in window) window.speechSynthesis.cancel()
  clearPins()
  resizeObserver?.disconnect()
  controls?.dispose()
  roomEnvTex?.dispose()
  pmrem?.dispose()
  renderer?.dispose()
})
</script>

<template>
  <main class="deconstruct-root">
    <!-- 3D Viewport + CSS2D Callout Layer -->
    <div ref="canvasWrap" class="dec-canvas"></div>
    <div ref="labelWrap" class="dec-labels"></div>

    <!-- Top 12-Specimen Museum Anatomy Gallery Selector -->
    <section class="gallery-dock lacquer-card">
      <div class="group-tabs">
        <button
          type="button"
          class="grp-btn"
          :class="{ active: activeGroup === 'ARCH_SECTION' }"
          @click="selectCategoryGroup('ARCH_SECTION')"
        >
          <OrientalIcon name="dougong" :size="14" />
          <span>古建大木与地域民居剖面（{{ archSpecimens.length }}套 · 江右双绝领衔）</span>
        </button>
        <button
          type="button"
          class="grp-btn"
          :class="{ active: activeGroup === 'MORTISE_FURNITURE' }"
          @click="selectCategoryGroup('MORTISE_FURNITURE')"
        >
          <OrientalIcon name="mortise" :size="14" />
          <span>传世家具与鲁班锁榫卯（{{ furnitureSpecimens.length }}套）</span>
        </button>
        <button
          type="button"
          class="grp-btn tangyang-btn"
          :class="{ active: yangshiLeiMode }"
          @click="toggleYangshiLeiMode"
        >
          <OrientalIcon name="layers" :size="14" />
          <span>{{ yangshiLeiMode ? '已启：永修样式雷烫样骨线' : '永修样式雷 · 烫样线框透视' }}</span>
        </button>
      </div>

      <div class="specimen-strip">
        <button
          v-for="sub in visibleSpecimens"
          :key="sub.code"
          type="button"
          class="spec-chip"
          :class="{ active: activeSubjectCode === sub.code }"
          @click="switchSubject(sub.code)"
        >
          <span class="spec-era">{{ sub.era }}</span>
          <strong>{{ sub.shortName }}</strong>
        </button>
      </div>
    </section>

    <div v-if="modelLoadingError" class="load-err lacquer-card">
      <span>{{ modelLoadingError }}</span>
      <button type="button" class="btn-ghost" @click="loadSubjectModel(currentSubject)">重试载入</button>
    </div>

    <!-- Left Panel: Explode Slider + Craft Challenge + Ordered Parts List -->
    <aside class="dec-side left-side">
      <div class="lacquer-card side-card corner-ornament">
        <div class="meta-top-row">
          <span class="brass-kicker">{{ currentSubject.era }} · {{ currentSubject.scaleBadge }}</span>
          <span class="bbox-tag">{{ currentSubject.bbox[0] }}×{{ currentSubject.bbox[1] }}×{{ currentSubject.bbox[2] }}m</span>
        </div>
        <h2>{{ currentSubject.name }}</h2>
        <p class="sub-lead">{{ currentSubject.overviewDesc }}</p>

        <!-- Explode Slider -->
        <div class="explode-box">
          <div class="exp-head">
            <span>榫卯爆炸拆解度：<strong>{{ explodePercent }}%</strong></span>
            <button type="button" class="btn-ghost" @click="toggleQuickExplode">
              {{ explodePercent > 30 ? '↺ 归位咬合' : '◆ 一键爆炸拆解' }}
            </button>
          </div>
          <input
            v-model.number="explodePercent"
            type="range"
            min="0"
            max="100"
            :disabled="challengeActive"
            @input="updatePartTargets"
          />
        </div>

        <!-- Craftsmanship Challenge Card -->
        <div class="challenge-card" :class="{ active: challengeActive }">
          <div class="chal-head">
            <div>
              <span class="cinnabar-seal">巧匠试炼</span>
              <strong>榫卯次序拼装闯关</strong>
            </div>
            <span v-if="isSubjectUnlocked" class="celadon-pill">✓ 已获朱砂印</span>
          </div>
          <p class="chal-desc">
            依传统匠师营造次序（工序 #1 → #{{ sortedParts.length }}）依次点击构件归位咬合，通关即可盖下朱砂藏印解锁！
          </p>
          <div class="chal-btns">
            <button
              v-if="!challengeActive"
              type="button"
              class="btn-cinnabar"
              style="width: 100%"
              @click="startCraftChallenge"
            >
              <OrientalIcon name="hammer" :size="14" />
              <span>开启巧匠拼装试炼（共 {{ sortedParts.length }} 步）</span>
            </button>
            <button v-else type="button" class="btn-ghost" style="width: 100%" @click="exitCraftChallenge">
              ✕ 退出试炼返回自由拆解
            </button>
          </div>

          <div v-if="challengeFeedback" class="chal-feedback" :class="challengeFeedback.type">
            {{ challengeFeedback.text }}
          </div>
        </div>

        <!-- Clickable Sub-parts Index -->
        <div class="parts-index">
          <div class="brass-kicker" style="margin-bottom: 5px">构件清单（按拼装工序排列）</div>
          <button
            v-for="pt in sortedParts"
            :key="pt.nodeName"
            type="button"
            class="part-row-btn"
            :class="{
              selected: selectedNodeName === pt.nodeName,
              done: assembledNodes.has(pt.nodeName),
            }"
            @click="handlePartInteraction(pt.nodeName)"
          >
            <span>{{ pt.shortTag }}</span>
            <small>工序 #{{ pt.order }}</small>
          </button>
        </div>
      </div>
    </aside>

    <!-- Right Panel: Selected Mortise Part Deep Mechanics + First-person TTS + Unlock Stamp -->
    <aside class="dec-side right-side">
      <div v-if="selectedPartMeta" class="lacquer-card side-card corner-ornament">
        <span class="celadon-pill">{{ selectedPartMeta.badge }}</span>
        <h3 class="part-title">{{ selectedPartMeta.title }}</h3>
        <p class="part-desc">{{ selectedPartMeta.desc }}</p>

        <div class="tts-box">
          <button type="button" class="btn-brass" style="width: 100%" @click="speakFirstPersonTts">
            <OrientalIcon name="speaker" :size="14" />
            <span>{{ speakingTts ? '器物正在自述中…' : '聆听器物第一人称语音自述' }}</span>
          </button>
          <blockquote v-if="liveSubtitle" class="tts-quote">
            {{ liveSubtitle }}
          </blockquote>
        </div>

        <!-- Song Cai-Fen vs Qing Doukou Interactive Modular Ruler -->
        <div class="modular-ruler-box">
          <div class="mr-head">
            <span class="brass-kicker">
              <OrientalIcon name="ruler" :size="12" />
              古建营造模数解算尺（致敬样式雷百一烫样）
            </span>
            <div class="mr-tabs">
              <button
                type="button"
                :class="{ active: modularSystemMode === 'SONG_CAIFEN' }"
                @click="modularSystemMode = 'SONG_CAIFEN'"
              >
                宋·八等材分
              </button>
              <button
                type="button"
                :class="{ active: modularSystemMode === 'QING_DOUKOU' }"
                @click="modularSystemMode = 'QING_DOUKOU'"
              >
                清·十一等斗口
              </button>
            </div>
          </div>

          <select
            v-if="modularSystemMode === 'SONG_CAIFEN'"
            v-model.number="songCaiGrade"
            class="mr-select"
          >
            <option v-for="g in SONG_CAI_GRADES" :key="g.grade" :value="g.grade">
              {{ g.label }}
            </option>
          </select>
          <select v-else v-model.number="qingDoukouRank" class="mr-select">
            <option v-for="q in QING_DOUKOU_RANKS" :key="q.rank" :value="q.rank">
              {{ q.label }}
            </option>
          </select>

          <div class="mr-readout">
            <div>{{ modularReadout.unitTitle }}</div>
            <strong>{{ modularReadout.spanFormula }}</strong>
            <small>{{ modularReadout.tangyangScale }}</small>
          </div>
        </div>

        <div v-if="justUnlockedSeal || isSubjectUnlocked" class="unlock-showcase">
          <div class="big-cinnabar-stamp" :class="{ 'seal-stamp-anim': justUnlockedSeal }">
            <span>巧匠格物</span>
            <strong>准入私库</strong>
          </div>
          <div class="unlock-meta">
            <strong>已解锁此传世营造标本！</strong>
            <p>已同步写入创作者私库并通知后端 `/api/artifacts/{{ currentSubject.artifactCode }}/unlock`。</p>
            <button
              v-if="currentSubject.groupType === 'MORTISE_FURNITURE'"
              type="button"
              class="btn-cinnabar"
              style="margin-top: 7px"
              @click="placeUnlockedInStudio"
            >
              <OrientalIcon name="pagoda" :size="14" />
              <span>立即摆入我的微缩岛 →</span>
            </button>
          </div>
        </div>
      </div>
    </aside>
  </main>
</template>

<style scoped>
.deconstruct-root {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
}

.dec-canvas {
  position: fixed;
  inset: 0;
  z-index: 1;
}

.dec-labels {
  position: fixed;
  inset: 0;
  z-index: 4;
  pointer-events: none;
}

.gallery-dock {
  position: fixed;
  top: calc(var(--header-height) + 14px);
  left: 50%;
  transform: translateX(-50%);
  z-index: 20;
  width: min(860px, calc(100vw - 32px));
  padding: 8px 10px;
  border-radius: 6px;
  border-top: 2.5px solid var(--cinnabar-bright);
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.group-tabs {
  display: grid;
  grid-template-columns: 1.25fr 1.15fr 0.95fr;
  gap: 6px;
}
.tangyang-btn {
  border-color: rgba(212, 174, 106, 0.35);
}
.grp-btn {
  padding: 6px 12px;
  border-radius: 4px;
  border: 1px solid var(--border-subtle);
  background: var(--surface-input);
  color: var(--ink-muted);
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.18s ease;
}
.grp-btn.active {
  background: linear-gradient(135deg, rgba(212, 174, 106, 0.24) 0%, rgba(178, 53, 43, 0.22) 100%);
  border-color: var(--brass);
  color: var(--brass-bright);
}

.specimen-strip {
  display: flex;
  gap: 6px;
  overflow-x: auto;
  padding-bottom: 2px;
}
.spec-chip {
  flex: 1;
  min-width: 112px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.09);
  border-radius: 8px;
  padding: 5px 9px;
  text-align: left;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.16s ease;
}
.spec-chip .spec-era {
  display: block;
  font-size: 9.5px;
  color: var(--ink-muted);
}
.spec-chip strong {
  font-size: 12px;
  color: var(--xuan);
}
.spec-chip.active {
  border-color: var(--brass);
  background: var(--brass-soft);
}
.spec-chip.active .spec-era {
  color: var(--brass);
}
.spec-chip.active strong {
  color: var(--brass-bright);
}

.load-err {
  position: fixed;
  top: calc(var(--header-height) + 114px);
  left: 50%;
  transform: translateX(-50%);
  z-index: 30;
  padding: 8px 14px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
  color: #ffbeb3;
}

.dec-side {
  position: fixed;
  top: calc(var(--header-height) + 112px);
  bottom: 18px;
  width: 330px;
  z-index: 15;
  overflow-y: auto;
}
.left-side {
  left: 14px;
}
.right-side {
  right: 14px;
}

.side-card {
  padding: 14px 15px;
}
.meta-top-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.bbox-tag {
  font-size: 10px;
  color: var(--celadon);
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}
.side-card h2 {
  font-size: 16.5px;
  margin-top: 4px;
  margin-bottom: 6px;
}
.sub-lead {
  font-size: 11.5px;
  line-height: 1.56;
  color: var(--xuan-soft);
  margin-bottom: 11px;
}

.explode-box {
  padding: 9px 11px;
  border-radius: 9px;
  background: rgba(255, 255, 255, 0.035);
  border: 1px solid var(--brass-border);
  margin-bottom: 10px;
}
.exp-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  margin-bottom: 7px;
}
.exp-head strong {
  color: var(--brass-bright);
}

.challenge-card {
  padding: 10px 11px;
  border-radius: 9px;
  background: rgba(178, 53, 43, 0.1);
  border: 1px solid rgba(212, 174, 106, 0.28);
  margin-bottom: 10px;
}
.challenge-card.active {
  border-color: var(--cinnabar-bright);
  background: rgba(178, 53, 43, 0.18);
}
.chal-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}
.chal-head div {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12.5px;
}
.chal-desc {
  font-size: 11px;
  line-height: 1.48;
  color: var(--xuan-soft);
  margin-bottom: 8px;
}
.chal-feedback {
  margin-top: 8px;
  padding: 7px 9px;
  border-radius: 7px;
  font-size: 11px;
  line-height: 1.45;
  background: rgba(143, 174, 168, 0.15);
  color: var(--xuan);
}
.chal-feedback.warn {
  background: rgba(208, 68, 56, 0.26);
  border: 1px solid rgba(208, 68, 56, 0.55);
}
.chal-feedback.win {
  background: rgba(212, 174, 106, 0.22);
  border: 1px solid var(--brass);
  color: var(--brass-bright);
}

.parts-index {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.part-row-btn {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 7px 9px;
  border-radius: 7px;
  background: rgba(255, 255, 255, 0.035);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: var(--xuan);
  font-size: 11.5px;
  cursor: pointer;
  transition: all 0.16s ease;
}
.part-row-btn small {
  color: var(--ink-muted);
  font-size: 10px;
}
.part-row-btn.selected {
  border-color: var(--brass);
  background: var(--brass-soft);
  color: var(--brass-bright);
}
.part-row-btn.done {
  border-color: rgba(103, 212, 156, 0.55);
}

.part-title {
  font-size: 16px;
  color: var(--brass-bright);
  margin: 8px 0 8px;
}
.part-desc {
  font-size: 12.5px;
  line-height: 1.66;
  color: var(--xuan-soft);
  margin-bottom: 13px;
}

.tts-quote {
  margin-top: 9px;
  padding: 8px 10px;
  border-left: 2.5px solid var(--brass);
  background: rgba(255, 255, 255, 0.04);
  border-radius: 0 8px 8px 0;
  font-family: var(--font-serif);
  font-size: 12px;
  line-height: 1.58;
  color: var(--xuan);
}

.unlock-showcase {
  margin-top: 13px;
  padding: 11px;
  border-radius: 10px;
  background: rgba(178, 53, 43, 0.13);
  border: 1px solid rgba(212, 174, 106, 0.4);
  display: flex;
  align-items: center;
  gap: 11px;
}
.big-cinnabar-stamp {
  width: 64px;
  height: 64px;
  flex-shrink: 0;
  border-radius: 8px;
  background: linear-gradient(135deg, #c63b30 0%, #92231a 100%);
  border: 2px double rgba(255, 236, 218, 0.78);
  color: #fff8ef;
  font-family: var(--font-serif);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-size: 12.5px;
  font-weight: 700;
  letter-spacing: 2px;
  box-shadow: 0 8px 22px rgba(178, 53, 43, 0.5);
  transform: rotate(-4deg);
}
.unlock-meta strong {
  display: block;
  font-size: 12.5px;
  color: var(--brass-bright);
  margin-bottom: 3px;
}
.unlock-meta p {
  font-size: 10.5px;
  line-height: 1.45;
  color: var(--xuan-soft);
}

.modular-ruler-box {
  margin-top: 11px;
  padding: 10px 11px;
  border-radius: 9px;
  background: rgba(212, 174, 106, 0.07);
  border: 1px solid rgba(212, 174, 106, 0.28);
}
.mr-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 7px;
}
.mr-tabs {
  display: inline-flex;
  background: var(--surface-input);
  border-radius: 4px;
  padding: 2px;
  border: 1px solid var(--brass-border);
}
.mr-tabs button {
  border: none;
  background: transparent;
  color: var(--ink-muted);
  font-size: 10.5px;
  padding: 3px 7px;
  border-radius: 4px;
  cursor: pointer;
}
.mr-tabs button.active {
  background: rgba(212, 174, 106, 0.24);
  color: var(--brass-bright);
  font-weight: 600;
}
.mr-select {
  width: 100%;
  padding: 5px 8px;
  border-radius: 4px;
  background: var(--surface-input);
  border: 1px solid var(--brass-border);
  color: var(--xuan);
  font-size: 11px;
  margin-bottom: 7px;
}
.mr-readout {
  font-size: 11px;
  color: var(--xuan-soft);
  line-height: 1.45;
}
.mr-readout strong {
  display: block;
  color: var(--brass-bright);
  font-size: 12px;
  margin: 2px 0;
}
.mr-readout small {
  color: var(--celadon);
  font-size: 10.5px;
}

@media (max-width: 1120px) {
  .dec-side {
    width: 276px;
  }
}
</style>
