<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { loadGlbClone } from '@/three/modelRegistry'
import type { DeconstructPartMeta, DeconstructSubjectMeta } from '@/constants/orientalTheme'

const props = withDefaults(
  defineProps<{
    subject: DeconstructSubjectMeta
    explodeAmount: number
    wireframeMode?: boolean
    highlightedOrder?: number | null
    active?: boolean
  }>(),
  {
    wireframeMode: false,
    highlightedOrder: null,
    active: true,
  },
)

const wrapEl = ref<HTMLElement | null>(null)
const canvasHostEl = ref<HTMLElement | null>(null)
const loading = ref(false)

interface ExplodeNodeRuntime {
  meta: DeconstructPartMeta
  obj: THREE.Object3D
  restPos: THREE.Vector3
  deltaVec: THREE.Vector3
  meshes: THREE.Mesh[]
  guideLine: THREE.Line
}

let renderer: THREE.WebGLRenderer | null = null
let pmrem: THREE.PMREMGenerator | null = null
let envRT: THREE.WebGLRenderTarget | null = null
let scene: THREE.Scene | null = null
let camera: THREE.PerspectiveCamera | null = null
let controls: OrbitControls | null = null
let resizeObs: ResizeObserver | null = null
let rafId = 0
let loadSeq = 0

const wireMat = new THREE.MeshBasicMaterial({
  color: 0xe6cb8e,
  wireframe: true,
  transparent: true,
  opacity: 0.72,
})
const wireHiMat = new THREE.MeshBasicMaterial({
  color: 0xffe6a6,
  wireframe: true,
})

const stageRoot = new THREE.Group()
const specimenHolder = new THREE.Group()
const guideLinesGroup = new THREE.Group()
let blueprintHaloGroup: THREE.Group | null = null
let dustPoints: THREE.Points | null = null
let currentModelRoot: THREE.Group | null = null
const partRuntimes: ExplodeNodeRuntime[] = []

let smoothExplode = 0.72
let liftWhenExploded = 0.28

function applyFrustumShift(w: number, h: number) {
  if (!camera) return
  camera.aspect = w / h
  if (w >= 980) {
    camera.setViewOffset(w, h, -Math.round(w * 0.17), 0, w, h)
  } else {
    camera.clearViewOffset()
  }
  camera.updateProjectionMatrix()
}

function applyMaterialStyles() {
  if (!currentModelRoot) return
  const wire = Boolean(props.wireframeMode)
  const hiOrder = props.highlightedOrder

  const meshOrderMap = new Map<THREE.Mesh, number>()
  for (const rt of partRuntimes) {
    for (const m of rt.meshes) {
      meshOrderMap.set(m, rt.meta.order)
    }
  }

  currentModelRoot.traverse((node) => {
    const mesh = node as THREE.Mesh
    if (!mesh.isMesh) return
    const order = meshOrderMap.get(mesh)
    const isHighlighted = hiOrder !== null && hiOrder !== undefined && order === hiOrder

    if (wire) {
      mesh.castShadow = false
      mesh.receiveShadow = false
      mesh.material = isHighlighted ? wireHiMat : wireMat
      return
    }

    const origMat = mesh.userData.origMaterial as THREE.Material | THREE.Material[] | undefined
    if (origMat) {
      mesh.material = origMat
      mesh.castShadow = true
      mesh.receiveShadow = true
      const mats = Array.isArray(origMat) ? origMat : [origMat]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std || !std.emissive) continue
        if (isHighlighted) {
          std.emissive.setHex(0x9e2c1e)
          std.emissiveIntensity = 0.65
        } else {
          std.emissive.setHex(0x000000)
          std.emissiveIntensity = 0
        }
      }
    }
  })
}

