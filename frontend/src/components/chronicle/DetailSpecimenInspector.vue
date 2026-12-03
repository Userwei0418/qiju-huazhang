<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { loadGlbClone } from '@/three/modelRegistry'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import type { DetailInspectionSpec, ExtractLayerKey } from '@/constants/monumentDetailCatalog'
import type { DeconstructPartMeta } from '@/constants/orientalTheme'

const props = withDefaults(
  defineProps<{
    spec: DetailInspectionSpec
    parentTitle?: string
    detailIndex?: number
    detailTotal?: number
  }>(),
  {
    parentTitle: '',
    detailIndex: 0,
    detailTotal: 1,
  },
)

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'step-detail', delta: number): void
  (e: 'ask-mentor', spec: DetailInspectionSpec): void
  (e: 'open-deconstruct', code: string): void
}>()

const stageWrapEl = ref<HTMLElement | null>(null)
const canvasHostEl = ref<HTMLElement | null>(null)
const loading = ref(false)

const explodeAmount = ref(0.46)
const wireframeMode = ref(false)
const showGhostContext = ref(true)
const autoRotate = ref(true)
const activePartOrder = ref<number | null>(null)

const isExplodable = computed(() => Boolean(props.spec.deconstructSubject?.parts?.length))
const activePartMeta = computed<DeconstructPartMeta | null>(() => {
  const parts = props.spec.deconstructSubject?.parts
  if (!parts || parts.length === 0) return null
  if (activePartOrder.value !== null) {
    return parts.find((p) => p.order === activePartOrder.value) || parts[0]
  }
  return parts[parts.length - 1]
})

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

// Dedicated non-PBR materials for ghost overlay & golden blueprint wireframe
// (swapping mesh.material avoids mutating GLTF PBR materials & eliminates WebGL2 NaN black-tiles!)
const ghostMat = new THREE.MeshBasicMaterial({
  color: 0xd4ae6a,
  wireframe: true,
  transparent: true,
  opacity: 0.16,
  depthWrite: false,
})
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
let compassGroup: THREE.Group | null = null
let dustPoints: THREE.Points | null = null
let currentModelRoot: THREE.Group | null = null
const partRuntimes: ExplodeNodeRuntime[] = []
let extractedTargetMeshes: THREE.Mesh[] = []
let extractedGhostMeshes: THREE.Mesh[] = []

let smoothExplode = 0.46
let defaultCamPos = new THREE.Vector3(3.15, 2.15, 3.65)
let defaultTarget = new THREE.Vector3(0, 1.0, 0)

function classifyMeshLayer(mesh: THREE.Object3D): ExtractLayerKey {
  let cur: THREE.Object3D | null = mesh
  while (cur) {
    const n = cur.name || ''
    if (n.startsWith('YZ_Roof')) return 'roof'
    if (n.startsWith('YZ_TimberFrame')) return 'frame'
    if (n.startsWith('YZ_Walls')) return 'wall'
    if (n.startsWith('YZ_Base')) return 'base'
    cur = cur.parent
  }
  return 'base'
}

function clearSpecimen() {
  while (specimenHolder.children.length > 0) {
    specimenHolder.remove(specimenHolder.children[0])
  }
  while (guideLinesGroup.children.length > 0) {
    guideLinesGroup.remove(guideLinesGroup.children[0])
  }
  partRuntimes.length = 0
  extractedTargetMeshes = []
  extractedGhostMeshes = []
  currentModelRoot = null
}

function cloneMaterialSafely(mat: THREE.Material): THREE.Material {
  return mat.clone()
}

