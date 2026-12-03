import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type {
  ArtifactDto,
  IslandItemPlacement,
  IslandSceneJson,
  MentorPatchDto,
  OpeningType,
  WallOpening,
} from '@/types/api'
import { apiClient } from '@/api/client'
import { DEFAULT_STUDIO_SCENE, MOCK_ARTIFACTS } from '@/data/mockData'
import { computePolygonAreaSqm } from '@/constants/orientalTheme'
import {
  FLOOR_RUG_CODES,
  MODEL_SPECS,
  TABLETOP_PROP_CODES,
  WALL_APERTURE_CODES,
  WALL_HANGING_CODES,
} from '@/three/modelRegistry'

export const useStudioStore = defineStore('studio', () => {
  const scene = ref<IslandSceneJson>(JSON.parse(JSON.stringify(DEFAULT_STUDIO_SCENE)))
  const islandMeta = ref({
    id: null as number | null,
    title: '89㎡次卧 · 宋韵点茶小书斋',
    subtitle: '西窗冰裂筛斜阳，北壁悬千里江山，一案点茶安顿清欢',
    mode: 'FLOORPLAN_CUSTOM',
    storyNote: '描摹自家次卧尺寸，以苏式冰裂纹花窗引竹影入室，宋式平头案配明式圈椅与兔毫建盏点茶席。',
  })

  const artifacts = ref<ArtifactDto[]>([...MOCK_ARTIFACTS])
  const selectedItemUid = ref<string | null>('it_1')
  const collidingUids = ref<string[]>([])
  const preMentorSnapshot = ref<IslandSceneJson | null>(null)
  const mentorApplied = ref(false)
  const smoothTweenVersion = ref(0)

  const areaSqm = computed(() => computePolygonAreaSqm(scene.value.walls))

  const selectedItem = computed(
    () => scene.value.items.find((it) => it.uid === selectedItemUid.value) || null,
  )

  const activeWindowType = computed<OpeningType>(() => {
    const win = scene.value.openings.find(
      (o) => o.type.startsWith('win_') || o.type === 'door_gefan_four',
    )
    return (win?.type as OpeningType) || 'win_icecrack'
  })

  async function fetchArtifacts() {
    const list = await apiClient.getArtifacts()
    if (list.length > 0) {
      const customOnes = artifacts.value.filter(
        (c) => !list.some((remote) => remote.code === c.code && remote.name === c.name),
      )
      artifacts.value = [...customOnes, ...list]
    }
  }

  function getArtifactByCode(code: string): ArtifactDto | undefined {
    return artifacts.value.find((a) => a.code === code)
  }

  function addItemToRoom(code: string, customArtifact?: ArtifactDto) {
    if (customArtifact && !artifacts.value.some((a) => a.id === customArtifact.id)) {
      artifacts.value.unshift(customArtifact)
    }

    // If user clicked one of the 9 wall-embedded windows/doors, apply it directly to the wall opening!
    if (WALL_APERTURE_CODES.has(code)) {
      setWindowStyle(code as OpeningType)
      return null
    }

    const walls = scene.value.walls
    const xs = walls.map((w) => w[0])
    const zs = walls.map((w) => w[1])
    const cx = (Math.min(...xs) + Math.max(...xs)) * 0.5
    const cz = (Math.min(...zs) + Math.max(...zs)) * 0.5

    let nx = cx
    let nz = cz
    let rotY = 0

    if (WALL_HANGING_CODES.has(code) && walls.length >= 3) {
      // Find a solid wall segment (prefer North/min-Z wall without an opening)
      let bestWallIdx = walls.length - 1
      for (let i = 0; i < walls.length; i++) {
        const hasOp = scene.value.openings.some((o) => o.wallIndex === i)
        if (!hasOp) {
          bestWallIdx = i
          break
        }
      }
      const [x0, z0] = walls[bestWallIdx]
      const [x1, z1] = walls[(bestWallIdx + 1) % walls.length]
      nx = Number(((x0 + x1) * 0.5).toFixed(2))
      nz = Number(((z0 + z1) * 0.5).toFixed(2))
    } else if (FLOOR_RUG_CODES.has(code)) {
      nx = Number(cx.toFixed(2))
      nz = Number(cz.toFixed(2))
    } else if (TABLETOP_PROP_CODES.has(code)) {
      // Snap onto an existing table/stand if one is present in the room!
      const hostTable = scene.value.items.find((it) => Boolean(MODEL_SPECS[it.code]?.tabletopY))
      if (hostTable) {
        const propsOnTable = scene.value.items.filter(
          (it) => TABLETOP_PROP_CODES.has(it.code) && Math.hypot(it.x - hostTable.x, it.z - hostTable.z) < 0.8,
        ).length
        const offset = (propsOnTable % 3 - 1) * 0.28
        nx = Number((hostTable.x + offset).toFixed(2))
        nz = Number(hostTable.z.toFixed(2))
      }
    } else {
      const count = scene.value.items.length
      const angle = count * 1.18
      const radius = count === 0 ? 0 : Math.min(0.95, 0.28 + (count % 4) * 0.22)
      nx = Number((cx + Math.cos(angle) * radius).toFixed(2))
      nz = Number((cz + Math.sin(angle) * radius).toFixed(2))
      rotY = 0
    }

    const uid = `it_${Date.now()}_${Math.floor(Math.random() * 999)}`
    const placement: IslandItemPlacement = {
      uid,
      code,
      x: nx,
      z: nz,
      rotY,
    }
    scene.value.items.push(placement)
    selectedItemUid.value = uid
    return placement
  }

  function updateItemPosition(uid: string, x: number, z: number, rotY?: number) {
    const found = scene.value.items.find((it) => it.uid === uid)
    if (found) {
      found.x = Number(x.toFixed(3))
      found.z = Number(z.toFixed(3))
      if (typeof rotY === 'number') {
        found.rotY = Math.round(rotY)
      }
    }
  }

  function rotateSelectedItem(deltaDeg: number) {
    const found = selectedItem.value
    if (!found) return
    found.rotY = ((found.rotY + deltaDeg + 540) % 360) - 180
  }

  function removeSelectedItem() {
    if (!selectedItemUid.value) return
    scene.value.items = scene.value.items.filter((it) => it.uid !== selectedItemUid.value)
    selectedItemUid.value = scene.value.items[0]?.uid ?? null
  }

  function setWindowStyle(winType: OpeningType) {
    let updated = false
    scene.value.openings.forEach((op) => {
      if (op.type.startsWith('win_') || op.type === 'door_gefan_four') {
        if (!updated) {
          op.type = winType
          op.width = winType === 'door_gefan_four' ? 1.80 : 1.92
          updated = true
        }
      }
    })
    if (!updated && scene.value.walls.length >= 3) {
      scene.value.openings.unshift({
        wallIndex: 0,
        offset: 0.5,
        width: winType === 'door_gefan_four' ? 1.80 : 1.92,
        type: winType,
      })
    }
  }

  function applyFloorplan(walls: [number, number][], openings: WallOpening[], presetTitle?: string) {
    scene.value.walls = JSON.parse(JSON.stringify(walls))
    scene.value.openings = JSON.parse(JSON.stringify(openings))
    if (presetTitle) {
      islandMeta.value.title = `${computePolygonAreaSqm(walls)}㎡ · ${presetTitle}`
    }

    const xs = walls.map((w) => w[0])
    const zs = walls.map((w) => w[1])
    const minX = Math.min(...xs) + 0.12
    const maxX = Math.max(...xs) - 0.12
    const minZ = Math.min(...zs) + 0.12
    const maxZ = Math.max(...zs) - 0.12

    scene.value.items.forEach((it) => {
      it.x = Number(Math.max(minX, Math.min(maxX, it.x)).toFixed(2))
      it.z = Number(Math.max(minZ, Math.min(maxZ, it.z)).toFixed(2))
    })
  }

  function loadFullScene(newScene: IslandSceneJson, meta?: { title?: string; subtitle?: string; id?: number | null }) {
    scene.value = JSON.parse(JSON.stringify(newScene))
    if (meta?.title) islandMeta.value.title = meta.title
    if (meta?.subtitle) islandMeta.value.subtitle = meta.subtitle
    if (meta?.id !== undefined) islandMeta.value.id = meta.id
    selectedItemUid.value = scene.value.items[0]?.uid ?? null
    preMentorSnapshot.value = null
    mentorApplied.value = false
  }

  function applyMentorPatches(patches: MentorPatchDto[]) {
    if (!patches || patches.length === 0) return
    preMentorSnapshot.value = JSON.parse(JSON.stringify(scene.value))

    for (const p of patches) {
      if (p.actionType === 'CHANGE_PALETTE' && p.value) {
        scene.value.palette = p.value
        continue
      }
      if (p.actionType === 'CHANGE_WINDOW' && p.value) {
        setWindowStyle(p.value as OpeningType)
        continue
      }
      if (p.actionType === 'REMOVE_ITEM') {
        scene.value.items = scene.value.items.filter((i) => i.uid !== p.uid && i.code !== p.code)
        continue
      }

      let target = scene.value.items.find((i) => (p.uid && i.uid === p.uid) || (p.code && i.code === p.code))
      if (target) {
        if (typeof p.targetX === 'number') target.x = p.targetX
        if (typeof p.targetZ === 'number') target.z = p.targetZ
        if (typeof p.targetRotY === 'number') target.rotY = p.targetRotY
      } else if (p.code) {
        target = {
          uid: p.uid || `mentor_${Date.now()}`,
          code: p.code,
          x: typeof p.targetX === 'number' ? p.targetX : 0.85,
          z: typeof p.targetZ === 'number' ? p.targetZ : 0.35,
          rotY: typeof p.targetRotY === 'number' ? p.targetRotY : -25,
        }
        scene.value.items.push(target)
      }
    }

    mentorApplied.value = true
    smoothTweenVersion.value += 1
  }

  function revertMentorPatches() {
    if (!preMentorSnapshot.value) return
    scene.value = JSON.parse(JSON.stringify(preMentorSnapshot.value))
    mentorApplied.value = false
    preMentorSnapshot.value = null
    smoothTweenVersion.value += 1
  }

  return {
    scene,
    islandMeta,
    artifacts,
    selectedItemUid,
    selectedItem,
    collidingUids,
    areaSqm,
    activeWindowType,
    mentorApplied,
    preMentorSnapshot,
    smoothTweenVersion,
    fetchArtifacts,
    getArtifactByCode,
    addItemToRoom,
    updateItemPosition,
    rotateSelectedItem,
    removeSelectedItem,
    setWindowStyle,
    applyFloorplan,
    loadFullScene,
    applyMentorPatches,
    revertMentorPatches,
  }
})