async function mountSubject(subj: DeconstructSubjectMeta) {
  if (!scene || !subj?.glbUrl) return
  const seq = ++loadSeq
  loading.value = true

  try {
    const raw = await loadGlbClone(subj.glbUrl, true)
    if (seq !== loadSeq || !scene) return

    if (currentModelRoot) {
      specimenHolder.remove(currentModelRoot)
    }
    guideLinesGroup.clear()
    partRuntimes.length = 0

    // Clone materials per mesh & stash origMaterial for lossless wireframe swaps
    raw.traverse((node) => {
      const mesh = node as THREE.Mesh
      if (!mesh.isMesh) return
      if (Array.isArray(mesh.material)) {
        mesh.material = mesh.material.map((m) => m.clone())
      } else if (mesh.material) {
        mesh.material = mesh.material.clone()
      }
      mesh.userData.origMaterial = mesh.material
    })

    const box = new THREE.Box3().setFromObject(raw)
    const size = box.getSize(new THREE.Vector3())
    const center = box.getCenter(new THREE.Vector3())
    const maxDim = Math.max(size.x, size.y, size.z, 0.45)

    // Normalize specimen to majestic ~2.65m museum centerpiece scale!
    const normScale = 2.65 / maxDim
    raw.position.x -= center.x
    raw.position.z -= center.z
    raw.position.y -= box.min.y

    const scaledWrap = new THREE.Group()
    scaledWrap.scale.setScalar(normScale)
    scaledWrap.add(raw)

    const dashMat = new THREE.LineDashedMaterial({
      color: 0xe6cb8e,
      dashSize: 0.08,
      gapSize: 0.06,
      transparent: true,
      opacity: 0.55,
    })

    for (const part of subj.parts) {
      const found = raw.getObjectByName(part.nodeName)
      if (!found) continue
      const meshes: THREE.Mesh[] = []
      found.traverse((c) => {
        if ((c as THREE.Mesh).isMesh) meshes.push(c as THREE.Mesh)
      })

      const restPos = found.position.clone()
      const deltaVec = new THREE.Vector3(
        part.delta[0] * 1.35,
        part.delta[1] * 1.35,
        part.delta[2] * 1.35,
      )

      const lineGeo = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(),
        new THREE.Vector3(),
      ])
      const guideLine = new THREE.Line(lineGeo, dashMat)
      guideLinesGroup.add(guideLine)

      partRuntimes.push({
        meta: part,
        obj: found,
        restPos,
        deltaVec,
        meshes,
        guideLine,
      })
    }

    currentModelRoot = scaledWrap
    specimenHolder.add(scaledWrap)

    liftWhenExploded = 0.34
    if (camera && controls) {
      const targetH = Math.max(0.95, size.y * normScale * 0.48)
      controls.target.set(0, targetH, 0)
      camera.position.set(3.45, targetH + 1.45, 4.05)
    }

    applyMaterialStyles()
    renderStaticFrame()
  } catch (e) {
    console.warn('[HomeDeconstructStage] Failed to load specimen:', subj.glbUrl, e)
  } finally {
    if (seq === loadSeq) {
      loading.value = false
    }
  }
}