function applyStyles() {
  if (!currentModelRoot) return
  const wire = wireframeMode.value

  if (props.spec.mode === 'LAYER_EXTRACT' && extractedTargetMeshes.length > 0) {
    const showGhost = showGhostContext.value
    for (const m of extractedGhostMeshes) {
      m.visible = showGhost
      m.castShadow = false
      m.receiveShadow = false
      if (showGhost) {
        m.material = ghostMat
      }
    }
    for (const m of extractedTargetMeshes) {
      m.visible = true
      m.castShadow = !wire
      m.receiveShadow = !wire
      m.material = wire ? wireMat : (m.userData.origMaterial as THREE.Material | THREE.Material[])
    }
    return
  }

  // SPECIMEN mode (with optional 5-layer part highlight)
  const hiOrder = activePartOrder.value
  const meshOrderMap = new Map<THREE.Mesh, number>()
  for (const rt of partRuntimes) {
    for (const m of rt.meshes) {
      meshOrderMap.set(m, rt.meta.order)
    }
  }

  currentModelRoot.traverse((node) => {
    const m = node as THREE.Mesh
    if (!m.isMesh) return
    const order = meshOrderMap.get(m)
    const isHighlighted = hiOrder !== null && order === hiOrder

    if (wire) {
      m.castShadow = false
      m.receiveShadow = false
      m.material = isHighlighted ? wireHiMat : wireMat
      return
    }

    const origMat = m.userData.origMaterial as THREE.Material | THREE.Material[] | undefined
    if (origMat) {
      m.material = origMat
      m.castShadow = true
      m.receiveShadow = true
      const mats = Array.isArray(origMat) ? origMat : [origMat]
      for (const mat of mats) {
        const std = mat as THREE.MeshStandardMaterial
        if (!std || !std.emissive) continue
        if (isHighlighted) {
          std.emissive.setHex(0xa82e20)
          std.emissiveIntensity = 0.65
        } else {
          std.emissive.setHex(0x000000)
          std.emissiveIntensity = 0
        }
      }
    }
  })
}

async function mountSpec(spec: DetailInspectionSpec) {
  if (!scene) return
  const seq = ++loadSeq
  loading.value = true
  activePartOrder.value = null
  wireframeMode.value = false
  explodeAmount.value = spec.deconstructSubject ? 0.48 : 0
  smoothExplode = explodeAmount.value

  try {
    const versionedUrl = spec.glbUrl.includes('?') ? spec.glbUrl : `${spec.glbUrl}?v=3`
    const raw = await loadGlbClone(versionedUrl, true)
    if (seq !== loadSeq || !scene) return

    clearSpecimen()

    // Ensure unique cloned materials & stash origMaterial so ghost/wireframe swaps are instant & lossless
    raw.traverse((node) => {
      const mesh = node as THREE.Mesh
      if (!mesh.isMesh) return
      mesh.castShadow = true
      mesh.receiveShadow = true
      if (Array.isArray(mesh.material)) {
        mesh.material = mesh.material.map(cloneMaterialSafely)
      } else if (mesh.material) {
        mesh.material = cloneMaterialSafely(mesh.material)
      }
      mesh.userData.origMaterial = mesh.material
    })

    const box = new THREE.Box3().setFromObject(raw)
    const size = box.getSize(new THREE.Vector3())
    const center = box.getCenter(new THREE.Vector3())
    const maxDim = Math.max(size.x, size.y, size.z, 0.4)
    const normScale = (spec.mode === 'LAYER_EXTRACT' ? 3.25 : 2.35) / maxDim

    const scaledWrap = new THREE.Group()
    raw.position.set(-center.x, -box.min.y, -center.z)
    scaledWrap.add(raw)
    scaledWrap.scale.setScalar(normScale)

    // Bind explodable parts if this is a DECONSTRUCT_SUBJECTS specimen
    if (spec.deconstructSubject && spec.deconstructSubject.parts.length > 0) {
      const dashMat = new THREE.LineDashedMaterial({
        color: 0xe6cb8e,
        dashSize: 0.08,
        gapSize: 0.06,
        transparent: true,
        opacity: 0.56,
      })

      for (const part of spec.deconstructSubject.parts) {
        let found: THREE.Object3D | null = null
        raw.traverse((n) => {
          if (!found && n.name === part.nodeName) found = n
        })
        if (!found) continue
        const foundObj = found as THREE.Object3D
        const meshes: THREE.Mesh[] = []
        foundObj.traverse((n) => {
          const m = n as THREE.Mesh
          if (m.isMesh) meshes.push(m)
        })
        const lineGeo = new THREE.BufferGeometry().setFromPoints([
          new THREE.Vector3(),
          new THREE.Vector3(),
        ])
        const guideLine = new THREE.Line(lineGeo, dashMat)
        guideLinesGroup.add(guideLine)
        partRuntimes.push({
          meta: part,
          obj: foundObj,
          restPos: foundObj.position.clone(),
          deltaVec: new THREE.Vector3(
            part.delta[0] * 1.25,
            part.delta[1] * 1.25,
            part.delta[2] * 1.25,
          ),
          meshes,
          guideLine,
        })
      }
    }

    // Bind structural layer extraction when mode === 'LAYER_EXTRACT'
    if (spec.mode === 'LAYER_EXTRACT' && spec.extractLayer) {
      const targetLayer = spec.extractLayer
      const targetList: THREE.Mesh[] = []
      const ghostList: THREE.Mesh[] = []
      raw.traverse((node) => {
        const m = node as THREE.Mesh
        if (!m.isMesh) return
        if (classifyMeshLayer(m) === targetLayer) {
          targetList.push(m)
        } else {
          ghostList.push(m)
        }
      })
      if (targetList.length > 0) {
        extractedTargetMeshes = targetList
        extractedGhostMeshes = ghostList
      }
    }

    currentModelRoot = scaledWrap
    specimenHolder.add(scaledWrap)

    // Compute focused framing box (tight around extracted layer if applicable!)
    scaledWrap.updateMatrixWorld(true)
    const focusBox = new THREE.Box3()
    if (extractedTargetMeshes.length > 0) {
      for (const m of extractedTargetMeshes) {
        focusBox.expandByObject(m)
      }
    } else {
      focusBox.setFromObject(scaledWrap)
    }
    const fCenter = focusBox.getCenter(new THREE.Vector3())
    const fSize = focusBox.getSize(new THREE.Vector3())
    const fSpan = Math.max(fSize.x, fSize.y, fSize.z, 1.2)

    defaultTarget = new THREE.Vector3(fCenter.x, Math.max(0.45, fCenter.y), fCenter.z)
    defaultCamPos = new THREE.Vector3(
      defaultTarget.x + fSpan * 1.12,
      defaultTarget.y + fSpan * 0.62,
      defaultTarget.z + fSpan * 1.32,
    )

    if (camera && controls) {
      controls.target.copy(defaultTarget)
      camera.position.copy(defaultCamPos)
      controls.update()
    }

    applyStyles()
  } catch (err) {
    console.warn('[DetailSpecimenInspector] Load failed:', spec.glbUrl, err)
  } finally {
    if (seq === loadSeq) {
      loading.value = false
    }
  }
}

