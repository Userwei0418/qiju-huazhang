<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js'
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js'
import { loadGlbClone } from '@/three/modelRegistry'
import type { MonumentHotspotDto } from '@/types/api'

export type PhysicsOverlayMode = 'NONE' | 'SOLAR' | 'WIND' | 'WATER'
export type StageLightMood = 'DUSK' | 'DAY' | 'NIGHT'
export type StageViewPreset = 'AERIAL' | 'AWE'

const props = withDefaults(
  defineProps<{
    glbUrl: string
    accentHex?: string
    hotspots?: MonumentHotspotDto[]
    activeHotspotId?: string | null
    xrayRoof?: boolean
    autoRotate?: boolean
    lightMood?: StageLightMood
    physicsOverlay?: PhysicsOverlayMode
    winterSolarDeg?: number
    summerSolarDeg?: number
    physicsMode?: string
    wheelZoom?: boolean
    frustumShiftX?: number
    paused?: boolean
    cinematicHero?: boolean
  }>(),
  {
    accentHex: '#D4AE6A',
    hotspots: () => [],
    activeHotspotId: null,
    xrayRoof: false,
    autoRotate: true,
    lightMood: 'DUSK',
    physicsOverlay: 'NONE',
    winterSolarDeg: 36,
    summerSolarDeg: 83,
    physicsMode: 'STACK_SKYWELL',
    wheelZoom: true,
    frustumShiftX: 0,
    paused: false,
    cinematicHero: false,
  },
)

const emit = defineEmits<{
  (e: 'select-hotspot', hotspot: MonumentHotspotDto): void
}>()

interface ProjectedPin {
  hotspot: MonumentHotspotDto
  x: number
  y: number
  visible: boolean
}

interface ProjectedLayerTag {
  id: string
  label: string
  sub: string
  worldY: number
  x: number
  y: number
  visible: boolean
}

const wrapEl = ref<HTMLElement | null>(null)
const canvasHost = ref<HTMLElement | null>(null)
const loading = ref(false)
const projectedPins = ref<ProjectedPin[]>([])
const projectedLayerTags = ref<ProjectedLayerTag[]>([])

let renderer: THREE.WebGLRenderer | null = null
let composer: EffectComposer | null = null
let bloomPass: UnrealBloomPass | null = null
let pmremGenerator: THREE.PMREMGenerator | null = null
let envRT: THREE.WebGLRenderTarget | null = null
let scene: THREE.Scene | null = null
let camera: THREE.PerspectiveCamera | null = null
let controls: OrbitControls | null = null
let hemiLight: THREE.HemisphereLight | null = null
let sunLight: THREE.DirectionalLight | null = null
let rimLight: THREE.DirectionalLight | null = null
let nightWarmLight1: THREE.PointLight | null = null
let nightWarmLight2: THREE.PointLight | null = null
let dustPoints: THREE.Points | null = null
let explodeGuideGroup: THREE.Group | null = null
let celestialHaloGroup: THREE.Group | null = null
let innerMeridianRing: THREE.Mesh | null = null
let pointerNdcX = 0
let pointerNdcY = 0
let smoothParaX = 0
let smoothParaY = 0

let resizeObs: ResizeObserver | null = null
let rafId = 0
let loadToken = 0

let buildingRoot: THREE.Group | null = null
let roofNodes: { obj: THREE.Object3D; baseY: number }[] = []
let frameNodes: { obj: THREE.Object3D; baseY: number }[] = []
let wallNodes: { obj: THREE.Object3D; baseY: number }[] = []
let explodeProgress = 0 // 0..1 smooth Yangshi-Lei vertical layer separation!

let physicsGroup: THREE.Group | null = null
const animatedParticles: {
  mesh: THREE.Object3D
  start: THREE.Vector3
  end: THREE.Vector3
  phase: number
  speed: number
}[] = []

const desiredCamPos = new THREE.Vector3(5.3, 3.25, 5.95)
const desiredTarget = new THREE.Vector3(0, 1.25, 0)
let cameraTweenFrames = 0
let modelMaxSpan = 5.4
let modelHeight = 3.0

const LAYER_META = [
  { id: 'roof', label: '肆 · 瓦作举折冠冕层', sub: '筒瓦飞椽 · 正脊鸱吻', offsetFactor: 1.55, baseH: 2.35 },
  { id: 'frame', label: '叁 · 大木斗拱梁架层', sub: '柱网铺作 · 月梁叉手', offsetFactor: 0.58, baseH: 1.48 },
  { id: 'wall', label: '贰 · 墙体隔扇围护层', sub: '版筑砖墙 · 棂窗暖绢', offsetFactor: 0.16, baseH: 0.92 },
  { id: 'base', label: '壹 · 崇台须弥礼序层', sub: '踏跺雕栏 · 庭松理水', offsetFactor: 0.0, baseH: 0.28 },
]