function buildTheaterEnvironment() {
  if (!scene) return
  scene.add(stageRoot)
  stageRoot.add(specimenHolder)
  stageRoot.add(guideLinesGroup)

  // 1. 沉檀乌漆玄水镜面展台 + 二十四节气铜盘底座
  const mirrorFloor = new THREE.Mesh(
    new THREE.CircleGeometry(18, 64),
    new THREE.MeshStandardMaterial({
      color: 0x130d0a,
      roughness: 0.18,
      metalness: 0.46,
    }),
  )
  mirrorFloor.rotation.x = -Math.PI / 2
  mirrorFloor.position.y = -0.34
  mirrorFloor.receiveShadow = true
  stageRoot.add(mirrorFloor)

  loadGlbClone('/models/plinth_24_solar_terms.glb', false)
    .then((plinth) => {
      const pb = new THREE.Box3().setFromObject(plinth)
      const pc = pb.getCenter(new THREE.Vector3())
      plinth.position.set(-pc.x, -pb.max.y - 0.01, -pc.z)
      plinth.scale.set(0.68, 0.72, 0.68)
      stageRoot.add(plinth)
      renderStaticFrame()
    })
    .catch(() => {})

  // 2. 样式雷泥金经纬法轮背光环
  blueprintHaloGroup = new THREE.Group()
  blueprintHaloGroup.position.set(0, 1.38, -1.35)
  blueprintHaloGroup.rotation.x = 0.15
  blueprintHaloGroup.rotation.y = -0.24

  for (const [rIn, rOut, col, op] of [
    [2.32, 2.36, 0xe6cb8e, 0.36],
    [1.92, 1.94, 0xb83730, 0.32],
    [1.45, 1.465, 0xc59b4d, 0.24],
  ] as [number, number, number, number][]) {
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(rIn, rOut, 96),
      new THREE.MeshBasicMaterial({
        color: col,
        transparent: true,
        opacity: op,
        side: THREE.DoubleSide,
      }),
    )
    blueprintHaloGroup.add(ring)
  }

  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2
    const tick = new THREE.Mesh(
      new THREE.PlaneGeometry(0.018, i % 4 === 0 ? 0.22 : 0.1),
      new THREE.MeshBasicMaterial({
        color: 0xe6cb8e,
        transparent: true,
        opacity: i % 4 === 0 ? 0.6 : 0.3,
        side: THREE.DoubleSide,
      }),
    )
    tick.position.set(Math.cos(a) * 2.14, Math.sin(a) * 2.14, 0)
    tick.rotation.z = a - Math.PI / 2
    blueprintHaloGroup.add(tick)
  }
  stageRoot.add(blueprintHaloGroup)

  // 3. 浮金微尘
  const count = 85
  const arr = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) {
    arr[i * 3] = (Math.random() - 0.5) * 7.2
    arr[i * 3 + 1] = 0.05 + Math.random() * 3.6
    arr[i * 3 + 2] = (Math.random() - 0.5) * 6.2
  }
  const dGeo = new THREE.BufferGeometry()
  dGeo.setAttribute('position', new THREE.BufferAttribute(arr, 3))
  dustPoints = new THREE.Points(
    dGeo,
    new THREE.PointsMaterial({
      color: 0xf5d89a,
      size: 0.042,
      transparent: true,
      opacity: 0.55,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    }),
  )
  stageRoot.add(dustPoints)
}

function updateExplosionPose() {
  specimenHolder.position.y = smoothExplode * liftWhenExploded
  const normScale = currentModelRoot?.scale.x ?? 1
  for (const rt of partRuntimes) {
    rt.obj.position.set(
      rt.restPos.x + rt.deltaVec.x * smoothExplode,
      rt.restPos.y + rt.deltaVec.y * smoothExplode,
      rt.restPos.z + rt.deltaVec.z * smoothExplode,
    )

    if (smoothExplode > 0.04) {
      rt.guideLine.visible = true
      const posAttr = rt.guideLine.geometry.attributes.position
      posAttr.setXYZ(
        0,
        rt.restPos.x * normScale,
        rt.restPos.y * normScale + specimenHolder.position.y,
        rt.restPos.z * normScale,
      )
      posAttr.setXYZ(
        1,
        rt.obj.position.x * normScale,
        rt.obj.position.y * normScale + specimenHolder.position.y,
        rt.obj.position.z * normScale,
      )
      posAttr.needsUpdate = true
      rt.guideLine.computeLineDistances()
    } else {
      rt.guideLine.visible = false
    }
  }
}

function renderStaticFrame() {
  if (!renderer || !scene || !camera || !controls) return
  smoothExplode = props.explodeAmount
  updateExplosionPose()
  controls.update()
  renderer.render(scene, camera)
}

function animateLoop() {
  rafId = window.requestAnimationFrame(animateLoop)
  if (!props.active || !renderer || !scene || !camera || !controls) return

  const sec = performance.now() * 0.001
  smoothExplode += (props.explodeAmount - smoothExplode) * 0.095
  updateExplosionPose()

  if (blueprintHaloGroup) {
    blueprintHaloGroup.rotation.z = -sec * 0.05
  }
  if (dustPoints) {
    dustPoints.rotation.y = sec * 0.035
  }

  controls.update()
  renderer.render(scene, camera)
}