function resetView() {
  if (!camera || !controls) return
  controls.target.copy(defaultTarget)
  camera.position.copy(defaultCamPos)
  controls.update()
}

function buildStageEnvironment() {
  if (!scene) return
  scene.add(stageRoot)
  stageRoot.add(specimenHolder)
  stageRoot.add(guideLinesGroup)

  const floor = new THREE.Mesh(
    new THREE.CircleGeometry(14, 64),
    new THREE.MeshStandardMaterial({
      color: 0x130d0a,
      roughness: 0.22,
      metalness: 0.44,
    }),
  )
  floor.rotation.x = -Math.PI / 2
  floor.position.y = -0.02
  floor.receiveShadow = true
  stageRoot.add(floor)

  // Gilt architectural compass dial beneath the isolated detail
  compassGroup = new THREE.Group()
  compassGroup.position.y = 0.004
  for (const [rIn, rOut, col, op] of [
    [2.15, 2.18, 0xe6cb8e, 0.42],
    [1.72, 1.735, 0xb83730, 0.36],
    [1.18, 1.195, 0xc59b4d, 0.24],
  ] as [number, number, number, number][]) {
    const ringGeo = new THREE.RingGeometry(rIn, rOut, 96)
    ringGeo.rotateX(-Math.PI / 2)
    const ring = new THREE.Mesh(
      ringGeo,
      new THREE.MeshBasicMaterial({
        color: col,
        transparent: true,
        opacity: op,
        side: THREE.DoubleSide,
      }),
    )
    compassGroup.add(ring)
  }
  for (let i = 0; i < 24; i++) {
    const ang = (i / 24) * Math.PI * 2
    const tick = new THREE.Mesh(
      new THREE.PlaneGeometry(0.014, i % 6 === 0 ? 0.16 : 0.08),
      new THREE.MeshBasicMaterial({
        color: 0xe6cb8e,
        transparent: true,
        opacity: i % 6 === 0 ? 0.65 : 0.28,
        side: THREE.DoubleSide,
      }),
    )
    tick.rotation.x = -Math.PI / 2
    tick.rotation.z = -ang
    tick.position.set(Math.cos(ang) * 1.94, 0.002, Math.sin(ang) * 1.94)
    compassGroup.add(tick)
  }
  stageRoot.add(compassGroup)

  const count = 64
  const arr = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) {
    arr[i * 3] = (Math.random() - 0.5) * 6.0
    arr[i * 3 + 1] = 0.15 + Math.random() * 3.4
    arr[i * 3 + 2] = (Math.random() - 0.5) * 6.0
  }
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('position', new THREE.BufferAttribute(arr, 3))
  dustPoints = new THREE.Points(
    geo,
    new THREE.PointsMaterial({
      color: 0xf4d99b,
      size: 0.036,
      transparent: true,
      opacity: 0.48,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    }),
  )
  stageRoot.add(dustPoints)
}