function createOrientalStageEnvironment(parent: THREE.Scene) {
  const envGroup = new THREE.Group()

  // 1. Load our signature carved 24-Solar-Terms Brass & Mirror-Pool Plinth right underneath!
  loadGlbClone('/models/plinth_24_solar_terms.glb', false)
    .then((plinth) => {
      const pBox = new THREE.Box3().setFromObject(plinth)
      const pCenter = pBox.getCenter(new THREE.Vector3())
      plinth.position.x -= pCenter.x
      plinth.position.z -= pCenter.z
      plinth.position.y = -pBox.max.y - 0.005
      plinth.scale.set(1.06, 1.0, 1.06)
      envGroup.add(plinth)
    })
    .catch(() => {
      // Fallback dark slate & brass pedestal if GLB unavailable
      const fallbackCyl = new THREE.Mesh(
        new THREE.CylinderGeometry(4.3, 4.55, 0.26, 64),
        new THREE.MeshStandardMaterial({ color: 0x161d22, roughness: 0.45, metalness: 0.25 }),
      )
      fallbackCyl.position.y = -0.14
      fallbackCyl.receiveShadow = true
      envGroup.add(fallbackCyl)
    })

  // 2. Expansive dark reflective palace-lacquer mirror floor
  const mirrorDisk = new THREE.Mesh(
    new THREE.CircleGeometry(22, 72),
    new THREE.MeshStandardMaterial({
      color: 0x16100d,
      roughness: 0.2,
      metalness: 0.42,
    }),
  )
  mirrorDisk.rotation.x = -Math.PI / 2
  mirrorDisk.position.y = -0.41
  mirrorDisk.receiveShadow = true
  envGroup.add(mirrorDisk)

  // 3. Outer glowing brass meridian rings on the mirror floor
  for (const r of [4.55, 5.35]) {
    const ringGeo = new THREE.RingGeometry(r - 0.018, r, 128)
    ringGeo.rotateX(-Math.PI / 2)
    const ringMat = new THREE.MeshBasicMaterial({
      color: 0xd4ae6a,
      transparent: true,
      opacity: r < 5 ? 0.36 : 0.16,
      side: THREE.DoubleSide,
    })
    const ring = new THREE.Mesh(ringGeo, ringMat)
    ring.position.y = -0.395
    envGroup.add(ring)
  }

  // 4. Distant Layered Oriental Ink-Wash Mountain Silhouette Ring (水墨远山青黛环幕)
  const makeMountainRing = (radius: number, baseH: number, amp: number, colorHex: number, opacity: number, seed: number) => {
    const segs = 128
    const geo = new THREE.CylinderGeometry(radius, radius, baseH, segs, 1, true)
    const pos = geo.attributes.position
    for (let i = 0; i < pos.count; i++) {
      const y = pos.getY(i)
      if (y > 0) {
        const x = pos.getX(i)
        const z = pos.getZ(i)
        const ang = Math.atan2(z, x)
        const ridge =
          Math.sin(ang * 3 + seed) * 0.45 +
          Math.sin(ang * 7 + seed * 1.7) * 0.3 +
          Math.cos(ang * 13 + seed * 2.3) * 0.16
        pos.setY(i, baseH * 0.5 + Math.max(-0.35, ridge) * amp)
      } else {
        pos.setY(i, -0.6)
      }
    }
    geo.computeVertexNormals()
    const mat = new THREE.MeshBasicMaterial({
      color: colorHex,
      transparent: true,
      opacity,
      side: THREE.BackSide,
      depthWrite: false,
    })
    const mesh = new THREE.Mesh(geo, mat)
    mesh.position.y = 1.1
    return mesh
  }

  envGroup.add(makeMountainRing(23.5, 4.2, 2.3, 0x261a16, 0.48, 0.6))
  envGroup.add(makeMountainRing(19.5, 3.0, 1.6, 0x1d2838, 0.34, 2.1))

  // 5. Subtle Floating Golden Dust Motes (浮金微尘)
  const count = 85
  const positions = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) {
    const r = 1.8 + Math.random() * 5.2
    const theta = Math.random() * Math.PI * 2
    positions[i * 3] = Math.cos(theta) * r
    positions[i * 3 + 1] = 0.25 + Math.random() * 4.4
    positions[i * 3 + 2] = Math.sin(theta) * r
  }
  const dustGeo = new THREE.BufferGeometry()
  dustGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3))
  const dustMat = new THREE.PointsMaterial({
    color: 0xf3d599,
    size: 0.048,
    transparent: true,
    opacity: 0.52,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  })
  dustPoints = new THREE.Points(dustGeo, dustMat)
  envGroup.add(dustPoints)

  // 6. Vertical brass guide-lines for Yangshi-Lei exploded view (hidden unless xrayRoof is active)
  explodeGuideGroup = new THREE.Group()
  const lineMat = new THREE.LineDashedMaterial({
    color: 0xe3c283,
    dashSize: 0.12,
    gapSize: 0.08,
    transparent: true,
    opacity: 0.55,
  })
  for (const [gx, gz] of [
    [-2.2, -1.8],
    [2.2, -1.8],
    [-2.2, 1.8],
    [2.2, 1.8],
  ]) {
    const pts = [new THREE.Vector3(gx, 0.05, gz), new THREE.Vector3(gx, 4.6, gz)]
    const lGeo = new THREE.BufferGeometry().setFromPoints(pts)
    const line = new THREE.Line(lGeo, lineMat)
    line.computeLineDistances()
    explodeGuideGroup.add(line)
  }
  explodeGuideGroup.visible = Boolean(props.xrayRoof)
  envGroup.add(explodeGuideGroup)

  // 7. Cinematic Celestial 24-Solar-Terms Gold Astrolabe Halo (浑天赤金节气天球仪巨环，衬托首屏镇馆大殿天际线！)
  if (props.cinematicHero) {
    celestialHaloGroup = new THREE.Group()
    celestialHaloGroup.position.set(0, 1.85, -1.65)
    celestialHaloGroup.rotation.x = 0.22
    celestialHaloGroup.rotation.y = -0.28

    const outerHalo = new THREE.Mesh(
      new THREE.RingGeometry(4.18, 4.26, 128),
      new THREE.MeshBasicMaterial({
        color: 0xe6cb8e,
        transparent: true,
        opacity: 0.42,
        side: THREE.DoubleSide,
      }),
    )
    celestialHaloGroup.add(outerHalo)

    const crimsonHalo = new THREE.Mesh(
      new THREE.RingGeometry(3.82, 3.85, 128),
      new THREE.MeshBasicMaterial({
        color: 0xc24436,
        transparent: true,
        opacity: 0.34,
        side: THREE.DoubleSide,
      }),
    )
    celestialHaloGroup.add(crimsonHalo)

    // 24 Solar-Term Golden Degree Ticks around the astrolabe
    for (let i = 0; i < 24; i++) {
      const ang = (i / 24) * Math.PI * 2
      const isMajor = i % 6 === 0
      const len = isMajor ? 0.26 : 0.12
      const rMid = 4.02
      const tick = new THREE.Mesh(
        new THREE.PlaneGeometry(isMajor ? 0.032 : 0.016, len),
        new THREE.MeshBasicMaterial({
          color: isMajor ? 0xffe4a8 : 0xc59b4d,
          transparent: true,
          opacity: isMajor ? 0.72 : 0.4,
          side: THREE.DoubleSide,
        }),
      )
      tick.position.set(Math.cos(ang) * rMid, Math.sin(ang) * rMid, 0)
      tick.rotation.z = ang - Math.PI / 2
      celestialHaloGroup.add(tick)
    }

    innerMeridianRing = new THREE.Mesh(
      new THREE.TorusGeometry(3.45, 0.012, 8, 120),
      new THREE.MeshBasicMaterial({
        color: 0xd4ae6a,
        transparent: true,
        opacity: 0.24,
      }),
    )
    innerMeridianRing.rotation.y = 0.55
    celestialHaloGroup.add(innerMeridianRing)

    envGroup.add(celestialHaloGroup)
  }

  parent.add(envGroup)
}

