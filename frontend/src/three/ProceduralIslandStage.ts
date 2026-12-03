import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import type {
  ArtifactDto,
  IslandItemPlacement,
  IslandSceneJson,
  OpeningType,
  WallOpening,
} from '@/types/api'
import {
  formatShichen,
  getSolarDeclination,
  PALETTES,
} from '@/constants/orientalTheme'
import { loadGlbClone, resolveModelSpec } from './modelRegistry'
import { getFloorPlankTexture } from './proceduralTextures'

export interface SolarTelemetryInfo {
  elevationDeg: number
  isNight: boolean
  shichenText: string
  telemetryText: string
}

export interface IslandStageOptions {
  container: HTMLElement
  interactive?: boolean
  autoRotate?: boolean
  enableZoom?: boolean
  frustumShiftX?: number
  transparentBg?: boolean
  shadowMapSize?: number
  onSelectItem?: (uid: string | null) => void
  onMoveItem?: (uid: string, x: number, z: number, rotY?: number) => void
  onCollisionsChange?: (collidingUids: string[]) => void
  onSolarTelemetry?: (info: SolarTelemetryInfo) => void
}

interface WallRuntime {
  index: number
  p0: THREE.Vector2
  p1: THREE.Vector2
  midpoint: THREE.Vector3
  inwardNormal: THREE.Vector2
  length: number
  group: THREE.Group
  scalableBody: THREE.Group
  cutawayCap: THREE.Mesh
  windowHolder: THREE.Group | null
  windowBaseCenterY: number
  courtyardHolder: THREE.Group | null
  bambooStalks: THREE.Object3D[]
  currentHeight: number
  targetHeight: number
}

interface ItemRuntime {
  uid: string
  code: string
  root: THREE.Group
  bbox: [number, number, number]
  tabletopY?: number
  isTabletopProp?: boolean
  isWallMount?: boolean
  isFloorRug?: boolean
  isNightLamp?: boolean
  lampHeightY?: number
  hostWallIndex: number | null
  warmGlowMaterials: THREE.MeshStandardMaterial[]
  allMaterials: THREE.MeshStandardMaterial[]
  baseEmissiveHex: Map<THREE.MeshStandardMaterial, number>
  colliding: boolean
}

interface ActiveTween {
  obj: THREE.Object3D
  startPos: THREE.Vector3
  endPos: THREE.Vector3
  startRotY: number
  endRotY: number
  elapsed: number
  duration: number
}

const FLOOR_TOP_Y = 0.08
const RUG_Y = 0.082
const WALL_SCROLL_Y = 1.72
const FULL_WALL_H = 2.90
const DUCK_WALL_H = 0.24
const WALL_THICK = 0.15

function isPointInPolygon2D(px: number, pz: number, poly: [number, number][]): boolean {
  let inside = false
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0]
    const zi = poly[i][1]
    const xj = poly[j][0]
    const zj = poly[j][1]
    const intersect = zi > pz !== zj > pz && px < ((xj - xi) * (pz - zi)) / (zj - zi + 1e-12) + xi
    if (intersect) inside = !inside
  }
  return inside
}

export class ProceduralIslandStage {
  private container: HTMLElement
  private options: IslandStageOptions
  private renderer: THREE.WebGLRenderer
  private scene: THREE.Scene
  private camera: THREE.PerspectiveCamera
  private controls: OrbitControls
  private pmrem: THREE.PMREMGenerator
  private roomEnvTex: THREE.Texture

  private sunLight: THREE.DirectionalLight
  private manzhouRoseLight: THREE.SpotLight
  private manzhouSapphireLight: THREE.SpotLight
  private hemiLight: THREE.HemisphereLight
  private lampLight: THREE.PointLight
  private rimLight: THREE.SpotLight

  private archGroup = new THREE.Group()
  private itemsGroup = new THREE.Group()
  private plinthGroup = new THREE.Group()
  private compassPointerRing: THREE.Object3D | null = null
  private selectionRing: THREE.Mesh

  private wallRuntimes: WallRuntime[] = []
  private itemRuntimes = new Map<string, ItemRuntime>()
  private pendingItemLoads = new Set<string>()
  private activeTweens: ActiveTween[] = []
  private camTween: {
    startPos: THREE.Vector3
    endPos: THREE.Vector3
    startTarget: THREE.Vector3
    endTarget: THREE.Vector3
    elapsed: number
    duration: number
  } | null = null

  private wallPrimaryMat: THREE.MeshStandardMaterial
  private wallSecondaryMat: THREE.MeshStandardMaterial
  private wallCapMat: THREE.MeshStandardMaterial
  private floorMat: THREE.MeshStandardMaterial
  private rugMat: THREE.MeshStandardMaterial
  private woodTrimMat: THREE.MeshStandardMaterial
  private stoneMat: THREE.MeshStandardMaterial
  private bambooCulmMat: THREE.MeshStandardMaterial
  private bambooLeafMat: THREE.MeshStandardMaterial

  private currentArchHash = ''
  private currentPalette = 'tianqing'
  private currentSolarTerm = '春分'
  private currentSolarHour = 15.5
  private currentWalls: [number, number][] = []
  private hasManzhouWindow = false
  private selectedUid: string | null = null
  private artifactLookup = new Map<string, ArtifactDto>()

  public autoCutaway = true
  public autoPlaySun = false