function animateLoop() {
  rafId = window.requestAnimationFrame(animateLoop)
  if (!renderer || !scene || !camera || !controls) return

  const sec = performance.now() * 0.001
  if (partRuntimes.length > 0) {
    smoothExplode += (explodeAmount.value - smoothExplode) * 0.1
    specimenHolder.position.y = smoothExplode * 0.24
    const normScale = currentModelRoot?.scale.x ?? 1
    for (const rt of partRuntimes) {
      rt.obj.position.set(
        rt.restPos.x + rt.deltaVec.x * smoothExplode,
        rt.restPos.y + rt.deltaVec.y * smoothExplode,
        rt.restPos.z + rt.deltaVec.z * smoothExplode,
      )
      if (smoothExplode > 0.04) {
        rt.guideLine.visible = true
        const pos = rt.guideLine.geometry.attributes.position
        pos.setXYZ(
          0,
          rt.restPos.x * normScale,
          rt.restPos.y * normScale + specimenHolder.position.y,
          rt.restPos.z * normScale,
        )
        pos.setXYZ(
          1,
          rt.obj.position.x * normScale,
          rt.obj.position.y * normScale + specimenHolder.position.y,
          rt.obj.position.z * normScale,
        )
        pos.needsUpdate = true
        rt.guideLine.computeLineDistances()
      } else {
        rt.guideLine.visible = false
      }
    }
  } else {
    specimenHolder.position.y = 0
  }

  if (compassGroup) compassGroup.rotation.y = sec * 0.04
  if (dustPoints) dustPoints.rotation.y = -sec * 0.03

  controls.autoRotate = autoRotate.value
  controls.update()
  renderer.render(scene, camera)
}

function handleResize() {
  if (!stageWrapEl.value || !renderer || !camera) return
  const w = Math.max(280, stageWrapEl.value.clientWidth)
  const h = Math.max(260, stageWrapEl.value.clientHeight)
  camera.aspect = w / h
  camera.updateProjectionMatrix()
  renderer.setSize(w, h)
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape') {
    emit('close')
  } else if (e.key === 'ArrowRight' && props.detailTotal > 1) {
    emit('step-detail', 1)
  } else if (e.key === 'ArrowLeft' && props.detailTotal > 1) {
    emit('step-detail', -1)
  }
}

watch(
  () => props.spec.id,
  () => {
    mountSpec(props.spec)
  },
)

watch([wireframeMode, showGhostContext, activePartOrder], () => {
  applyStyles()
})