function applyLightMood(mood: StageLightMood) {
  if (!scene || !hemiLight || !sunLight || !rimLight || !nightWarmLight1 || !nightWarmLight2) return

  if (mood === 'DUSK') {
    // 丹霞夕照：低角度琥珀金斜阳横掠筒瓦垄与斗拱深影
    scene.fog = new THREE.FogExp2(0x161412, 0.024)
    hemiLight.color.setHex(0xffe9c8)
    hemiLight.groundColor.setHex(0x282420)
    hemiLight.intensity = 0.92

    sunLight.color.setHex(0xffc97d)
    sunLight.intensity = 2.95
    sunLight.position.set(8.2, 5.6, 6.8)

    rimLight.color.setHex(0x88a8a2)
    rimLight.intensity = 0.9

    nightWarmLight1.intensity = 1.15
    nightWarmLight2.intensity = 1.15
    if (bloomPass) bloomPass.strength = 0.26
  } else if (mood === 'DAY') {
    // 晴昼明堂：清朗天光，毫厘毕现
    scene.fog = new THREE.FogExp2(0x1a1917, 0.02)
    hemiLight.color.setHex(0xf8f5ee)
    hemiLight.groundColor.setHex(0x36322d)
    hemiLight.intensity = 1.28

    sunLight.color.setHex(0xfff5e4)
    sunLight.intensity = 2.45
    sunLight.position.set(6.4, 10.2, 7.4)

    rimLight.color.setHex(0xa8bab4)
    rimLight.intensity = 0.85

    nightWarmLight1.intensity = 0.35
    nightWarmLight2.intensity = 0.35
    if (bloomPass) bloomPass.strength = 0.16
  } else {
    // 华灯夜阑：玄墨夜幕 + 檐下 2700K 暖灯辉映朱柱金瓦
    scene.fog = new THREE.FogExp2(0x0d0d0f, 0.028)
    hemiLight.color.setHex(0x6d8299)
    hemiLight.groundColor.setHex(0x151413)
    hemiLight.intensity = 0.58

    sunLight.color.setHex(0x88aee0)
    sunLight.intensity = 0.88
    sunLight.position.set(-6.5, 8.8, 5.5)

    rimLight.color.setHex(0x4b749f)
    rimLight.intensity = 0.72

    nightWarmLight1.intensity = 3.4
    nightWarmLight2.intensity = 3.1
    if (bloomPass) bloomPass.strength = 0.42
  }

  // Boost lantern & window silk glow at night
  if (buildingRoot) {
    buildingRoot.traverse((child) => {
      const m = child as THREE.Mesh
      if (!m.isMesh) return
      const mats = Array.isArray(m.material) ? m.material : [m.material]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std) continue
        if (std.name === 'M_LanternGlow') {
          std.emissiveIntensity = mood === 'NIGHT' ? 4.2 : mood === 'DUSK' ? 2.5 : 1.1
        } else if (std.name === 'M_WindowWarmSilk') {
          std.emissiveIntensity = mood === 'NIGHT' ? 1.45 : mood === 'DUSK' ? 0.55 : 0.18
        }
      }
    })
  }
}