function handleResize() {
  if (!wrapEl.value || !renderer || !camera) return
  const w = Math.max(320, wrapEl.value.clientWidth)
  const h = Math.max(280, wrapEl.value.clientHeight)
  applyFrustumShift(w, h)
  renderer.setSize(w, h)
}

watch(
  () => props.subject.code,
  () => {
    mountSubject(props.subject)
  },
)

watch(
  () => [props.wireframeMode, props.highlightedOrder],
  () => {
    applyMaterialStyles()
  },
)

onMounted(() => {
  if (!wrapEl.value || !canvasHostEl.value) return
  const w = Math.max(320, wrapEl.value.clientWidth)
  const h = Math.max(280, wrapEl.value.clientHeight)

  scene = new THREE.Scene()
  scene.fog = new THREE.FogExp2(0x140e0b, 0.032)

  camera = new THREE.PerspectiveCamera(35, w / h, 0.08, 65)
  camera.position.set(3.45, 2.55, 4.05)
  applyFrustumShift(w, h)

  renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: true,
    powerPreference: 'high-performance',
  })
  renderer.setClearColor(0x000000, 0)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.setSize(w, h)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.15
  canvasHostEl.value.appendChild(renderer.domElement)

  pmrem = new THREE.PMREMGenerator(renderer)
  envRT = pmrem.fromScene(new RoomEnvironment(), 0.04)
  scene.environment = envRT.texture
  scene.environmentIntensity = 0.56

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.065
  controls.enableZoom = false
  controls.enablePan = false
  controls.autoRotate = true
  controls.autoRotateSpeed = 0.55
  controls.maxPolarAngle = Math.PI * 0.48
  controls.target.set(0, 1.25, 0)

  const hemi = new THREE.HemisphereLight(0xfff1da, 0x2e2017, 1.0)
  scene.add(hemi)

  const keyLight = new THREE.DirectionalLight(0xffdfab, 3.25)
  keyLight.position.set(4.8, 7.2, 5.2)
  keyLight.castShadow = true
  keyLight.shadow.mapSize.set(2048, 2048)
  keyLight.shadow.bias = -0.0004
  scene.add(keyLight)

  const crimsonRim = new THREE.DirectionalLight(0xc24232, 0.88)
  crimsonRim.position.set(-4.8, 3.2, -4.4)
  scene.add(crimsonRim)

  buildTheaterEnvironment()
  mountSubject(props.subject)

  resizeObs = new ResizeObserver(() => handleResize())
  resizeObs.observe(wrapEl.value)
  animateLoop()
})

onBeforeUnmount(() => {
  window.cancelAnimationFrame(rafId)
  resizeObs?.disconnect()
  wireMat.dispose()
  wireHiMat.dispose()
  controls?.dispose()
  envRT?.dispose()
  pmrem?.dispose()
  renderer?.dispose()
})
</script>

<template>
  <div ref="wrapEl" class="home-deconstruct-stage">
    <div ref="canvasHostEl" class="hds-canvas"></div>
    <div v-if="loading" class="hds-loading">正在升起五层样式雷三维烫样…</div>
  </div>
</template>

<style scoped>
.home-deconstruct-stage {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}
.hds-canvas {
  width: 100%;
  height: 100%;
  cursor: grab;
}
.hds-canvas:active {
  cursor: grabbing;
}
.hds-loading {
  position: absolute;
  right: 22%;
  top: 50%;
  transform: translateY(-50%);
  padding: 6px 14px;
  border-radius: 3px;
  background: rgba(24, 17, 13, 0.88);
  border: 1px solid rgba(230, 203, 142, 0.45);
  color: #f0d59c;
  font-family: var(--font-serif);
  font-size: 12px;
  pointer-events: none;
}
</style>