onMounted(() => {
  if (!stageWrapEl.value || !canvasHostEl.value) return
  const w = Math.max(280, stageWrapEl.value.clientWidth)
  const h = Math.max(260, stageWrapEl.value.clientHeight)

  scene = new THREE.Scene()
  scene.background = new THREE.Color('#16100d')
  scene.fog = new THREE.FogExp2(0x16100d, 0.025)

  camera = new THREE.PerspectiveCamera(34, w / h, 0.06, 65)
  camera.position.copy(defaultCamPos)

  renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: false,
    powerPreference: 'high-performance',
  })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.setSize(w, h)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.2
  canvasHostEl.value.appendChild(renderer.domElement)

  pmrem = new THREE.PMREMGenerator(renderer)
  envRT = pmrem.fromScene(new RoomEnvironment(), 0.04)
  scene.environment = envRT.texture
  scene.environmentIntensity = 0.62

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.065
  controls.enableZoom = true
  controls.enablePan = false
  controls.minDistance = 1.35
  controls.maxDistance = 11.5
  controls.autoRotate = autoRotate.value
  controls.autoRotateSpeed = 0.65
  controls.maxPolarAngle = Math.PI * 0.49
  controls.target.copy(defaultTarget)

  scene.add(new THREE.HemisphereLight(0xfff1dc, 0x2b1e16, 1.05))

  const keyLight = new THREE.DirectionalLight(0xffe1b0, 3.2)
  keyLight.position.set(4.6, 6.8, 5.2)
  keyLight.castShadow = true
  keyLight.shadow.mapSize.set(2048, 2048)
  keyLight.shadow.bias = -0.0004
  scene.add(keyLight)

  const rimLight = new THREE.DirectionalLight(0xc94a38, 0.92)
  rimLight.position.set(-4.5, 3.0, -4.2)
  scene.add(rimLight)

  buildStageEnvironment()
  mountSpec(props.spec)

  resizeObs = new ResizeObserver(() => handleResize())
  resizeObs.observe(stageWrapEl.value)
  window.addEventListener('keydown', handleKeydown)
  animateLoop()
})

onBeforeUnmount(() => {
  window.cancelAnimationFrame(rafId)
  window.removeEventListener('keydown', handleKeydown)
  resizeObs?.disconnect()
  ghostMat.dispose()
  wireMat.dispose()
  wireHiMat.dispose()
  controls?.dispose()
  envRT?.dispose()
  pmrem?.dispose()
  renderer?.dispose()
})
</script>