function rebuildPhysicsOverlay() {
  if (!scene) return
  if (physicsGroup) {
    scene.remove(physicsGroup)
    physicsGroup = null
  }
  animatedParticles.length = 0

  if (props.physicsOverlay === 'NONE') return

  const g = new THREE.Group()

  if (props.physicsOverlay === 'SOLAR') {
    const wRad = THREE.MathUtils.degToRad(Math.max(18, Math.min(62, props.winterSolarDeg)))
    const sRad = THREE.MathUtils.degToRad(Math.max(58, Math.min(89, props.summerSolarDeg)))

    const makeSunBeam = (elevRad: number, colorHex: number, zOffset: number, length: number) => {
      const dir = new THREE.Vector3(0, -Math.sin(elevRad), -Math.cos(elevRad)).normalize()
      const origin = new THREE.Vector3(zOffset, 0.4, 0.15).addScaledVector(dir, -length)
      const arrow = new THREE.ArrowHelper(dir, origin, length, colorHex, 0.36, 0.2)
      g.add(arrow)

      const sunOrb = new THREE.Mesh(
        new THREE.SphereGeometry(0.15, 20, 20),
        new THREE.MeshBasicMaterial({ color: colorHex }),
      )
      sunOrb.position.copy(origin)
      g.add(sunOrb)

      for (let k = 0; k < 3; k++) {
        const dot = new THREE.Mesh(
          new THREE.SphereGeometry(0.062, 12, 12),
          new THREE.MeshBasicMaterial({ color: colorHex, transparent: true, opacity: 0.88 }),
        )
        const endPt = origin.clone().addScaledVector(dir, length - 0.2)
        g.add(dot)
        animatedParticles.push({
          mesh: dot,
          start: origin.clone(),
          end: endPt,
          phase: k / 3,
          speed: 0.45,
        })
      }
    }

    makeSunBeam(wRad, 0xffb347, -0.55, 4.4)
    makeSunBeam(wRad, 0xffb347, 0.55, 4.4)

    const sDir = new THREE.Vector3(0, -Math.sin(sRad), -Math.cos(sRad)).normalize()
    for (const xOff of [-0.6, 0.6]) {
      const stopPt = new THREE.Vector3(xOff, 2.25, 0.65)
      const startPt = stopPt.clone().addScaledVector(sDir, -2.6)
      const sArrow = new THREE.ArrowHelper(sDir, startPt, 2.6, 0xfff099, 0.3, 0.16)
      g.add(sArrow)
    }
  } else if (props.physicsOverlay === 'WIND') {
    const isSkywell =
      props.physicsMode === 'STACK_SKYWELL' || props.physicsMode === 'NINE_WELLS_MATRIX'
    const windColor = 0x7be0d6

    if (isSkywell) {
      const wells =
        props.physicsMode === 'NINE_WELLS_MATRIX'
          ? [
              [-0.95, -0.8],
              [0, -0.8],
              [0.95, -0.8],
              [-0.95, 0.55],
              [0, 0.55],
              [0.95, 0.55],
            ]
          : [
              [0, -0.65],
              [0, 0.65],
            ]

      for (const [wx, wz] of wells) {
        const upStart = new THREE.Vector3(wx, 0.45, wz)
        const upEnd = new THREE.Vector3(wx, 3.65, wz)
        const arrow = new THREE.ArrowHelper(
          new THREE.Vector3(0, 1, 0),
          upStart,
          3.2,
          0xff8a65,
          0.32,
          0.18,
        )
        g.add(arrow)
        for (let k = 0; k < 2; k++) {
          const puff = new THREE.Mesh(
            new THREE.SphereGeometry(0.072, 12, 12),
            new THREE.MeshBasicMaterial({ color: 0xff9e7d, transparent: true, opacity: 0.85 }),
          )
          g.add(puff)
          animatedParticles.push({
            mesh: puff,
            start: upStart,
            end: upEnd,
            phase: k * 0.5,
            speed: 0.55,
          })
        }
      }

      for (const xOff of [-0.75, 0.75]) {
        const inStart = new THREE.Vector3(xOff, 0.42, 3.2)
        const inEnd = new THREE.Vector3(xOff, 0.42, 0.2)
        const inArrow = new THREE.ArrowHelper(
          new THREE.Vector3(0, 0, -1),
          inStart,
          2.8,
          windColor,
          0.28,
          0.16,
        )
        g.add(inArrow)
        const orb = new THREE.Mesh(
          new THREE.SphereGeometry(0.068, 12, 12),
          new THREE.MeshBasicMaterial({ color: windColor }),
        )
        g.add(orb)
        animatedParticles.push({
          mesh: orb,
          start: inStart,
          end: inEnd,
          phase: xOff > 0 ? 0.35 : 0,
          speed: 0.6,
        })
      }
    } else {
      for (const xOff of [-1.05, 0, 1.05]) {
        const yH = props.physicsMode === 'CHUANDOU_POROUS' ? 0.72 : 1.05
        const start = new THREE.Vector3(xOff, yH, 3.3)
        const end = new THREE.Vector3(xOff, yH + 0.25, -3.1)
        const dir = end.clone().sub(start).normalize()
        const arrow = new THREE.ArrowHelper(dir, start, 6.2, windColor, 0.34, 0.18)
        g.add(arrow)
        for (let k = 0; k < 3; k++) {
          const orb = new THREE.Mesh(
            new THREE.SphereGeometry(0.072, 12, 12),
            new THREE.MeshBasicMaterial({ color: windColor }),
          )
          g.add(orb)
          animatedParticles.push({
            mesh: orb,
            start,
            end,
            phase: k / 3,
            speed: 0.65,
          })
        }
      }
    }
  } else if (props.physicsOverlay === 'WATER') {
    const waterColor = 0x62b6ff
    const slopes = [
      { s: new THREE.Vector3(-1.45, 2.55, 0), e: new THREE.Vector3(-0.35, 0.55, 0) },
      { s: new THREE.Vector3(1.45, 2.55, 0), e: new THREE.Vector3(0.35, 0.55, 0) },
      { s: new THREE.Vector3(0, 2.55, -1.45), e: new THREE.Vector3(0, 0.55, -0.35) },
      { s: new THREE.Vector3(0, 2.55, 1.45), e: new THREE.Vector3(0, 0.55, 0.35) },
    ]
    for (let idx = 0; idx < slopes.length; idx++) {
      const { s, e } = slopes[idx]
      const dir = e.clone().sub(s).normalize()
      const len = s.distanceTo(e)
      const arrow = new THREE.ArrowHelper(dir, s, len, waterColor, 0.28, 0.16)
      g.add(arrow)
      for (let k = 0; k < 2; k++) {
        const drop = new THREE.Mesh(
          new THREE.SphereGeometry(0.062, 10, 10),
          new THREE.MeshBasicMaterial({ color: 0x99d5ff }),
        )
        g.add(drop)
        animatedParticles.push({
          mesh: drop,
          start: s,
          end: e,
          phase: (idx * 0.2 + k * 0.5) % 1,
          speed: 0.72,
        })
      }
    }
  }

  physicsGroup = g
  scene.add(g)
}