  private raycaster = new THREE.Raycaster()
  private groundPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -FLOOR_TOP_Y)
  private draggingUid: string | null = null
  private dragOffset = new THREE.Vector3()
  private pointerDownClient = new THREE.Vector2()

  private clock = new THREE.Clock()
  private rafId = 0
  private resizeObserver: ResizeObserver
  private disposed = false
  private paused = false

  constructor(options: IslandStageOptions) {
    this.options = options
    this.container = options.container

    const width = Math.max(100, this.container.clientWidth)
    const height = Math.max(100, this.container.clientHeight)

    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    })
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    this.renderer.setSize(width, height)
    this.renderer.shadowMap.enabled = true
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping
    this.renderer.toneMappingExposure = 1.08
    this.container.appendChild(this.renderer.domElement)

    this.scene = new THREE.Scene()
    if (options.transparentBg) {
      this.renderer.setClearColor(0x000000, 0)
      this.scene.background = null
    } else {
      this.scene.background = new THREE.Color('#191411')
      this.scene.fog = new THREE.FogExp2('#191411', 0.02)
    }

    this.pmrem = new THREE.PMREMGenerator(this.renderer)
    this.roomEnvTex = this.pmrem.fromScene(new RoomEnvironment(), 0.04).texture
    this.scene.environment = this.roomEnvTex
    this.scene.environmentIntensity = 0.44

    this.camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 85)
    this.camera.position.set(6.4, 5.0, 7.6)
    this.applyCameraProjection(width, height)

    this.controls = new OrbitControls(this.camera, this.renderer.domElement)
    this.controls.enableDamping = true
    this.controls.dampingFactor = 0.065
    this.controls.enableZoom = options.enableZoom !== false
    this.controls.target.set(0, 0.92, 0)
    this.controls.minDistance = 2.2
    this.controls.maxDistance = 18.0
    this.controls.maxPolarAngle = Math.PI * 0.485
    this.controls.autoRotate = Boolean(options.autoRotate)
    this.controls.autoRotateSpeed = 0.62

    const shadowRes = options.shadowMapSize ?? 2048
    this.sunLight = new THREE.DirectionalLight(0xffe4b8, 3.6)
    this.sunLight.castShadow = true
    this.sunLight.shadow.mapSize.set(shadowRes, shadowRes)
    this.sunLight.shadow.camera.near = 0.8
    this.sunLight.shadow.camera.far = 26.0
    const dCam = 5.6
    this.sunLight.shadow.camera.left = -dCam
    this.sunLight.shadow.camera.right = dCam
    this.sunLight.shadow.camera.top = dCam
    this.sunLight.shadow.camera.bottom = -dCam
    this.sunLight.shadow.bias = -0.0004
    this.sunLight.shadow.normalBias = 0.014
    this.scene.add(this.sunLight)
    this.scene.add(this.sunLight.target)
    this.sunLight.target.position.set(0, 0.5, 0)

    // Jewel-toned stained glass accent lights when win_guang_manzhou is active!
    this.manzhouRoseLight = new THREE.SpotLight(0xff6b57, 0, 7.5, Math.PI * 0.22, 0.75, 1.2)
    this.manzhouRoseLight.position.set(-3.2, 2.2, -0.4)
    this.scene.add(this.manzhouRoseLight)
    this.scene.add(this.manzhouRoseLight.target)
    this.manzhouRoseLight.target.position.set(-0.3, 0.1, -0.2)

    this.manzhouSapphireLight = new THREE.SpotLight(0x5da4ff, 0, 7.5, Math.PI * 0.2, 0.8, 1.2)
    this.manzhouSapphireLight.position.set(-3.2, 2.1, 0.45)
    this.scene.add(this.manzhouSapphireLight)
    this.scene.add(this.manzhouSapphireLight.target)
    this.manzhouSapphireLight.target.position.set(-0.25, 0.1, 0.45)

    this.hemiLight = new THREE.HemisphereLight(0xd6e6ff, 0x3b2c20, 0.58)
    this.scene.add(this.hemiLight)

    this.lampLight = new THREE.PointLight(0xff9d42, 0.5, 6.5, 1.5)
    this.lampLight.position.set(-1.5, 1.35, -1.2)
    this.lampLight.castShadow = true
    this.lampLight.shadow.bias = -0.0008
    this.scene.add(this.lampLight)

    this.rimLight = new THREE.SpotLight(0xffdfb0, 1.5, 22, Math.PI * 0.38, 0.65, 1.1)
    this.rimLight.position.set(5.2, 6.0, 6.8)
    this.scene.add(this.rimLight)

    this.wallPrimaryMat = new THREE.MeshStandardMaterial({
      color: '#8FAEA8',
      roughness: 0.78,
      metalness: 0.02,
    })
    this.wallSecondaryMat = new THREE.MeshStandardMaterial({
      color: '#EAE5DB',
      roughness: 0.84,
      metalness: 0.01,
    })
    this.wallCapMat = new THREE.MeshStandardMaterial({
      color: '#2A221B',
      roughness: 0.42,
      metalness: 0.32,
    })
    this.floorMat = new THREE.MeshStandardMaterial({
      map: getFloorPlankTexture(),
      color: '#C8A98E',
      roughness: 0.46,
      metalness: 0.05,
    })
    this.rugMat = new THREE.MeshStandardMaterial({
      color: '#C9C0B1',
      roughness: 0.92,
      metalness: 0.0,
    })
    this.woodTrimMat = new THREE.MeshStandardMaterial({
      color: '#432818',
      roughness: 0.42,
      metalness: 0.08,
    })
    this.stoneMat = new THREE.MeshStandardMaterial({
      color: '#52595D',
      roughness: 0.76,
      metalness: 0.06,
    })
    this.bambooCulmMat = new THREE.MeshStandardMaterial({
      color: '#537A4A',
      roughness: 0.45,
      metalness: 0.04,
    })
    this.bambooLeafMat = new THREE.MeshStandardMaterial({
      color: '#3D6B37',
      roughness: 0.62,
      side: THREE.DoubleSide,
    })

    const ringGeo = new THREE.RingGeometry(0.42, 0.47, 48)
    ringGeo.rotateX(-Math.PI / 2)
    const ringMat = new THREE.MeshBasicMaterial({
      color: 0xd4ae6a,
      transparent: true,
      opacity: 0.88,
      side: THREE.DoubleSide,
    })
    this.selectionRing = new THREE.Mesh(ringGeo, ringMat)
    this.selectionRing.visible = false
    this.scene.add(this.selectionRing)

    this.scene.add(this.plinthGroup)
    this.scene.add(this.archGroup)
    this.scene.add(this.itemsGroup)

    this.initPlinth()

    if (options.interactive) {
      this.bindPointerEvents()
    }

    this.resizeObserver = new ResizeObserver(() => this.handleResize())
    this.resizeObserver.observe(this.container)

    this.animate()
  }

  public setArtifactCatalog(list: ArtifactDto[]): void {
    for (const a of list) {
      this.artifactLookup.set(a.code, a)
    }
  }

  private async initPlinth(): Promise<void> {
    try {
      const plinth = await loadGlbClone('/models/plinth_24_solar_terms.glb', false)
      if (this.disposed) return
      plinth.position.set(0, -0.005, 0)
      this.plinthGroup.add(plinth)
      this.compassPointerRing = plinth.getObjectByName('YZ_Compass_PointerRing') || null
      this.fitPlinthToWalls(this.currentWalls)
      this.updateSolarLighting()
      this.renderOnceIfPaused()
    } catch (err) {
      console.warn('Plinth GLB load warning:', err)
    }
  }

  private fitPlinthToWalls(walls: [number, number][]): void {
    if (!walls || walls.length < 3) return
    const xs = walls.map((w) => w[0])
    const zs = walls.map((w) => w[1])
    const cx = (Math.min(...xs) + Math.max(...xs)) * 0.5
    const cz = (Math.min(...zs) + Math.max(...zs)) * 0.5
    let maxDist = 1.8
    for (const [x, z] of walls) {
      maxDist = Math.max(maxDist, Math.hypot(x - cx, z - cz))
    }
    const scaleXZ = Math.max(0.84, (maxDist + 0.96) / 3.38)
    this.plinthGroup.position.set(cx, -0.005, cz)
    this.plinthGroup.scale.set(scaleXZ, 1.0, scaleXZ)
    this.sunLight.target.position.set(cx, 0.55, cz)
  }

  public applyScene(sceneJson: IslandSceneJson, smoothTweenItems = false): void {
    const walls = sceneJson.walls || []
    const openings = sceneJson.openings || []
    const archHash = JSON.stringify({ walls, openings })

    if (archHash !== this.currentArchHash && walls.length >= 3) {
      this.currentArchHash = archHash
      this.currentWalls = walls.map((p) => [p[0], p[1]])
      this.hasManzhouWindow = openings.some((o) => o.type === 'win_guang_manzhou')
      this.rebuildArchitecture(walls, openings)
      this.fitPlinthToWalls(walls)
    }

    this.applyPalette(sceneJson.palette || 'tianqing')
    this.currentSolarTerm = sceneJson.solarTerm || '春分'
    this.currentSolarHour = typeof sceneJson.solarHour === 'number' ? sceneJson.solarHour : 15.5
    this.updateSolarLighting()

    this.syncItems(sceneJson.items || [], smoothTweenItems)
  }

  public applyPalette(paletteCode: string): void {
    this.currentPalette = paletteCode
    const pal = PALETTES[paletteCode] || PALETTES.tianqing
    this.wallPrimaryMat.color.set(pal.primary)
    this.wallSecondaryMat.color.set(pal.secondary)
    this.rugMat.color.set(pal.rug)
  }

  public setSolarState(solarTerm: string, solarHour: number): void {
    this.currentSolarTerm = solarTerm
    this.currentSolarHour = solarHour
    this.updateSolarLighting()
  }

  public setSelectedUid(uid: string | null): void {
    this.selectedUid = uid
    this.updateSelectionRing()
  }

  public flyCameraView(preset: 'iso' | 'top' | 'front'): void {
    const xs = this.currentWalls.length ? this.currentWalls.map((w) => w[0]) : [-2, 2]
    const zs = this.currentWalls.length ? this.currentWalls.map((w) => w[1]) : [-2, 2]
    const cx = (Math.min(...xs) + Math.max(...xs)) * 0.5
    const cz = (Math.min(...zs) + Math.max(...zs)) * 0.5

    if (preset === 'top') {
      this.camTween = {
        startPos: this.camera.position.clone(),
        endPos: new THREE.Vector3(cx + 0.01, 9.8, cz + 0.8),
        startTarget: this.controls.target.clone(),
        endTarget: new THREE.Vector3(cx, 0.25, cz),
        elapsed: 0,
        duration: 0.75,
      }
    } else if (preset === 'front') {
      this.camTween = {
        startPos: this.camera.position.clone(),
        endPos: new THREE.Vector3(cx, 3.2, cz + 8.4),
        startTarget: this.controls.target.clone(),
        endTarget: new THREE.Vector3(cx, 0.9, cz),
        elapsed: 0,
        duration: 0.75,
      }
    } else {
      this.camTween = {
        startPos: this.camera.position.clone(),
        endPos: new THREE.Vector3(cx + 6.4, 5.0, cz + 7.6),
        startTarget: this.controls.target.clone(),
        endTarget: new THREE.Vector3(cx, 0.92, cz),
        elapsed: 0,
        duration: 0.75,
      }
    }
  }

  private rebuildArchitecture(walls: [number, number][], openings: WallOpening[]): void {
    while (this.archGroup.children.length > 0) {
      this.archGroup.remove(this.archGroup.children[0])
    }
    this.wallRuntimes = []

    // 1. Extrude solid wooden plank floor with top cleanly at FLOOR_TOP_Y = 0.08m
    const shape = new THREE.Shape()
    walls.forEach(([x, z], idx) => {
      if (idx === 0) shape.moveTo(x, -z)
      else shape.lineTo(x, -z)
    })
    shape.closePath()

    const floorGeo = new THREE.ExtrudeGeometry(shape, {
      depth: 0.072,
      bevelEnabled: true,
      bevelThickness: 0.004,
      bevelSize: 0.004,
      bevelSegments: 2,
    })
    floorGeo.rotateX(-Math.PI / 2)
    const floorMesh = new THREE.Mesh(floorGeo, this.floorMat)
    floorMesh.position.y = 0.004
    floorMesh.receiveShadow = true
    floorMesh.castShadow = true
    this.archGroup.add(floorMesh)

    // Subtle default woven rug mat at centroid (below RUG_Y so custom modern_floor_rug_ink overlays cleanly)
    const xs = walls.map((w) => w[0])
    const zs = walls.map((w) => w[1])
    const cx = (Math.min(...xs) + Math.max(...xs)) * 0.5
    const cz = (Math.min(...zs) + Math.max(...zs)) * 0.5
    const spanX = Math.max(1.2, (Math.max(...xs) - Math.min(...xs)) * 0.46)
    const spanZ = Math.max(1.2, (Math.max(...zs) - Math.min(...zs)) * 0.46)
    if (isPointInPolygon2D(cx, cz, walls)) {
      const rugMesh = new THREE.Mesh(new THREE.BoxGeometry(spanX, 0.002, spanZ), this.rugMat)
      rugMesh.position.set(cx, FLOOR_TOP_Y + 0.001, cz)
      rugMesh.receiveShadow = true
      this.archGroup.add(rugMesh)
    }

    // 2. Parametric walls + 9 window/lattice-door apertures + borrowed bamboo courtyard
    for (let i = 0; i < walls.length; i++) {
      const [x0, z0] = walls[i]
      const [x1, z1] = walls[(i + 1) % walls.length]
      const dx = x1 - x0
      const dz = z1 - z0
      const len = Math.hypot(dx, dz)
      if (len < 0.15) continue

      const tx = dx / len
      const tz = dz / len
      const mx = (x0 + x1) * 0.5
      const mz = (z0 + z1) * 0.5

      const candX = -tz
      const candZ = tx
      const testInside = isPointInPolygon2D(mx + candX * 0.08, mz + candZ * 0.08, walls)
      const inwardSign = testInside ? 1 : -1
      const inwardNormal = new THREE.Vector2(candX * inwardSign, candZ * inwardSign)

      const wallGroup = new THREE.Group()
      wallGroup.position.set(mx, FLOOR_TOP_Y, mz)
      wallGroup.rotation.y = Math.atan2(-tz, tx)

      const scalableBody = new THREE.Group()
      wallGroup.add(scalableBody)

      const wallOp = openings.find((o) => o.wallIndex === i)
      const isFeatureWall =
        Boolean(wallOp && (wallOp.type.startsWith('win_') || wallOp.type === 'door_gefan_four')) ||
        i === 0 ||
        i === 3
      const wallMat = isFeatureWall ? this.wallPrimaryMat : this.wallSecondaryMat

      let windowHolder: THREE.Group | null = null
      let windowBaseCenterY = 1.54
      let courtyardHolder: THREE.Group | null = null
      const bambooStalks: THREE.Object3D[] = []

      const extendedLen = len + WALL_THICK * 0.92

      if (!wallOp) {
        const box = new THREE.Mesh(
          new THREE.BoxGeometry(extendedLen, FULL_WALL_H, WALL_THICK),
          wallMat,
        )
        box.position.set(0, FULL_WALL_H * 0.5, 0)
        box.castShadow = true
        box.receiveShadow = true
        scalableBody.add(box)

        const skirt = new THREE.Mesh(
          new THREE.BoxGeometry(len, 0.09, 0.018),
          this.woodTrimMat,
        )
        skirt.position.set(0, 0.045, inwardSign * (WALL_THICK * 0.5 + 0.008))
        scalableBody.add(skirt)
      } else {
        const isOpenDoor = wallOp.type === 'door_open'
        const isGefanDoor = wallOp.type === 'door_gefan_four'
        const defaultW = isOpenDoor ? 0.95 : isGefanDoor ? 1.80 : 1.92
        const opWidth = Math.min(len - 0.34, Math.max(0.65, wallOp.width || defaultW))
        const clampedOffset = THREE.MathUtils.clamp(wallOp.offset ?? 0.5, 0.18, 0.82)
        const opCenterX = (clampedOffset - 0.5) * (len - opWidth * 0.65)
        const opLeft = Math.max(-extendedLen * 0.5 + 0.12, opCenterX - opWidth * 0.5)
        const opRight = Math.min(extendedLen * 0.5 - 0.12, opCenterX + opWidth * 0.5)
        const actualOpW = Math.max(0.5, opRight - opLeft)
        const actualCenter = (opLeft + opRight) * 0.5

        const sillH = isOpenDoor || isGefanDoor ? 0.0 : 0.76
        const lintelBottom = isOpenDoor ? 2.16 : isGefanDoor ? 2.20 : 2.32
        windowBaseCenterY = isGefanDoor ? 1.10 : (sillH + lintelBottom) * 0.5

        const leftW = opLeft - (-extendedLen * 0.5)
        if (leftW > 0.03) {
          const leftPier = new THREE.Mesh(
            new THREE.BoxGeometry(leftW, FULL_WALL_H, WALL_THICK),
            wallMat,
          )
          leftPier.position.set(-extendedLen * 0.5 + leftW * 0.5, FULL_WALL_H * 0.5, 0)
          leftPier.castShadow = true
          leftPier.receiveShadow = true
          scalableBody.add(leftPier)
        }

        const rightW = extendedLen * 0.5 - opRight
        if (rightW > 0.03) {
          const rightPier = new THREE.Mesh(
            new THREE.BoxGeometry(rightW, FULL_WALL_H, WALL_THICK),
            wallMat,
          )
          rightPier.position.set(opRight + rightW * 0.5, FULL_WALL_H * 0.5, 0)
          rightPier.castShadow = true
          rightPier.receiveShadow = true
          scalableBody.add(rightPier)
        }

        if (sillH > 0.02) {
          const sillWall = new THREE.Mesh(
            new THREE.BoxGeometry(actualOpW, sillH, WALL_THICK),
            wallMat,
          )
          sillWall.position.set(actualCenter, sillH * 0.5, 0)
          sillWall.castShadow = true
          sillWall.receiveShadow = true
          scalableBody.add(sillWall)

          const ledge = new THREE.Mesh(
            new THREE.BoxGeometry(actualOpW + 0.08, 0.032, WALL_THICK + 0.05),
            this.woodTrimMat,
          )
          ledge.position.set(actualCenter, sillH + 0.01, 0)
          scalableBody.add(ledge)
        }

        const lintelH = FULL_WALL_H - lintelBottom
        if (lintelH > 0.03) {
          const lintel = new THREE.Mesh(
            new THREE.BoxGeometry(actualOpW, lintelH, WALL_THICK),
            wallMat,
          )
          lintel.position.set(actualCenter, lintelBottom + lintelH * 0.5, 0)
          lintel.castShadow = true
          lintel.receiveShadow = true
          scalableBody.add(lintel)
        }

        if (isOpenDoor) {
          for (const side of [-1, 1]) {
            const jamb = new THREE.Mesh(
              new THREE.BoxGeometry(0.045, lintelBottom, WALL_THICK + 0.03),
              this.woodTrimMat,
            )
            jamb.position.set(actualCenter + side * (actualOpW * 0.5 - 0.02), lintelBottom * 0.5, 0)
            scalableBody.add(jamb)
          }
          const headJamb = new THREE.Mesh(
            new THREE.BoxGeometry(actualOpW + 0.04, 0.05, WALL_THICK + 0.03),
            this.woodTrimMat,
          )
          headJamb.position.set(actualCenter, lintelBottom - 0.02, 0)
          scalableBody.add(headJamb)
        } else {
          // Mount any of the 9 GLB Windows or 4-Leaf Gefan Door!
          windowHolder = new THREE.Group()
          windowHolder.position.set(actualCenter, windowBaseCenterY, 0)
          wallGroup.add(windowHolder)
          this.mountWindowOrGefanGlb(windowHolder, wallOp.type, actualOpW, lintelBottom - sillH)

          if (!isGefanDoor) {
            courtyardHolder = this.buildExteriorBambooCourtyard(
              actualCenter,
              actualOpW,
              -inwardSign,
              bambooStalks,
            )
            wallGroup.add(courtyardHolder)
          }
        }
      }

      const cutawayCap = new THREE.Mesh(
        new THREE.BoxGeometry(extendedLen + 0.01, 0.022, WALL_THICK + 0.016),
        this.wallCapMat,
      )
      cutawayCap.position.set(0, FULL_WALL_H, 0)
      cutawayCap.visible = false
      wallGroup.add(cutawayCap)

      this.archGroup.add(wallGroup)
      this.wallRuntimes.push({
        index: i,
        p0: new THREE.Vector2(x0, z0),
        p1: new THREE.Vector2(x1, z1),
        midpoint: new THREE.Vector3(mx, FLOOR_TOP_Y, mz),
        inwardNormal,
        length: len,
        group: wallGroup,
        scalableBody,
        cutawayCap,
        windowHolder,
        windowBaseCenterY,
        courtyardHolder,
        bambooStalks,
        currentHeight: FULL_WALL_H,
        targetHeight: FULL_WALL_H,
      })
    }
  }

  private async mountWindowOrGefanGlb(
    holder: THREE.Group,
    winType: OpeningType,
    targetW: number,
    targetH: number,
  ): Promise<void> {
    const spec = resolveModelSpec(winType)
    const nomW = spec.bbox[0] || 1.92
    const nomH = spec.bbox[1] || 1.56
    try {
      const winObj = await loadGlbClone(spec.url, false)
      if (this.disposed) return
      // Check if model origin is at bottom (e.g. door_gefan_four) vs center (windows)
      const box = new THREE.Box3().setFromObject(winObj)
      const center = new THREE.Vector3()
      box.getCenter(center)
      const sx = targetW / nomW
      const sy = targetH / nomH
      winObj.scale.set(sx, sy, 1.0)
      winObj.position.y = -center.y * sy

      winObj.traverse((n) => {
        const m = n as THREE.Mesh
        if (m.isMesh) {
          m.castShadow = true
          m.receiveShadow = true
        }
      })
      holder.add(winObj)
      this.renderOnceIfPaused()
    } catch (err) {
      console.warn(`Aperture GLB load warning (${winType}):`, err)
    }
  }

  private buildExteriorBambooCourtyard(
    centerX: number,
    opWidth: number,
    outwardSign: number,
    stalkList: THREE.Object3D[],
  ): THREE.Group {
    const g = new THREE.Group()
    const outZ = outwardSign * 0.42
    g.position.set(centerX, -0.06, outZ)

    const troughW = Math.min(2.3, opWidth + 0.35)
    const trough = new THREE.Mesh(
      new THREE.BoxGeometry(troughW, 0.22, 0.44),
      this.stoneMat,
    )
    trough.position.set(0, 0.11, 0)
    trough.castShadow = true
    trough.receiveShadow = true
    g.add(trough)

    const rock = new THREE.Mesh(
      new THREE.DodecahedronGeometry(0.24, 1),
      this.stoneMat,
    )
    rock.scale.set(1.1, 1.65, 0.78)
    rock.position.set(-troughW * 0.24, 0.42, 0.02)
    rock.castShadow = true
    g.add(rock)

    const offsets = [-0.58, -0.18, 0.14, 0.42, 0.68]
    offsets.forEach((ox, idx) => {
      if (Math.abs(ox) > troughW * 0.45) return
      const stalkPivot = new THREE.Group()
      stalkPivot.position.set(ox, 0.18, (idx % 2 === 0 ? -1 : 1) * 0.06)

      const h = 2.15 + (idx % 3) * 0.28
      const culm = new THREE.Mesh(
        new THREE.CylinderGeometry(0.017, 0.023, h, 8),
        this.bambooCulmMat,
      )
      culm.position.y = h * 0.5
      culm.rotation.z = (idx % 2 === 0 ? 1 : -1) * 0.04
      culm.castShadow = true
      stalkPivot.add(culm)

      for (let lv = 0; lv < 5; lv++) {
        const ly = 0.95 + lv * 0.26
        for (let b = 0; b < 3; b++) {
          const leaf = new THREE.Mesh(
            new THREE.ConeGeometry(0.055, 0.32, 4),
            this.bambooLeafMat,
          )
          leaf.scale.set(1.0, 1.0, 0.18)
          const ang = (b * Math.PI * 2) / 3 + lv * 0.9
          leaf.position.set(Math.cos(ang) * 0.11, ly, Math.sin(ang) * 0.11)
          leaf.rotation.set(0.95, ang, 0.35)
          leaf.castShadow = true
          stalkPivot.add(leaf)
        }
      }

      g.add(stalkPivot)
      stalkList.push(stalkPivot)
    })

    return g
  }

  // Snap wall-mounted scrolls/plaques cleanly against inner face of closest wall at y = 1.72m!
  private computeWallMountPose(rawX: number, rawZ: number, itemWidth: number): {
    x: number
    y: number
    z: number
    rotYRad: number
    wallIdx: number | null
  } {
    if (this.wallRuntimes.length === 0) {
      return { x: rawX, y: WALL_SCROLL_Y, z: rawZ, rotYRad: 0, wallIdx: null }
    }

    let bestWall = this.wallRuntimes[0]
    let bestDist = Infinity
    let bestProjX = rawX
    let bestProjZ = rawZ

    for (const w of this.wallRuntimes) {
      const abx = w.p1.x - w.p0.x
      const abz = w.p1.y - w.p0.y
      const lenSq = abx * abx + abz * abz || 1
      const margin = Math.min(0.35, (itemWidth * 0.5 + 0.08) / Math.sqrt(lenSq))
      const t = THREE.MathUtils.clamp(
        ((rawX - w.p0.x) * abx + (rawZ - w.p0.y) * abz) / lenSq,
        margin,
        1 - margin,
      )
      const px = w.p0.x + abx * t
      const pz = w.p0.y + abz * t
      const d = Math.hypot(rawX - px, rawZ - pz)
      if (d < bestDist) {
        bestDist = d
        bestWall = w
        bestProjX = px
        bestProjZ = pz
      }
    }

    const inset = WALL_THICK * 0.5 + 0.032
    return {
      x: bestProjX + bestWall.inwardNormal.x * inset,
      y: WALL_SCROLL_Y,
      z: bestProjZ + bestWall.inwardNormal.y * inset,
      rotYRad: Math.atan2(bestWall.inwardNormal.x, bestWall.inwardNormal.y),
      wallIdx: bestWall.index,
    }
  }

  private syncItems(items: IslandItemPlacement[], smoothTween: boolean): void {
    const incomingUids = new Set(items.map((i) => i.uid))

    for (const [uid, rt] of this.itemRuntimes.entries()) {
      if (!incomingUids.has(uid)) {
        this.itemsGroup.remove(rt.root)
        this.itemRuntimes.delete(uid)
      }
    }

    for (const item of items) {
      const existing = this.itemRuntimes.get(item.uid)

      if (existing) {
        if (existing.code !== item.code) {
          this.itemsGroup.remove(existing.root)
          this.itemRuntimes.delete(item.uid)
          this.spawnItemRuntime(item)
          continue
        }

        let tx = item.x
        let tz = item.z
        let targetY = FLOOR_TOP_Y
        let targetRotY = THREE.MathUtils.degToRad(item.rotY || 0)

        if (existing.isWallMount) {
          const snap = this.computeWallMountPose(item.x, item.z, existing.bbox[0])
          tx = snap.x
          targetY = snap.y
          tz = snap.z
          targetRotY = snap.rotYRad
          existing.hostWallIndex = snap.wallIdx
        } else if (existing.isFloorRug) {
          targetY = RUG_Y
        } else {
          targetY = this.computeSupportElevation(item, existing.isTabletopProp)
        }

        if (smoothTween) {
          this.activeTweens.push({
            obj: existing.root,
            startPos: existing.root.position.clone(),
            endPos: new THREE.Vector3(tx, targetY, tz),
            startRotY: existing.root.rotation.y,
            endRotY: targetRotY,
            elapsed: 0,
            duration: 0.88,
          })
        } else if (this.draggingUid !== item.uid) {
          existing.root.position.set(tx, targetY, tz)
          existing.root.rotation.y = targetRotY
        } else {
          existing.root.position.y = targetY
          if (!existing.isWallMount) existing.root.rotation.y = targetRotY
        }
      } else if (!this.pendingItemLoads.has(item.uid)) {
        this.spawnItemRuntime(item)
      }
    }

    this.evaluateCollisionsAndSupport()
    this.updateSelectionRing()
    this.updateNightLampAnchor()
  }

  private async spawnItemRuntime(item: IslandItemPlacement): Promise<void> {
    this.pendingItemLoads.add(item.uid)
    const dto = this.artifactLookup.get(item.code)
    const isWallMount = Boolean(dto?.mountableWall && !item.code.startsWith('win_') && !item.code.startsWith('door_'))
    const spec = resolveModelSpec(item.code, dto?.glbUrl, dto?.bbox)
    const finalWallMount = Boolean(spec.isWallMount || isWallMount)

    try {
      const model = await loadGlbClone(spec.url, true)
      this.pendingItemLoads.delete(item.uid)
      if (this.disposed) return

      const root = new THREE.Group()
      root.userData.itemUid = item.uid
      root.add(model)

      const warmGlowMaterials: THREE.MeshStandardMaterial[] = []
      const allMaterials: THREE.MeshStandardMaterial[] = []
      const baseEmissiveHex = new Map<THREE.MeshStandardMaterial, number>()

      model.traverse((node) => {
        const mesh = node as THREE.Mesh
        if (!mesh.isMesh) return
        if (spec.isFloorRug) {
          mesh.castShadow = false
          mesh.receiveShadow = true
        }
        const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material]
        for (const m of mats) {
          const std = m as THREE.MeshStandardMaterial
          if (!std) continue
          allMaterials.push(std)
          if (std.emissive) {
            baseEmissiveHex.set(std, std.emissive.getHex())
          }
          if (std.name === 'M_WarmGlow' || std.name?.includes('Glow')) {
            warmGlowMaterials.push(std)
          }
        }
      })

      let px = item.x
      let py = FLOOR_TOP_Y
      let pz = item.z
      let rotRad = THREE.MathUtils.degToRad(item.rotY || 0)
      let hostWallIndex: number | null = null

      if (finalWallMount) {
        const snap = this.computeWallMountPose(item.x, item.z, (dto?.bbox || spec.bbox)[0])
        px = snap.x
        py = snap.y
        pz = snap.z
        rotRad = snap.rotYRad
        hostWallIndex = snap.wallIdx
      } else if (spec.isFloorRug) {
        py = RUG_Y
      } else {
        py = this.computeSupportElevation(item, spec.isTabletopProp)
      }

      root.position.set(px, py, pz)
      root.rotation.y = rotRad

      root.scale.set(0.86, 0.86, 0.86)
      setTimeout(() => {
        if (!this.disposed) root.scale.set(1, 1, 1)
      }, 90)

      this.itemsGroup.add(root)
      this.itemRuntimes.set(item.uid, {
        uid: item.uid,
        code: item.code,
        root,
        bbox: dto?.bbox || spec.bbox,
        tabletopY: spec.tabletopY,
        isTabletopProp: spec.isTabletopProp,
        isWallMount: finalWallMount,
        isFloorRug: spec.isFloorRug,
        isNightLamp: spec.isNightLamp,
        lampHeightY: spec.lampHeightY,
        hostWallIndex,
        warmGlowMaterials,
        allMaterials,
        baseEmissiveHex,
        colliding: false,
      })

      this.evaluateCollisionsAndSupport()
      this.updateSelectionRing()
      this.updateNightLampAnchor()
      this.updateSolarLighting()
      this.renderOnceIfPaused()
    } catch (err) {
      this.pendingItemLoads.delete(item.uid)
      console.warn(`Failed to load artifact GLB for ${item.code}:`, err)
    }
  }

  private computeSupportElevation(item: { uid: string; x: number; z: number }, isProp?: boolean): number {
    if (!isProp) return FLOOR_TOP_Y
    for (const other of this.itemRuntimes.values()) {
      if (other.uid === item.uid || !other.tabletopY) continue
      const env = this.getAxisAlignedFootprint(other, -0.04)
      if (item.x >= env.minX && item.x <= env.maxX && item.z >= env.minZ && item.z <= env.maxZ) {
        return FLOOR_TOP_Y + other.tabletopY
      }
    }
    return FLOOR_TOP_Y
  }

  private getAxisAlignedFootprint(rt: ItemRuntime, shrink = 0.06) {
    const w = Math.max(0.16, rt.bbox[0] - shrink * 2)
    const d = Math.max(0.16, rt.bbox[2] - shrink * 2)
    const rot = rt.root.rotation.y
    const c = Math.abs(Math.cos(rot))
    const s = Math.abs(Math.sin(rot))
    const halfX = (w * c + d * s) * 0.5
    const halfZ = (w * s + d * c) * 0.5
    return {
      minX: rt.root.position.x - halfX,
      maxX: rt.root.position.x + halfX,
      minZ: rt.root.position.z - halfZ,
      maxZ: rt.root.position.z + halfZ,
    }
  }

  private evaluateCollisionsAndSupport(): void {
    // 1. Elevate tabletop props onto any surface provider underneath
    for (const rt of this.itemRuntimes.values()) {
      if (rt.isTabletopProp && !rt.isWallMount && !rt.isFloorRug) {
        rt.root.position.y = this.computeSupportElevation(
          { uid: rt.uid, x: rt.root.position.x, z: rt.root.position.z },
          true,
        )
      }
    }

    // 2. Check AABB overlap ONLY among floor-standing furniture (exclude rugs, wall scrolls, elevated tabletop props)
    const collidingSet = new Set<string>()
    const list = Array.from(this.itemRuntimes.values())

    for (let i = 0; i < list.length; i++) {
      const a = list[i]
      if (a.isFloorRug || a.isWallMount) continue
      const aOnTable = Boolean(a.isTabletopProp && a.root.position.y > FLOOR_TOP_Y + 0.12)

      for (let j = i + 1; j < list.length; j++) {
        const b = list[j]
        if (b.isFloorRug || b.isWallMount) continue
        const bOnTable = Boolean(b.isTabletopProp && b.root.position.y > FLOOR_TOP_Y + 0.12)

        // Elevated tabletop prop does not collide with floor furniture
        if (aOnTable !== bOnTable) continue

        const boxA = this.getAxisAlignedFootprint(a, 0.07)
        const boxB = this.getAxisAlignedFootprint(b, 0.07)
        const overlapX = boxA.minX < boxB.maxX && boxA.maxX > boxB.minX
        const overlapZ = boxA.minZ < boxB.maxZ && boxA.maxZ > boxB.minZ
        if (overlapX && overlapZ) {
          collidingSet.add(a.uid)
          collidingSet.add(b.uid)
        }
      }
    }

    for (const rt of list) {
      const nowColliding = collidingSet.has(rt.uid)
      if (rt.colliding !== nowColliding) {
        rt.colliding = nowColliding
        for (const m of rt.allMaterials) {
          if (!m.emissive) continue
          if (nowColliding) {
            m.emissive.setHex(0xb8291e)
            m.emissiveIntensity = 0.68
          } else {
            m.emissive.setHex(rt.baseEmissiveHex.get(m) ?? 0x000000)
            m.emissiveIntensity = m.name === 'M_WarmGlow' || m.name?.includes('Glow') ? 1.5 : 0.0
          }
        }
      }
    }

    this.options.onCollisionsChange?.(Array.from(collidingSet))
  }

  private updateSelectionRing(): void {
    if (!this.selectedUid || !this.itemRuntimes.has(this.selectedUid)) {
      this.selectionRing.visible = false
      return
    }
    const rt = this.itemRuntimes.get(this.selectedUid)!
    if (rt.isWallMount) {
      this.selectionRing.visible = false
      return
    }
    const radius = Math.max(rt.bbox[0], rt.bbox[2]) * 0.56 + 0.07
    this.selectionRing.scale.set(radius / 0.45, 1, radius / 0.45)
    this.selectionRing.position.set(rt.root.position.x, rt.root.position.y + 0.008, rt.root.position.z)
    this.selectionRing.visible = true
  }

  private updateNightLampAnchor(): void {
    for (const rt of this.itemRuntimes.values()) {
      if (rt.isNightLamp) {
        this.lampLight.position.set(
          rt.root.position.x,
          rt.root.position.y + (rt.lampHeightY ?? 1.25),
          rt.root.position.z,
        )
        return
      }
    }
    this.lampLight.position.set(-1.2, 1.38, -1.1)
  }

  public updateSolarLighting(): void {
    const h = this.currentSolarHour
    const decl = getSolarDeclination(this.currentSolarTerm)

    const isNight = h < 6.0 || h > 18.6
    const dayNorm = THREE.MathUtils.clamp((h - 6.0) / 12.6, 0, 1)

    const baseElevDeg = Math.sin(dayNorm * Math.PI) * (48 + decl * 0.65)
    const elevDeg = isNight ? 25.0 : Math.max(8.5, baseElevDeg)
    const elevRad = THREE.MathUtils.degToRad(elevDeg)

    const azDeg = THREE.MathUtils.lerp(-36, 34, dayNorm) + decl * 0.28
    const azRad = THREE.MathUtils.degToRad(azDeg)

    const dist = 12.2
    const target = this.sunLight.target.position
    this.sunLight.position.set(
      target.x - dist * Math.cos(elevRad) * Math.cos(azRad),
      dist * Math.sin(elevRad),
      target.z + dist * Math.cos(elevRad) * Math.sin(azRad),
    )

    if (this.compassPointerRing) {
      this.compassPointerRing.rotation.y =
        -((h - 6.0) / 12.0) * Math.PI - THREE.MathUtils.degToRad(decl * 0.5)
    }

    if (isNight) {
      this.sunLight.color.setHex(0x7ca6ec)
      this.sunLight.intensity = 0.72
      this.manzhouRoseLight.intensity = 0
      this.manzhouSapphireLight.intensity = 0
      this.hemiLight.color.setHex(0x4f6999)
      this.hemiLight.groundColor.setHex(0x1b1614)
      this.hemiLight.intensity = 0.3
      this.lampLight.intensity = 4.9
      if (!this.options.transparentBg) {
        this.scene.background = new THREE.Color('#131926')
      }
      this.scene.environmentIntensity = 0.24
    } else {
      const warmth = 1.0 - Math.sin(dayNorm * Math.PI)
      // If Guangzhou 5-color Manzhou stained glass window is active, enrich with jewel-toned warmth!
      const noonHex = this.hasManzhouWindow ? 0xffe4be : 0xfff4df
      const duskHex = this.hasManzhouWindow ? 0xff935c : 0xffb265
      const sunCol = new THREE.Color().lerpColors(
        new THREE.Color(noonHex),
        new THREE.Color(duskHex),
        warmth * 0.85,
      )
      this.sunLight.color.copy(sunCol)
      this.sunLight.intensity = THREE.MathUtils.lerp(4.3, 2.5, warmth * 0.55)

      this.manzhouRoseLight.intensity = this.hasManzhouWindow ? 3.2 : 0
      this.manzhouSapphireLight.intensity = this.hasManzhouWindow ? 2.4 : 0

      this.hemiLight.color.setHex(0xd8e7ff)
      this.hemiLight.groundColor.setHex(0x4a3726)
      this.hemiLight.intensity = 0.62

      const duskGlow = h > 16.7 ? THREE.MathUtils.smoothstep(h, 16.7, 18.6) : 0.08
      this.lampLight.intensity = THREE.MathUtils.lerp(0.35, 3.8, duskGlow)
      if (!this.options.transparentBg) {
        this.scene.background = new THREE.Color(h > 17.2 ? '#1e1411' : '#191411')
      }
      this.scene.environmentIntensity = 0.45
    }

    const glowStrength = isNight ? 3.2 : h > 16.8 ? 1.8 : 0.45
    for (const rt of this.itemRuntimes.values()) {
      if (rt.colliding) continue
      for (const gm of rt.warmGlowMaterials) {
        gm.emissiveIntensity = glowStrength
      }
    }

    const shichenText = formatShichen(h)
    const telemetryText = isNight
      ? '月夜清辉模式 · 霁月透窗 · 宫灯/藻井/神树灯已自动点亮 2700K 暖光'
      : this.hasManzhouWindow
        ? `太阳高度角 ${elevDeg.toFixed(1)}° · 岭南五彩满洲窗胭脂/琥珀/宝蓝套色琉璃光斑实时漫射中`
        : `太阳高度角 ${elevDeg.toFixed(1)}° · 二十四节气罗盘同步运转 · 花窗竹影实时投射`

    this.options.onSolarTelemetry?.({
      elevationDeg: elevDeg,
      isNight,
      shichenText,
      telemetryText,
    })
  }

  private bindPointerEvents(): void {
    const dom = this.renderer.domElement

    const getNdc = (e: PointerEvent) => {
      const rect = dom.getBoundingClientRect()
      return new THREE.Vector2(
        ((e.clientX - rect.left) / rect.width) * 2 - 1,
        -((e.clientY - rect.top) / rect.height) * 2 + 1,
      )
    }

    dom.addEventListener('pointerdown', (e: PointerEvent) => {
      if (e.button !== 0) return
      this.pointerDownClient.set(e.clientX, e.clientY)
      const ndc = getNdc(e)
      this.raycaster.setFromCamera(ndc, this.camera)

      const hits = this.raycaster.intersectObjects(this.itemsGroup.children, true)
      let hitUid: string | null = null
      for (const h of hits) {
        let cur: THREE.Object3D | null = h.object
        while (cur) {
          if (cur.userData?.itemUid) {
            hitUid = cur.userData.itemUid as string
            break
          }
          cur = cur.parent
        }
        if (hitUid) break
      }

      if (hitUid && this.itemRuntimes.has(hitUid)) {
        this.selectedUid = hitUid
        this.options.onSelectItem?.(hitUid)
        this.updateSelectionRing()

        const rt = this.itemRuntimes.get(hitUid)!
        const planeHit = new THREE.Vector3()
        this.groundPlane.constant = -rt.root.position.y
        if (this.raycaster.ray.intersectPlane(this.groundPlane, planeHit)) {
          this.draggingUid = hitUid
          this.dragOffset.set(rt.root.position.x - planeHit.x, 0, rt.root.position.z - planeHit.z)
          this.controls.enabled = false
          dom.style.cursor = 'grabbing'
        }
      }
    })

    window.addEventListener('pointermove', this.onWindowPointerMove)
    window.addEventListener('pointerup', this.onWindowPointerUp)
  }

  private onWindowPointerMove = (e: PointerEvent): void => {
    if (!this.draggingUid) return
    const rt = this.itemRuntimes.get(this.draggingUid)
    if (!rt) return

    const rect = this.renderer.domElement.getBoundingClientRect()
    const ndc = new THREE.Vector2(
      ((e.clientX - rect.left) / rect.width) * 2 - 1,
      -((e.clientY - rect.top) / rect.height) * 2 + 1,
    )
    this.raycaster.setFromCamera(ndc, this.camera)
    const planeHit = new THREE.Vector3()
    if (this.raycaster.ray.intersectPlane(this.groundPlane, planeHit)) {
      let nx = planeHit.x + this.dragOffset.x
      let nz = planeHit.z + this.dragOffset.z

      if (rt.isWallMount) {
        const snap = this.computeWallMountPose(nx, nz, rt.bbox[0])
        rt.root.position.set(snap.x, snap.y, snap.z)
        rt.root.rotation.y = snap.rotYRad
        rt.hostWallIndex = snap.wallIdx
        this.options.onMoveItem?.(
          this.draggingUid,
          snap.x,
          snap.z,
          THREE.MathUtils.radToDeg(snap.rotYRad),
        )
        return
      }

      if (this.currentWalls.length >= 3) {
        const xs = this.currentWalls.map((w) => w[0])
        const zs = this.currentWalls.map((w) => w[1])
        nx = THREE.MathUtils.clamp(nx, Math.min(...xs) + 0.18, Math.max(...xs) - 0.18)
        nz = THREE.MathUtils.clamp(nz, Math.min(...zs) + 0.18, Math.max(...zs) - 0.18)
      }

      rt.root.position.x = nx
      rt.root.position.z = nz
      this.evaluateCollisionsAndSupport()
      this.updateSelectionRing()
      if (rt.isNightLamp) this.updateNightLampAnchor()
      this.options.onMoveItem?.(this.draggingUid, nx, nz)
    }
  }

  private onWindowPointerUp = (e: PointerEvent): void => {
    if (this.draggingUid) {
      this.draggingUid = null
      this.controls.enabled = true
      this.renderer.domElement.style.cursor = 'default'
      return
    }

    if (
      this.options.interactive &&
      Math.hypot(e.clientX - this.pointerDownClient.x, e.clientY - this.pointerDownClient.y) < 4
    ) {
      const rect = this.renderer.domElement.getBoundingClientRect()
      if (
        e.clientX >= rect.left &&
        e.clientX <= rect.right &&
        e.clientY >= rect.top &&
        e.clientY <= rect.bottom
      ) {
        const ndc = new THREE.Vector2(
          ((e.clientX - rect.left) / rect.width) * 2 - 1,
          -((e.clientY - rect.top) / rect.height) * 2 + 1,
        )
        this.raycaster.setFromCamera(ndc, this.camera)
        const hits = this.raycaster.intersectObjects(this.itemsGroup.children, true)
        if (hits.length === 0) {
          this.selectedUid = null
          this.options.onSelectItem?.(null)
          this.updateSelectionRing()
        }
      }
    }
  }

  private updateWallDucking(dt: number, elapsed: number): void {
    const smooth = 1 - Math.exp(-9.5 * dt)

    for (const w of this.wallRuntimes) {
      const vx = this.camera.position.x - w.midpoint.x
      const vz = this.camera.position.z - w.midpoint.z
      const vLen = Math.hypot(vx, vz) || 1
      const dot = (vx / vLen) * w.inwardNormal.x + (vz / vLen) * w.inwardNormal.y

      w.targetHeight = this.autoCutaway && dot < 0.08 ? DUCK_WALL_H : FULL_WALL_H
      w.currentHeight = THREE.MathUtils.lerp(w.currentHeight, w.targetHeight, smooth)

      const ratio = w.currentHeight / FULL_WALL_H
      w.scalableBody.scale.y = ratio
      w.cutawayCap.position.y = w.currentHeight + 0.008
      w.cutawayCap.visible = w.currentHeight < FULL_WALL_H - 0.15

      if (w.windowHolder) {
        const winScale = THREE.MathUtils.clamp((w.currentHeight - 0.55) / (FULL_WALL_H - 0.55), 0.001, 1.0)
        w.windowHolder.visible = w.currentHeight > 0.65
        w.windowHolder.scale.y = winScale
        w.windowHolder.position.y = w.windowBaseCenterY * ratio
      }

      if (w.courtyardHolder) {
        const yardScale = THREE.MathUtils.clamp((w.currentHeight - 0.2) / 1.8, 0.22, 1.0)
        w.courtyardHolder.scale.y = yardScale
        w.bambooStalks.forEach((st, idx) => {
          st.rotation.x = Math.sin(elapsed * 1.35 + idx * 1.1) * 0.025
        })
      }
    }

    // Duck any wall-mounted scroll/plaque if its host wall is currently cut away!
    for (const rt of this.itemRuntimes.values()) {
      if (rt.isWallMount && rt.hostWallIndex !== null) {
        const hostW = this.wallRuntimes.find((w) => w.index === rt.hostWallIndex)
        if (hostW) {
          rt.root.visible = hostW.currentHeight > 1.85
        }
      }
    }
  }

  private applyCameraProjection(w: number, h: number): void {
    this.camera.aspect = w / h
    if (this.options.frustumShiftX && w >= 980) {
      this.camera.setViewOffset(w, h, -Math.round(w * this.options.frustumShiftX), 0, w, h)
    } else {
      this.camera.clearViewOffset()
    }
    this.camera.updateProjectionMatrix()
  }

  public setPaused(paused: boolean): void {
    this.paused = paused
    if (!paused) {
      this.clock.getDelta()
    }
  }

  private renderOnceIfPaused(): void {
    if (!this.paused || this.disposed) return
    this.updateWallDucking(0.5, 0)
    this.controls.update()
    this.renderer.render(this.scene, this.camera)
  }

  private animate = (): void => {
    if (this.disposed) return
    this.rafId = requestAnimationFrame(this.animate)
    if (this.paused) return

    const dt = Math.min(this.clock.getDelta(), 0.05)
    const elapsed = this.clock.elapsedTime

    if (this.autoPlaySun) {
      this.currentSolarHour += dt * 0.95
      if (this.currentSolarHour > 22.5) this.currentSolarHour = 5.5
      this.updateSolarLighting()
    }

    if (this.camTween) {
      this.camTween.elapsed += dt
      const t = Math.min(1, this.camTween.elapsed / this.camTween.duration)
      const ease = 1 - Math.pow(1 - t, 3)
      this.camera.position.lerpVectors(this.camTween.startPos, this.camTween.endPos, ease)
      this.controls.target.lerpVectors(this.camTween.startTarget, this.camTween.endTarget, ease)
      if (t >= 1) this.camTween = null
    }

    for (let i = this.activeTweens.length - 1; i >= 0; i--) {
      const tw = this.activeTweens[i]
      tw.elapsed += dt
      const t = Math.min(1, tw.elapsed / tw.duration)
      const ease = 1 - Math.pow(1 - t, 3)
      tw.obj.position.lerpVectors(tw.startPos, tw.endPos, ease)
      tw.obj.rotation.y = THREE.MathUtils.lerp(tw.startRotY, tw.endRotY, ease)
      if (t >= 1) {
        this.activeTweens.splice(i, 1)
        this.evaluateCollisionsAndSupport()
      }
      this.updateSelectionRing()
    }

    if (this.selectionRing.visible) {
      this.selectionRing.rotation.z = elapsed * 0.45
    }

    this.updateWallDucking(dt, elapsed)
    this.controls.update()
    this.renderer.render(this.scene, this.camera)
  }

  public handleResize(): void {
    if (this.disposed) return
    const w = Math.max(100, this.container.clientWidth)
    const h = Math.max(100, this.container.clientHeight)
    this.applyCameraProjection(w, h)
    this.renderer.setSize(w, h)
  }

  public getCurrentHour(): number {
    return this.currentSolarHour
  }

  public dispose(): void {
    this.disposed = true
    cancelAnimationFrame(this.rafId)
    this.resizeObserver.disconnect()
    window.removeEventListener('pointermove', this.onWindowPointerMove)
    window.removeEventListener('pointerup', this.onWindowPointerUp)
    this.controls.dispose()
    this.roomEnvTex.dispose()
    this.pmrem.dispose()
    this.renderer.dispose()
    if (this.renderer.domElement.parentNode) {
      this.renderer.domElement.parentNode.removeChild(this.renderer.domElement)
    }
  }
}