<template>
  <div class="detail-inspector-overlay" role="dialog" aria-modal="true" :aria-label="spec.title">
    <div class="inspector-shell">
      <!-- 左侧 60%：独立三维细部观摩聚光台 -->
      <section ref="stageWrapEl" class="inspector-stage-pane">
        <div ref="canvasHostEl" class="inspector-canvas"></div>

        <!-- 左上角轻盈返回与定位眉标 -->
        <div class="stage-top-bar">
          <button type="button" class="back-hall-btn" @click="emit('close')">
            <span>← 返回整殿全景</span>
          </button>
          <span v-if="parentTitle" class="parent-crumb">{{ parentTitle }}</span>
        </div>

        <div v-if="loading" class="stage-loading-badge">正在单独调取细部三维建模…</div>

        <!-- 底部极简控台：离合滑轨 / 虚影对照 / 金线白描 / 复位 -->
        <div class="stage-control-dock">
          <label v-if="isExplodable" class="dock-slider-wrap">
            <span>榫卯离合 {{ Math.round(explodeAmount * 100) }}%</span>
            <input
              v-model.number="explodeAmount"
              type="range"
              min="0"
              max="1"
              step="0.01"
              class="gilt-slider"
              aria-label="构件爆炸离合"
            />
          </label>

          <button
            v-if="spec.mode === 'LAYER_EXTRACT'"
            type="button"
            class="dock-btn"
            :class="{ active: showGhostContext }"
            @click="showGhostContext = !showGhostContext"
          >
            <OrientalIcon name="layers" :size="13" />
            <span>{{ showGhostContext ? '虚影对照：开' : '纯净独览该层' }}</span>
          </button>

          <button
            type="button"
            class="dock-btn"
            :class="{ active: wireframeMode }"
            @click="wireframeMode = !wireframeMode"
          >
            <OrientalIcon name="spark" :size="13" />
            <span>金线白描</span>
          </button>

          <button
            type="button"
            class="dock-btn"
            :class="{ active: autoRotate }"
            @click="autoRotate = !autoRotate"
          >
            <OrientalIcon name="orbit" :size="13" />
            <span>{{ autoRotate ? '环视中' : '环视' }}</span>
          </button>

          <button type="button" class="dock-btn" @click="resetView">
            <OrientalIcon name="target" :size="13" />
            <span>复位</span>
          </button>
        </div>
      </section>

      <!-- 右侧 40%：无框博物馆级细部匠心讲义 -->
      <aside class="inspector-monograph-pane">
        <div class="mono-header">
          <div class="mono-seals">
            <span class="cinnabar-seal">{{ spec.modeLabel }}</span>
            <span class="mono-badge">{{ spec.badge }}</span>
          </div>

          <div class="mono-nav-actions">
            <template v-if="detailTotal > 1">
              <button
                type="button"
                class="nav-step-btn"
                title="上一细部 (←)"
                @click="emit('step-detail', -1)"
              >
                ◀
              </button>
              <span class="nav-index">{{ detailIndex + 1 }} / {{ detailTotal }}</span>
              <button
                type="button"
                class="nav-step-btn"
                title="下一细部 (→)"
                @click="emit('step-detail', 1)"
              >
                ▶
              </button>
            </template>
            <button type="button" class="mono-close-btn" title="关闭 (ESC)" @click="emit('close')">
              ✕
            </button>
          </div>
        </div>

        <div class="mono-scroll-body">
          <h2 class="mono-title">{{ spec.title }}</h2>
          <p class="mono-subtitle">{{ spec.subtitle }}</p>
          <p class="mono-summary">{{ spec.summary }}</p>

          <!-- 若为多构件可拆解专器：提供交互式逐层点亮名录 -->
          <section v-if="spec.deconstructSubject" class="mono-section">
            <div class="ms-label">构件分层解剖（悬停点亮左侧三维对应木骨）</div>
            <div class="parts-hairline-list" @mouseleave="activePartOrder = null">
              <button
                v-for="part in spec.deconstructSubject.parts"
                :key="part.nodeName"
                type="button"
                class="part-row"
                :class="{ active: activePartOrder === part.order }"
                @mouseenter="activePartOrder = part.order"
                @focus="activePartOrder = part.order"
                @click="activePartOrder = activePartOrder === part.order ? null : part.order"
              >
                <span class="pr-tag">{{ part.shortTag }}</span>
                <span class="pr-title">{{ part.title }}</span>
              </button>
            </div>
            <p v-if="activePartMeta" class="active-part-note">
              <strong>{{ activePartMeta.shortTag }}：</strong>{{ activePartMeta.desc }}
            </p>
          </section>

          <!-- 一、构造与力学解密 -->
          <section class="mono-section">
            <div class="ms-label">壹 · {{ spec.mechanicsTitle }}</div>
            <p class="ms-text">{{ spec.mechanicsNote }}</p>
          </section>

          <!-- 二、典籍出处考证 -->
          <section class="mono-section">
            <div class="ms-label">贰 · 营造典籍考证</div>
            <blockquote class="canon-blockquote">
              <p>{{ spec.treatiseQuote }}</p>
              <footer>—— {{ spec.treatiseCite }}</footer>
            </blockquote>
          </section>

          <!-- 三、由殿入室 · 当代转译 -->
          <section class="mono-section">
            <div class="ms-label">叁 · 由殿入室 · 今居转译</div>
            <p class="ms-text">{{ spec.interiorEcho }}</p>
          </section>
        </div>

        <!-- 底部极简延展操作 -->
        <div class="mono-footer">
          <button type="button" class="mono-cta primary" @click="emit('ask-mentor', spec)">
            <OrientalIcon name="scroll" :size="14" />
            <span>请营造司南细讲此构件</span>
          </button>
          <button
            v-if="spec.deconstructCode"
            type="button"
            class="mono-cta secondary"
            @click="emit('open-deconstruct', spec.deconstructCode)"
          >
            <OrientalIcon name="mortise" :size="14" />
            <span>进入五层鲁班拼装台 →</span>
          </button>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.detail-inspector-overlay {
  position: fixed;
  top: var(--header-height);
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 65;
  background: rgba(14, 10, 8, 0.94);
  backdrop-filter: blur(22px);
  display: flex;
}

.inspector-shell {
  width: 100%;
  height: 100%;
  display: grid;
  grid-template-columns: 1.42fr 1fr;
}