/**
 * True "永修样式雷 · 四层立体揭顶烫样" Exploded View:
 * Instead of washing out the roof into muddy transparency, the roof lifts cleanly at 88% solid crispness,
 * walls fade gently to 42% so internal columns & beams shine through, and TimberFrame glows warmly!
 */
function applyExplodeVisuals(exploded: boolean) {
  if (explodeGuideGroup) {
    explodeGuideGroup.visible = exploded
  }

  for (const w of wallNodes) {
    w.obj.traverse((child) => {
      const m = child as THREE.Mesh
      if (!m.isMesh) return
      const mats = Array.isArray(m.material) ? m.material : [m.material]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std) continue
        std.transparent = exploded
        std.opacity = exploded ? 0.36 : 1.0
        std.depthWrite = !exploded
        std.needsUpdate = true
      }
    })
  }

  for (const r of roofNodes) {
    r.obj.traverse((child) => {
      const m = child as THREE.Mesh
      if (!m.isMesh) return
      const mats = Array.isArray(m.material) ? m.material : [m.material]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std) continue
        std.transparent = exploded
        std.opacity = exploded ? 0.88 : 1.0
        std.needsUpdate = true
      }
    })
  }

  for (const f of frameNodes) {
    f.obj.traverse((child) => {
      const m = child as THREE.Mesh
      if (!m.isMesh) return
      const mats = Array.isArray(m.material) ? m.material : [m.material]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std || !std.emissive) continue
        if (std.name !== 'M_LanternGlow') {
          std.emissive.setHex(exploded ? 0x4a290c : 0x000000)
          std.emissiveIntensity = exploded ? 0.52 : 0
          std.needsUpdate = true
        }
      }
    })
  }

  // Pull camera slightly back when exploded so all 4 levitating layers fit majestically
  if (exploded) {
    desiredTarget.set(0, 1.85, 0)
    desiredCamPos.set(modelMaxSpan * 0.94, Math.max(3.4, modelHeight * 1.12), modelMaxSpan * 1.08)
    cameraTweenFrames = 42
  } else if (props.cinematicHero) {
    // Closer, lower heroic angle so flying eaves & giant dougong command the viewport!
    desiredTarget.set(0, Math.min(1.52, modelHeight * 0.46), 0)
    desiredCamPos.set(modelMaxSpan * 0.72, Math.max(1.88, modelHeight * 0.62), modelMaxSpan * 0.84)
    cameraTweenFrames = 64
  } else {
    desiredTarget.set(0, Math.min(1.55, modelHeight * 0.42), 0)
    desiredCamPos.set(modelMaxSpan * 0.88, Math.max(2.65, modelHeight * 0.88), modelMaxSpan * 1.02)
    cameraTweenFrames = 36
  }
}

async function loadMonumentModel(url: string) {
  if (!scene || !url) return
  const token = ++loadToken
  loading.value = true

  try {
    const versionedUrl = url.includes('?') ? url : `${url}?v=3`
    const model = await loadGlbClone(versionedUrl, true)
    if (token !== loadToken || !scene) return

    if (buildingRoot) {
      scene.remove(buildingRoot)
    }

    roofNodes = []
    frameNodes = []
    wallNodes = []
    explodeProgress = props.xrayRoof ? 1 : 0

    const box = new THREE.Box3().setFromObject(model)
    const center = box.getCenter(new THREE.Vector3())
    model.position.x -= center.x
    model.position.z -= center.z
    model.position.y -= box.min.y

    model.traverse((node) => {
      if (node.name.startsWith('YZ_Roof')) {
        roofNodes.push({ obj: node, baseY: node.position.y })
      } else if (node.name.startsWith('YZ_TimberFrame')) {
        frameNodes.push({ obj: node, baseY: node.position.y })
      } else if (node.name.startsWith('YZ_Walls')) {
        wallNodes.push({ obj: node, baseY: node.position.y })
      }
    })

    for (const r of roofNodes) r.obj.position.y = r.baseY + explodeProgress * 1.55
    for (const f of frameNodes) f.obj.position.y = f.baseY + explodeProgress * 0.58
    for (const w of wallNodes) w.obj.position.y = w.baseY + explodeProgress * 0.16

    buildingRoot = model
    scene.add(model)

    const size = box.getSize(new THREE.Vector3())
    modelMaxSpan = Math.max(size.x, size.z, 4.6)
    modelHeight = size.y

    applyLightMood(props.lightMood)
    applyExplodeVisuals(Boolean(props.xrayRoof))
  } catch (err) {
    console.warn('[WholeBuildingStage] Failed to load GLB:', url, err)
  } finally {
    if (token === loadToken) {
      loading.value = false
    }
  }
}

function resetCamera() {
  desiredTarget.set(0, Math.min(1.55, modelHeight * 0.42), 0)
  desiredCamPos.set(modelMaxSpan * 0.88, Math.max(2.65, modelHeight * 0.88), modelMaxSpan * 1.02)
  cameraTweenFrames = 40
}

/**
 * 1.7m Human-Eye Ceremonial Awe View (礼制仰视视角：立于丹陛御道仰望四米飞檐与巨拱!)
 */
function setCameraPreset(preset: StageViewPreset) {
  if (preset === 'AWE') {
    desiredTarget.set(0, Math.min(2.15, modelHeight * 0.62), 0.15)
    desiredCamPos.set(1.25, 0.82, modelMaxSpan * 0.78)
    cameraTweenFrames = 44
  } else {
    resetCamera()
  }
}

function focusHotspot(hp: MonumentHotspotDto) {
  desiredTarget.set(hp.x * 0.72, Math.max(0.7, hp.y * 0.88), hp.z * 0.72)
  const offset = new THREE.Vector3(hp.x >= 0 ? 2.85 : -2.85, 1.25, 3.25)
  desiredCamPos.copy(desiredTarget).add(offset)
  cameraTweenFrames = 38
}

function updateProjectedOverlays() {
  if (!camera || !wrapEl.value) return
  const rect = wrapEl.value.getBoundingClientRect()
  if (rect.width <= 0 || rect.height <= 0) return

  const tmp = new THREE.Vector3()

  // 1. Project 3D Hotspots
  if (props.hotspots && props.hotspots.length > 0) {
    const nextPins: ProjectedPin[] = []
    for (const hp of props.hotspots) {
      const lift = hp.y > 2.0 ? explodeProgress * 1.55 : hp.y > 1.2 ? explodeProgress * 0.58 : 0
      tmp.set(hp.x, hp.y + lift, hp.z)
      tmp.project(camera)
      const visible = tmp.z >= -1 && tmp.z <= 1
      const sx = (tmp.x * 0.5 + 0.5) * rect.width
      const sy = (-tmp.y * 0.5 + 0.5) * rect.height
      nextPins.push({
        hotspot: hp,
        x: sx,
        y: sy,
        visible: visible && sx > 24 && sx < rect.width - 24 && sy > 24 && sy < rect.height - 24,
      })
    }
    projectedPins.value = nextPins
  } else if (projectedPins.value.length > 0) {
    projectedPins.value = []
  }

  // 2. Project Yangshi-Lei 4-Layer Callout Tags when exploded
  if (props.xrayRoof && explodeProgress > 0.35) {
    const tags: ProjectedLayerTag[] = []
    for (const lm of LAYER_META) {
      const wy = lm.baseH + explodeProgress * lm.offsetFactor
      tmp.set(2.35, wy, 0.25)
      tmp.project(camera)
      const sx = (tmp.x * 0.5 + 0.5) * rect.width
      const sy = (-tmp.y * 0.5 + 0.5) * rect.height
      tags.push({
        id: lm.id,
        label: lm.label,
        sub: lm.sub,
        worldY: wy,
        x: sx,
        y: sy,
        visible: tmp.z >= -1 && tmp.z <= 1 && sx > 40 && sx < rect.width - 40 && sy > 40 && sy < rect.height - 40,
      })
    }
    projectedLayerTags.value = tags
  } else if (projectedLayerTags.value.length > 0) {
    projectedLayerTags.value = []
  }
}

function applyCameraProjection(w: number, h: number) {
  if (!camera) return
  camera.aspect = w / h
  if (props.frustumShiftX && w >= 980) {
    camera.setViewOffset(w, h, -Math.round(w * props.frustumShiftX), 0, w, h)
  } else {
    camera.clearViewOffset()
  }
  camera.updateProjectionMatrix()
}

function animate() {
  rafId = window.requestAnimationFrame(animate)
  if (props.paused || !renderer || !scene || !camera || !controls) return

  // Smooth 4-layer Yangshi-Lei vertical separation
  const targetExp = props.xrayRoof ? 1 : 0
  if (Math.abs(explodeProgress - targetExp) > 0.003) {
    explodeProgress += (targetExp - explodeProgress) * 0.11
    for (const r of roofNodes) r.obj.position.y = r.baseY + explodeProgress * 1.55
    for (const f of frameNodes) f.obj.position.y = f.baseY + explodeProgress * 0.58
    for (const w of wallNodes) w.obj.position.y = w.baseY + explodeProgress * 0.16
  }

  if (cameraTweenFrames > 0) {
    camera.position.lerp(desiredCamPos, 0.11)
    controls.target.lerp(desiredTarget, 0.13)
    cameraTweenFrames--
  }

  const nowSec = performance.now() * 0.001
  if (dustPoints) {
    dustPoints.rotation.y = nowSec * 0.035
  }
  if (celestialHaloGroup) {
    smoothParaX += (pointerNdcX - smoothParaX) * 0.06
    smoothParaY += (pointerNdcY - smoothParaY) * 0.06
    celestialHaloGroup.rotation.z = nowSec * 0.045
    celestialHaloGroup.rotation.y = -0.28 + smoothParaX * 0.16
    celestialHaloGroup.rotation.x = 0.22 - smoothParaY * 0.12
    if (innerMeridianRing) {
      innerMeridianRing.rotation.x = nowSec * 0.09
    }
  }
  for (const p of animatedParticles) {
    const t = (nowSec * p.speed + p.phase) % 1
    p.mesh.position.lerpVectors(p.start, p.end, t)
  }

  controls.autoRotate = Boolean(props.autoRotate && cameraTweenFrames === 0 && !props.activeHotspotId)
  controls.update()

  if (composer) {
    composer.render()
  } else {
    renderer.render(scene, camera)
  }
  updateProjectedOverlays()
}

function handleResize() {
  if (!wrapEl.value || !renderer || !camera) return
  const w = Math.max(320, wrapEl.value.clientWidth)
  const h = Math.max(280, wrapEl.value.clientHeight)
  applyCameraProjection(w, h)
  renderer.setSize(w, h)
  composer?.setSize(w, h)
}