/* 左侧独立三维观摩台 */
.inspector-stage-pane {
  position: relative;
  height: 100%;
  overflow: hidden;
  background:
    radial-gradient(circle at 50% 44%, rgba(164, 118, 48, 0.16) 0%, rgba(20, 14, 11, 0.94) 62%, #110b09 100%);
  border-right: 1px solid rgba(214, 178, 106, 0.24);
}

.inspector-canvas {
  width: 100%;
  height: 100%;
  cursor: grab;
}
.inspector-canvas:active {
  cursor: grabbing;
}

.stage-top-bar {
  position: absolute;
  top: 20px;
  left: 26px;
  right: 26px;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  pointer-events: none;
}

.back-hall-btn {
  pointer-events: auto;
  padding: 7px 14px;
  border-radius: 3px;
  border: 1px solid rgba(230, 203, 142, 0.44);
  background: rgba(20, 14, 11, 0.82);
  color: #f6e7c7;
  font-family: var(--font-serif);
  font-size: 12.5px;
  letter-spacing: 0.08em;
  cursor: pointer;
  transition: all 0.2s ease;
}
.back-hall-btn:hover {
  background: #8b221d;
  border-color: #ffe3a8;
  color: #fff8eb;
}

.parent-crumb {
  font-family: var(--font-serif);
  font-size: 12px;
  letter-spacing: 0.12em;
  color: rgba(230, 203, 142, 0.72);
}

.stage-loading-badge {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  padding: 8px 16px;
  border-radius: 3px;
  background: rgba(20, 14, 11, 0.88);
  border: 1px solid rgba(230, 203, 142, 0.42);
  color: #f0d59c;
  font-family: var(--font-serif);
  font-size: 12.5px;
  pointer-events: none;
}

.stage-control-dock {
  position: absolute;
  left: 50%;
  bottom: 22px;
  transform: translateX(-50%);
  z-index: 10;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 14px;
  border-radius: 3px;
  background: rgba(18, 13, 10, 0.86);
  border: 1px solid rgba(214, 178, 106, 0.32);
  backdrop-filter: blur(14px);
  max-width: calc(100% - 40px);
}

.dock-slider-wrap {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding-right: 10px;
  border-right: 1px solid rgba(214, 178, 106, 0.24);
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: #ebd098;
  white-space: nowrap;
}

.gilt-slider {
  width: 116px;
  height: 3px;
  appearance: none;
  -webkit-appearance: none;
  background: linear-gradient(90deg, #8b221d 0%, #e6cb8e 100%);
  border-radius: 2px;
  cursor: pointer;
}
.gilt-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 12px;
  height: 12px;
  transform: rotate(45deg);
  background: #f8e5b8;
  border: 1.5px solid #8b221d;
  cursor: pointer;
}

.dock-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.28);
  background: transparent;
  color: #dfd1ba;
  font-family: var(--font-serif);
  font-size: 11.5px;
  white-space: nowrap;
  cursor: pointer;
  transition: all 0.18s ease;
}
.dock-btn:hover {
  border-color: #e6cb8e;
  color: #fff6e5;
}
.dock-btn.active {
  background: linear-gradient(180deg, #96241f 0%, #641512 100%);
  border-color: #f4d89e;
  color: #fff8eb;
}

/* 右侧无框博物馆级讲义 */
.inspector-monograph-pane {
  height: 100%;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding: 24px 36px 22px;
  background: linear-gradient(180deg, #17110e 0%, #130e0b 100%);
  color: #f4ecdc;
}

.mono-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-bottom: 14px;
  border-bottom: 1px solid rgba(214, 178, 106, 0.22);
}

.mono-seals {
  display: flex;
  align-items: center;
  gap: 10px;
}

.mono-badge {
  font-family: var(--font-serif);
  font-size: 12px;
  letter-spacing: 0.14em;
  color: #dfc084;
}

.mono-nav-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}

.nav-step-btn,
.mono-close-btn {
  width: 28px;
  height: 28px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.32);
  background: rgba(30, 21, 17, 0.72);
  color: #ebd3a3;
  font-size: 11px;
  cursor: pointer;
  transition: all 0.18s ease;
}
.nav-step-btn:hover,
.mono-close-btn:hover {
  background: #8b221d;
  border-color: #f6e0ae;
  color: #fff8eb;
}
.nav-index {
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: #bcae98;
  padding: 0 4px;
}

.mono-scroll-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 18px 4px 18px 0;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.mono-title {
  font-family: var(--font-serif);
  font-size: clamp(22px, 2.2vw, 30px);
  font-weight: 700;
  line-height: 1.24;
  letter-spacing: 0.06em;
  background: linear-gradient(180deg, #fff9ed 0%, #ebd6ae 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.mono-subtitle {
  margin-top: -10px;
  font-family: var(--font-serif);
  font-size: 12.5px;
  letter-spacing: 0.08em;
  color: #d6b67a;
}

.mono-summary {
  font-size: 13.4px;
  line-height: 1.82;
  color: #ded1bc;
}

.mono-section {
  padding-top: 14px;
  border-top: 1px solid rgba(214, 178, 106, 0.18);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ms-label {
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.16em;
  color: #e6c688;
}

.ms-text {
  font-size: 12.8px;
  line-height: 1.78;
  color: #c8b9a3;
}

.canon-blockquote {
  margin: 0;
  padding: 8px 0 8px 14px;
  border-left: 2px solid #b83730;
}
.canon-blockquote p {
  font-family: var(--font-serif);
  font-size: 14px;
  line-height: 1.7;
  color: #f6ebd6;
  letter-spacing: 0.04em;
}
.canon-blockquote footer {
  margin-top: 5px;
  font-size: 11.4px;
  color: #a99880;
}

.parts-hairline-list {
  display: flex;
  flex-direction: column;
  border-top: 1px solid rgba(214, 178, 106, 0.22);
}

.part-row {
  display: grid;
  grid-template-columns: 146px 1fr;
  gap: 8px;
  align-items: center;
  padding: 6px 8px;
  background: transparent;
  border: none;
  border-bottom: 1px solid rgba(214, 178, 106, 0.14);
  text-align: left;
  cursor: pointer;
  transition: all 0.2s ease;
}
.part-row:hover,
.part-row.active {
  background: linear-gradient(90deg, rgba(152, 38, 33, 0.26) 0%, transparent 100%);
  padding-left: 12px;
}
.pr-tag {
  font-family: var(--font-serif);
  font-size: 11.8px;
  font-weight: 700;
  color: #ebd098;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.pr-title {
  font-size: 11.6px;
  color: #bfb09a;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.part-row:hover .pr-title,
.part-row.active .pr-title {
  color: #f5e8cf;
}

.active-part-note {
  font-size: 12px;
  line-height: 1.64;
  color: #d6c8b2;
  padding-left: 10px;
  border-left: 2px solid rgba(230, 203, 142, 0.45);
}
.active-part-note strong {
  color: #f4d89e;
  font-family: var(--font-serif);
}

.mono-footer {
  padding-top: 14px;
  border-top: 1px solid rgba(214, 178, 106, 0.22);
  display: flex;
  gap: 10px;
}

.mono-cta {
  flex: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  padding: 9px 12px;
  border-radius: 3px;
  font-family: var(--font-serif);
  font-size: 12.2px;
  font-weight: 700;
  letter-spacing: 0.06em;
  cursor: pointer;
  transition: all 0.2s ease;
}
.mono-cta.primary {
  background: linear-gradient(180deg, #982621 0%, #681613 100%);
  border: 1px solid rgba(240, 213, 156, 0.56);
  color: #fff6e8;
}
.mono-cta.primary:hover {
  border-color: #ffe4ab;
  box-shadow: 0 6px 20px rgba(152, 38, 33, 0.45);
}
.mono-cta.secondary {
  background: transparent;
  border: 1px solid rgba(214, 178, 106, 0.42);
  color: #ecd4a2;
}
.mono-cta.secondary:hover {
  background: rgba(214, 178, 106, 0.14);
  border-color: #ffe3aa;
  color: #fff8eb;
}

@media (max-width: 1024px) {
  .inspector-shell {
    grid-template-columns: 1fr;
    grid-template-rows: 48% 52%;
  }
  .inspector-stage-pane {
    border-right: none;
    border-bottom: 1px solid rgba(214, 178, 106, 0.24);
  }
  .inspector-monograph-pane {
    padding: 16px 20px;
  }
}
</style>