onMounted(() => {
  if (!canvasHost.value || !wrapEl.value) return

  scene = new THREE.Scene()
  scene.fog = new THREE.FogExp2(0x16120f, 0.024)

  const w = Math.max(320, wrapEl.value.clientWidth)
  const h = Math.max(280, wrapEl.value.clientHeight)
  camera = new THREE.PerspectiveCamera(36, w / h, 0.1, 120)
  if (props.cinematicHero) {
    // Start slightly high & far so initial load executes a sweeping 2s dawn crane-in shot!
    camera.position.set(7.8, 5.4, 9.2)
  } else {
    camera.position.copy(desiredCamPos)
  }
  applyCameraProjection(w, h)

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.setSize(w, h)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.15
  canvasHost.value.appendChild(renderer.domElement)

  // Real IBL Environment for glazed tiles, gilt bronze & water reflections!
  pmremGenerator = new THREE.PMREMGenerator(renderer)
  envRT = pmremGenerator.fromScene(new RoomEnvironment(), 0.04)
  scene.environment = envRT.texture
  scene.environmentIntensity = 0.52

  // Post-processing subtle bloom for palace lanterns & golden finials!
  composer = new EffectComposer(renderer)
  composer.addPass(new RenderPass(scene, camera))
  bloomPass = new UnrealBloomPass(new THREE.Vector2(w, h), 0.26, 0.55, 0.82)
  composer.addPass(bloomPass)
  composer.addPass(new OutputPass())

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.065
  controls.enableZoom = Boolean(props.wheelZoom)
  controls.autoRotateSpeed = 0.45
  controls.minDistance = 2.2
  controls.maxDistance = 15.0
  controls.maxPolarAngle = Math.PI * 0.49
  controls.target.copy(desiredTarget)

  hemiLight = new THREE.HemisphereLight(0xffe9c8, 0x22303a, 0.92)
  scene.add(hemiLight)

  sunLight = new THREE.DirectionalLight(0xffc97d, 2.95)
  sunLight.position.set(8.2, 5.6, 6.8)
  sunLight.castShadow = true
  sunLight.shadow.mapSize.set(2048, 2048)
  sunLight.shadow.camera.near = 1
  sunLight.shadow.camera.far = 28
  const d = 5.6
  sunLight.shadow.camera.left = -d
  sunLight.shadow.camera.right = d
  sunLight.shadow.camera.top = d
  sunLight.shadow.camera.bottom = -d
  sunLight.shadow.bias = -0.0004
  scene.add(sunLight)

  rimLight = new THREE.DirectionalLight(0x6fa4b8, 0.95)
  rimLight.position.set(-7.0, 4.8, -6.2)
  scene.add(rimLight)

  // Twin warm 2700K palace lantern point lights under front eaves!
  nightWarmLight1 = new THREE.PointLight(0xffaa44, 1.15, 6.5, 1.6)
  nightWarmLight1.position.set(-1.35, 1.75, 1.45)
  scene.add(nightWarmLight1)

  nightWarmLight2 = new THREE.PointLight(0xffaa44, 1.15, 6.5, 1.6)
  nightWarmLight2.position.set(1.35, 1.75, 1.45)
  scene.add(nightWarmLight2)

  createOrientalStageEnvironment(scene)
  applyLightMood(props.lightMood)
  loadMonumentModel(props.glbUrl)
  rebuildPhysicsOverlay()

  resizeObs = new ResizeObserver(() => handleResize())
  resizeObs.observe(wrapEl.value)
  if (props.cinematicHero) {
    window.addEventListener('pointermove', onWindowPointerMove, { passive: true })
  }
  animate()
})

function onWindowPointerMove(e: PointerEvent) {
  pointerNdcX = (e.clientX / Math.max(1, window.innerWidth)) * 2 - 1
  pointerNdcY = (e.clientY / Math.max(1, window.innerHeight)) * 2 - 1
}

watch(
  () => props.glbUrl,
  (nextUrl) => {
    if (nextUrl) loadMonumentModel(nextUrl)
  },
)

watch(
  () => props.xrayRoof,
  (val) => {
    applyExplodeVisuals(Boolean(val))
  },
)

watch(
  () => props.lightMood,
  (mood) => {
    applyLightMood(mood)
  },
)

watch(
  () => props.wheelZoom,
  (val) => {
    if (controls) controls.enableZoom = Boolean(val)
  },
)

watch(
  () => props.frustumShiftX,
  () => {
    handleResize()
  },
)

watch(
  () => [props.physicsOverlay, props.physicsMode, props.winterSolarDeg, props.summerSolarDeg],
  () => {
    rebuildPhysicsOverlay()
  },
)

watch(
  () => props.activeHotspotId,
  (id) => {
    if (!id) return
    const found = props.hotspots?.find((h) => h.id === id)
    if (found) focusHotspot(found)
  },
)

onBeforeUnmount(() => {
  window.removeEventListener('pointermove', onWindowPointerMove)
  window.cancelAnimationFrame(rafId)
  resizeObs?.disconnect()
  controls?.dispose()
  composer?.dispose()
  envRT?.dispose()
  pmremGenerator?.dispose()
  renderer?.dispose()
  scene = null
})

defineExpose({
  resetCamera,
  setCameraPreset,
  focusHotspot,
})
</script>

<template>
  <div ref="wrapEl" class="whole-building-stage" :class="`mood-${lightMood.toLowerCase()}`">
    <div ref="canvasHost" class="stage-canvas-host"></div>

    <!-- Projected 3D Architectural Hotspot Pins -->
    <div class="pins-layer">
      <button
        v-for="pin in projectedPins"
        v-show="pin.visible"
        :key="pin.hotspot.id"
        type="button"
        class="arch-pin"
        :class="{ active: activeHotspotId === pin.hotspot.id }"
        :style="{
          left: `${pin.x}px`,
          top: `${pin.y}px`,
          '--pin-accent': accentHex,
        }"
        @click="emit('select-hotspot', pin.hotspot)"
      >
        <span class="pin-ring"><i></i></span>
        <span class="pin-badge">{{ pin.hotspot.badge }}</span>
        <span class="pin-inspect-cue">独览 ↗</span>
      </button>

      <!-- Projected Yangshi-Lei 4-Layer Callouts when Exploded -->
      <div
        v-for="lt in projectedLayerTags"
        v-show="lt.visible"
        :key="lt.id"
        class="layer-tag"
        :style="{ left: `${lt.x}px`, top: `${lt.y}px` }"
      >
        <span class="lt-line"></span>
        <div class="lt-box">
          <strong>{{ lt.label }}</strong>
          <span>{{ lt.sub }}</span>
        </div>
      </div>
    </div>

    <!-- Subtle loading badge -->
    <transition name="fade">
      <div v-if="loading" class="stage-loading-pill">
        <span class="spin-ring"></span>
        <span>正在呈览整栋古建精雕烫样...</span>
      </div>
    </transition>

    <!-- Physics Legend Pill when active -->
    <div v-if="physicsOverlay !== 'NONE'" class="physics-legend lacquer-card">
      <template v-if="physicsOverlay === 'SOLAR'">
        <span class="leg-item"><i style="background: #ffb347"></i>冬至正午 {{ winterSolarDeg.toFixed(1) }}° 低角暖阳入堂</span>
        <span class="leg-item"><i style="background: #fff099"></i>夏至正午 {{ summerSolarDeg.toFixed(1) }}° 高角烈日被挑檐遮挡</span>
      </template>
      <template v-else-if="physicsOverlay === 'WIND'">
        <span class="leg-item"><i style="background: #7be0d6"></i>底层冷巷/前庭清凉进风</span>
        <span v-if="physicsMode === 'STACK_SKYWELL' || physicsMode === 'NINE_WELLS_MATRIX'" class="leg-item">
          <i style="background: #ff8a65"></i>天井热压拔风烟囱抽排暑湿
        </span>
      </template>
      <template v-else-if="physicsOverlay === 'WATER'">
        <span class="leg-item"><i style="background: #62b6ff"></i>四水归堂坡屋面汇水与暗渠排洪</span>
      </template>
    </div>
  </div>
</template>

<style scoped>
.whole-building-stage {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  transition: background 0.6s ease;
  background: radial-gradient(circle at 56% 36%, rgba(68, 50, 34, 0.44) 0%, rgba(26, 24, 22, 0.94) 50%, rgba(15, 14, 13, 0.99) 84%);
}

.whole-building-stage.mood-day {
  background: radial-gradient(circle at 54% 34%, rgba(66, 62, 54, 0.52) 0%, rgba(28, 26, 24, 0.94) 55%, rgba(16, 15, 14, 0.99) 85%);
}

.whole-building-stage.mood-night {
  background: radial-gradient(circle at 54% 38%, rgba(28, 34, 46, 0.48) 0%, rgba(14, 14, 16, 0.96) 58%, rgba(9, 9, 10, 1) 88%);
}

.stage-canvas-host {
  width: 100%;
  height: 100%;
}

.pins-layer {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 8;
}

.arch-pin {
  position: absolute;
  transform: translate(-50%, -50%);
  pointer-events: auto;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 11px 5px 8px;
  border-radius: 3px;
  background: rgba(20, 14, 11, 0.86);
  border: 1px solid rgba(214, 178, 106, 0.52);
  color: #f4ead6;
  font-family: var(--font-serif);
  font-size: 11.8px;
  font-weight: 600;
  letter-spacing: 0.05em;
  cursor: pointer;
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 22px rgba(0, 0, 0, 0.55);
  transition: transform 0.2s ease, background 0.2s ease, border-color 0.2s ease;
  white-space: nowrap;
}

.pin-inspect-cue {
  font-size: 10px;
  color: #e6cb8e;
  opacity: 0.72;
  padding-left: 6px;
  border-left: 1px solid rgba(214, 178, 106, 0.28);
  transition: opacity 0.2s ease;
}

.arch-pin:hover .pin-inspect-cue {
  opacity: 1;
}

.arch-pin.active .pin-inspect-cue {
  color: #2b180b;
  border-left-color: rgba(43, 24, 11, 0.35);
  opacity: 0.95;
}

.arch-pin:hover {
  transform: translate(-50%, -50%) translateY(-2px);
  border-color: #e8d5a3;
  background: rgba(36, 33, 29, 0.96);
}

.arch-pin.active {
  background: linear-gradient(135deg, #dfbf80 0%, #bd9245 100%);
  color: #19130a;
  border-color: #fff5dc;
  box-shadow: 0 0 0 3px rgba(200, 164, 92, 0.3), 0 10px 26px rgba(0, 0, 0, 0.62);
}

.pin-ring {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  border: 1.5px solid var(--pin-accent, #d4ae6a);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.pin-ring i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--pin-accent, #d4ae6a);
  box-shadow: 0 0 8px var(--pin-accent, #d4ae6a);
}

.arch-pin.active .pin-ring {
  border-color: #7d1d15;
}
.arch-pin.active .pin-ring i {
  background: #7d1d15;
  box-shadow: none;
}

.layer-tag {
  position: absolute;
  transform: translate(0, -50%);
  display: inline-flex;
  align-items: center;
  gap: 8px;
  pointer-events: none;
}

.lt-line {
  width: 28px;
  height: 1px;
  background: linear-gradient(90deg, #f2dfb6 0%, rgba(212, 174, 106, 0.25) 100%);
}

.lt-box {
  padding: 4px 10px;
  border-radius: 7px;
  background: rgba(11, 16, 20, 0.86);
  border: 1px solid rgba(212, 174, 106, 0.42);
  backdrop-filter: blur(8px);
}

.lt-box strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: var(--brass-bright);
}

.lt-box span {
  display: block;
  font-size: 10px;
  color: var(--ink-muted);
}

.stage-loading-pill {
  position: absolute;
  top: 18px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 12;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 7px 16px;
  border-radius: 999px;
  background: rgba(14, 19, 24, 0.88);
  border: 1px solid var(--brass-border);
  font-size: 12.5px;
  color: var(--brass-bright);
}

.spin-ring {
  width: 13px;
  height: 13px;
  border-radius: 50%;
  border: 2px solid rgba(212, 174, 106, 0.25);
  border-top-color: var(--brass);
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.physics-legend {
  position: absolute;
  top: 16px;
  right: 16px;
  z-index: 10;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 9px 13px;
  border-radius: 10px;
  font-size: 12px;
  color: var(--xuan);
}

.leg-item {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.leg-item i {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  display: inline-block;
}
</style>
