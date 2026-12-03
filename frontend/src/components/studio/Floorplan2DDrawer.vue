<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { OpeningType, WallOpening } from '@/types/api'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import { computePolygonAreaSqm, FLOORPLAN_PRESETS, WINDOW_STYLES } from '@/constants/orientalTheme'

const props = defineProps<{
  visible: boolean
  initialWalls: [number, number][]
  initialOpenings: WallOpening[]
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'apply', walls: [number, number][], openings: WallOpening[], label?: string): void
}>()

type EditorTool = 'edit' | 'draw'

const tool = ref<EditorTool>('edit')
const walls = ref<[number, number][]>([])
const openings = ref<WallOpening[]>([])
const draftPoints = ref<[number, number][]>([])
const selectedWallIdx = ref<number>(0)
const draggingVertexIdx = ref<number | null>(null)

// Reference floorplan background image
const bgImageUrl = ref<string>('')
const bgOpacity = ref<number>(42)
const bgSpanMeters = ref<number>(7.0)

const SVG_SIZE = 460
const METERS_SPAN = 8.0 // -4.0m .. +4.0m
const PX_PER_M = SVG_SIZE / METERS_SPAN

watch(
  () => props.visible,
  (v) => {
    if (v) {
      walls.value = JSON.parse(JSON.stringify(props.initialWalls))
      openings.value = JSON.parse(JSON.stringify(props.initialOpenings))
      draftPoints.value = []
      tool.value = 'edit'
      selectedWallIdx.value = 0
    }
  },
  { immediate: true },
)

function meterToSvg(x: number, z: number): [number, number] {
  return [SVG_SIZE * 0.5 + x * PX_PER_M, SVG_SIZE * 0.5 + z * PX_PER_M]
}

function svgToMeterSnap(px: number, py: number): [number, number] {
  const rawX = (px - SVG_SIZE * 0.5) / PX_PER_M
  const rawZ = (py - SVG_SIZE * 0.5) / PX_PER_M
  const snap = (v: number) => Math.round(Math.max(-3.6, Math.min(3.6, v)) * 10) / 10
  return [snap(rawX), snap(rawZ)]
}

const polygonPointsAttr = computed(() =>
  walls.value.map(([x, z]) => meterToSvg(x, z).join(',')).join(' '),
)

const draftPolylineAttr = computed(() =>
  draftPoints.value.map(([x, z]) => meterToSvg(x, z).join(',')).join(' '),
)

const liveAreaSqm = computed(() => computePolygonAreaSqm(walls.value))

const wallSegments = computed(() => {
  const segs: {
    idx: number
    x1: number
    y1: number
    x2: number
    y2: number
    mx: number
    my: number
    lenMeters: string
    opening?: WallOpening
  }[] = []

  for (let i = 0; i < walls.value.length; i++) {
    const [wx1, wz1] = walls.value[i]
    const [wx2, wz2] = walls.value[(i + 1) % walls.value.length]
    const [x1, y1] = meterToSvg(wx1, wz1)
    const [x2, y2] = meterToSvg(wx2, wz2)
    const len = Math.hypot(wx2 - wx1, wz2 - wz1)
    segs.push({
      idx: i,
      x1,
      y1,
      x2,
      y2,
      mx: (x1 + x2) * 0.5,
      my: (y1 + y2) * 0.5,
      lenMeters: `${len.toFixed(2)}m`,
      opening: openings.value.find((o) => o.wallIndex === i),
    })
  }
  return segs
})

const selectedWallOpening = computed(() =>
  openings.value.find((o) => o.wallIndex === selectedWallIdx.value) || null,
)

function loadPreset(presetId: string) {
  const p = FLOORPLAN_PRESETS.find((x) => x.id === presetId)
  if (!p) return
  walls.value = JSON.parse(JSON.stringify(p.scene.walls))
  openings.value = JSON.parse(JSON.stringify(p.scene.openings))
  draftPoints.value = []
  tool.value = 'edit'
  selectedWallIdx.value = 0
}

function startCustomDraw() {
  tool.value = 'draw'
  draftPoints.value = []
}

function finishDraftPolygon() {
  if (draftPoints.value.length < 3) return
  walls.value = [...draftPoints.value]
  openings.value = [
    { wallIndex: 0, offset: 0.5, width: 1.8, type: 'win_icecrack' },
    { wallIndex: Math.min(2, walls.value.length - 1), offset: 0.65, width: 0.95, type: 'door_open' },
  ]
  draftPoints.value = []
  tool.value = 'edit'
  selectedWallIdx.value = 0
}

function onSvgPointerDown(e: PointerEvent) {
  const svg = e.currentTarget as SVGSVGElement
  const rect = svg.getBoundingClientRect()
  const px = ((e.clientX - rect.left) / rect.width) * SVG_SIZE
  const py = ((e.clientY - rect.top) / rect.height) * SVG_SIZE
  const [mx, mz] = svgToMeterSnap(px, py)

  if (tool.value === 'draw') {
    if (draftPoints.value.length >= 3) {
      const [fx, fz] = draftPoints.value[0]
      if (Math.hypot(mx - fx, mz - fz) < 0.32) {
        finishDraftPolygon()
        return
      }
    }
    draftPoints.value.push([mx, mz])
  }
}

function onSvgPointerMove(e: PointerEvent) {
  if (draggingVertexIdx.value === null) return
  const svg = e.currentTarget as SVGSVGElement
  const rect = svg.getBoundingClientRect()
  const px = ((e.clientX - rect.left) / rect.width) * SVG_SIZE
  const py = ((e.clientY - rect.top) / rect.height) * SVG_SIZE
  walls.value[draggingVertexIdx.value] = svgToMeterSnap(px, py)
}

function onSvgPointerUp() {
  draggingVertexIdx.value = null
}

function setWallOpeningType(type: OpeningType | 'none') {
  const idx = selectedWallIdx.value
  const existingIdx = openings.value.findIndex((o) => o.wallIndex === idx)
  if (type === 'none') {
    if (existingIdx >= 0) openings.value.splice(existingIdx, 1)
    return
  }
  const defaultWidth = type === 'door_open' ? 0.95 : type === 'door_gefan_four' ? 1.80 : 1.88
  if (existingIdx >= 0) {
    openings.value[existingIdx].type = type
    openings.value[existingIdx].width = defaultWidth
  } else {
    openings.value.push({
      wallIndex: idx,
      offset: 0.5,
      width: defaultWidth,
      type,
    })
  }
}

function onUploadFloorplanImage(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    bgImageUrl.value = String(reader.result || '')
  }
  reader.readAsDataURL(file)
}

function confirmApply() {
  if (tool.value === 'draw' && draftPoints.value.length >= 3) {
    finishDraftPolygon()
  }
  if (walls.value.length < 3) return
  emit('apply', walls.value, openings.value)
  emit('close')
}
</script>

<template>
  <transition name="modal-fade">
    <div v-if="visible" class="fp-backdrop" @click.self="emit('close')">
      <div class="fp-modal lacquer-card corner-ornament">
        <div class="fp-header">
          <div>
            <span class="brass-kicker">2D 磁吸户型描摹工作台 · 0.1m 精度自动吸附</span>
            <h2>
              <OrientalIcon name="ruler" :size="17" />
              <span>描摹真实户型 · 一键挤出三维东方半剖微缩岛</span>
            </h2>
          </div>
          <button type="button" class="btn-ghost" @click="emit('close')">✕ 关闭</button>
        </div>

        <div class="fp-grid">
          <!-- Left: Interactive 2D Magnetic Grid Canvas -->
          <div class="canvas-col">
            <div class="canvas-toolbar">
              <button
                type="button"
                class="btn-ghost"
                :class="{ active: tool === 'edit' }"
                @click="tool = 'edit'"
              >
                ◆ 拖拽墙角 / 点墙开门窗
              </button>
              <button
                type="button"
                class="btn-ghost"
                :class="{ active: tool === 'draw' }"
                @click="startCustomDraw"
              >
                ◇ 磁吸描点重画多边形
              </button>
              <button
                v-if="tool === 'draw' && draftPoints.length >= 3"
                type="button"
                class="btn-brass"
                @click="finishDraftPolygon"
              >
                ✓ 闭合墙线（{{ draftPoints.length }}点）
              </button>
              <span class="area-pill">当前面积：<strong>{{ liveAreaSqm }} ㎡</strong></span>
            </div>

            <div class="svg-stage-wrap">
              <svg
                :viewBox="`0 0 ${SVG_SIZE} ${SVG_SIZE}`"
                class="fp-svg"
                @pointerdown="onSvgPointerDown"
                @pointermove="onSvgPointerMove"
                @pointerup="onSvgPointerUp"
                @pointerleave="onSvgPointerUp"
              >
                <defs>
                  <pattern id="minorGrid" :width="PX_PER_M * 0.5" :height="PX_PER_M * 0.5" patternUnits="userSpaceOnUse">
                    <path
                      :d="`M ${PX_PER_M * 0.5} 0 L 0 0 0 ${PX_PER_M * 0.5}`"
                      fill="none"
                      stroke="rgba(212,174,106,0.09)"
                      stroke-width="1"
                    />
                  </pattern>
                  <pattern id="majorGrid" :width="PX_PER_M" :height="PX_PER_M" patternUnits="userSpaceOnUse">
                    <rect :width="PX_PER_M" :height="PX_PER_M" fill="url(#minorGrid)" />
                    <path
                      :d="`M ${PX_PER_M} 0 L 0 0 0 ${PX_PER_M}`"
                      fill="none"
                      stroke="rgba(212,174,106,0.2)"
                      stroke-width="1"
                    />
                  </pattern>
                </defs>

                <rect :width="SVG_SIZE" :height="SVG_SIZE" fill="#1a1410" />
                <rect :width="SVG_SIZE" :height="SVG_SIZE" fill="url(#majorGrid)" />

                <!-- Semi-transparent uploaded reference floorplan image -->
                <image
                  v-if="bgImageUrl"
                  :href="bgImageUrl"
                  :x="SVG_SIZE * 0.5 - (bgSpanMeters * PX_PER_M) * 0.5"
                  :y="SVG_SIZE * 0.5 - (bgSpanMeters * PX_PER_M) * 0.5"
                  :width="bgSpanMeters * PX_PER_M"
                  :height="bgSpanMeters * PX_PER_M"
                  :opacity="bgOpacity / 100"
                  preserveAspectRatio="xMidYMid meet"
                />

                <!-- Compass North Indicator -->
                <g transform="translate(36, 36)">
                  <circle r="18" fill="rgba(28,21,17,0.9)" stroke="rgba(197,155,77,0.55)" />
                  <text y="4" text-anchor="middle" fill="#D4AE6A" font-size="11" font-weight="700">北N</text>
                </g>

                <!-- Active Room Polygon -->
                <template v-if="tool === 'edit' && walls.length >= 3">
                  <polygon
                    :points="polygonPointsAttr"
                    fill="rgba(143, 174, 168, 0.14)"
                    stroke="none"
                  />

                  <!-- Wall Segments -->
                  <g
                    v-for="seg in wallSegments"
                    :key="seg.idx"
                    class="wall-seg-group"
                    @pointerdown.stop="selectedWallIdx = seg.idx"
                  >
                    <line
                      :x1="seg.x1"
                      :y1="seg.y1"
                      :x2="seg.x2"
                      :y2="seg.y2"
                      :stroke="selectedWallIdx === seg.idx ? '#F2DFB6' : '#D4AE6A'"
                      :stroke-width="selectedWallIdx === seg.idx ? 9 : 6"
                      stroke-linecap="round"
                    />
                    <!-- Opening badge along wall -->
                    <line
                      v-if="seg.opening"
                      :x1="seg.x1 + (seg.x2 - seg.x1) * (seg.opening.offset - 0.18)"
                      :y1="seg.y1 + (seg.y2 - seg.y1) * (seg.opening.offset - 0.18)"
                      :x2="seg.x1 + (seg.x2 - seg.x1) * (seg.opening.offset + 0.18)"
                      :y2="seg.y1 + (seg.y2 - seg.y1) * (seg.opening.offset + 0.18)"
                      :stroke="seg.opening.type === 'door_open' ? '#CF4338' : '#8FAEA8'"
                      stroke-width="10"
                    />
                    <rect
                      :x="seg.mx - 24"
                      :y="seg.my - 10"
                      width="48"
                      height="20"
                      rx="5"
                      fill="rgba(14,19,23,0.9)"
                      stroke="rgba(212,174,106,0.45)"
                    />
                    <text
                      :x="seg.mx"
                      :y="seg.my + 4"
                      text-anchor="middle"
                      fill="#F1ECE1"
                      font-size="10.5"
                    >
                      {{ seg.lenMeters }}
                    </text>
                  </g>

                  <!-- Draggable Corner Vertices -->
                  <g
                    v-for="([vx, vz], vIdx) in walls"
                    :key="`v_${vIdx}`"
                    class="vertex-handle"
                    @pointerdown.stop="draggingVertexIdx = vIdx"
                  >
                    <circle
                      :cx="meterToSvg(vx, vz)[0]"
                      :cy="meterToSvg(vx, vz)[1]"
                      r="8"
                      fill="#B2352B"
                      stroke="#FFF3DA"
                      stroke-width="2"
                    />
                  </g>
                </template>

                <!-- Drawing Mode Draft Polyline -->
                <template v-if="tool === 'draw'">
                  <polyline
                    v-if="draftPoints.length > 1"
                    :points="draftPolylineAttr"
                    fill="rgba(212,174,106,0.12)"
                    stroke="#D4AE6A"
                    stroke-width="4"
                    stroke-dasharray="6 4"
                  />
                  <circle
                    v-for="([dx, dz], dIdx) in draftPoints"
                    :key="`d_${dIdx}`"
                    :cx="meterToSvg(dx, dz)[0]"
                    :cy="meterToSvg(dx, dz)[1]"
                    :r="dIdx === 0 ? 9 : 6"
                    :fill="dIdx === 0 ? '#67D49C' : '#D4AE6A'"
                    stroke="#1a1410"
                    stroke-width="2"
                  />
                </template>
              </svg>

              <div class="canvas-hint">
                <span v-if="tool === 'edit'">
                  ◆ 拖拽朱砂墙角顶点可自由缩放房间尺寸；点击任意墙段可为其开设冰裂纹花窗或入户门洞。
                </span>
                <span v-else>
                  ◇ 请在网格上依次点击墙角顶点（至少3点），点击绿色起点或上方「闭合墙线」完成绘制。
                </span>
              </div>
            </div>
          </div>

          <!-- Right: Templates, Image Overlay & Wall Opening Inspector -->
          <div class="inspector-col">
            <div class="sub-card">
              <div class="sub-title">① 经典户型一键载入</div>
              <div class="preset-stack">
                <button
                  v-for="p in FLOORPLAN_PRESETS"
                  :key="p.id"
                  type="button"
                  class="preset-btn"
                  @click="loadPreset(p.id)"
                >
                  <div class="preset-row">
                    <strong>{{ p.name }}</strong>
                    <span>{{ p.badge }}</span>
                  </div>
                  <small>{{ p.desc }}</small>
                </button>
              </div>
            </div>

            <div class="sub-card">
              <div class="sub-title">② 上传自家户型参考图叠底描摹</div>
              <label class="upload-box">
                <input type="file" accept="image/*" hidden @change="onUploadFloorplanImage" />
                <span>{{ bgImageUrl ? '✓ 已载入户型底图（点击更换）' : '+ 点击选择本地户型图 PNG / JPG' }}</span>
              </label>
              <div v-if="bgImageUrl" class="overlay-sliders">
                <div class="sl-row">
                  <span>叠底透明度 {{ bgOpacity }}%</span>
                  <input v-model.number="bgOpacity" type="range" min="10" max="90" />
                </div>
                <div class="sl-row">
                  <span>底图对应跨度 {{ bgSpanMeters.toFixed(1) }}m</span>
                  <input v-model.number="bgSpanMeters" type="range" min="4" max="8" step="0.2" />
                </div>
              </div>
            </div>

            <div class="sub-card">
              <div class="sub-title">
                ③ 选中墙段 #{{ selectedWallIdx + 1 }} 门窗洞口设置（含 9 款传统轩窗隔扇）
              </div>
              <div class="op-grid">
                <button
                  type="button"
                  class="btn-ghost"
                  :class="{ active: !selectedWallOpening }"
                  @click="setWallOpeningType('none')"
                >
                  素雅实墙
                </button>
                <button
                  type="button"
                  class="btn-ghost"
                  :class="{ active: selectedWallOpening?.type === 'door_open' }"
                  @click="setWallOpeningType('door_open')"
                >
                  入户敞门洞
                </button>
                <button
                  v-for="ws in WINDOW_STYLES"
                  :key="ws.type"
                  type="button"
                  class="btn-ghost"
                  :class="{ active: selectedWallOpening?.type === ws.type }"
                  @click="setWallOpeningType(ws.type)"
                >
                  {{ ws.stainedGlass ? '◆ ' : '' }}{{ ws.name.slice(0, 8) }}
                </button>
              </div>

              <div v-if="selectedWallOpening" class="sl-row" style="margin-top: 9px">
                <span>洞口沿墙偏移 {{ Math.round(selectedWallOpening.offset * 100) }}%</span>
                <input
                  v-model.number="selectedWallOpening.offset"
                  type="range"
                  min="0.22"
                  max="0.78"
                  step="0.02"
                />
              </div>
            </div>

            <button type="button" class="btn-brass apply-full-btn" @click="confirmApply">
              <OrientalIcon name="check" :size="14" />
              <span>应用户型并生成三维半剖微缩岛</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.fp-backdrop {
  position: fixed;
  inset: 0;
  z-index: 95;
  background: rgba(6, 9, 12, 0.78);
  backdrop-filter: blur(8px);
  display: grid;
  place-items: center;
  padding: 20px;
}

.fp-modal {
  width: min(980px, 96vw);
  max-height: 92vh;
  overflow-y: auto;
  padding: 20px 22px;
  border-top: 3px solid var(--cinnabar-bright);
  background: var(--bg-lacquer-elevated);
}

.fp-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 14px;
}
.fp-header h2 {
  font-size: 19px;
  margin-top: 3px;
  color: var(--xuan);
}

.fp-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.95fr;
  gap: 18px;
}

.canvas-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}
.area-pill {
  margin-left: auto;
  font-size: 12px;
  color: var(--celadon);
}
.area-pill strong {
  color: var(--brass-bright);
  font-size: 14px;
}

.svg-stage-wrap {
  border: 1px solid var(--brass-border);
  border-radius: 6px;
  overflow: hidden;
  background: #1a1410;
}
.fp-svg {
  width: 100%;
  aspect-ratio: 1 / 1;
  display: block;
  touch-action: none;
  cursor: crosshair;
}
.wall-seg-group {
  cursor: pointer;
}
.vertex-handle {
  cursor: grab;
}
.canvas-hint {
  padding: 8px 12px;
  font-size: 11.5px;
  color: var(--ink-muted);
  border-top: 1px solid var(--border-subtle);
  background: var(--surface-input);
}

.inspector-col {
  display: flex;
  flex-direction: column;
  gap: 11px;
}
.sub-card {
  padding: 11px 13px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(212, 174, 106, 0.2);
}
.sub-title {
  font-size: 12px;
  font-weight: 700;
  color: var(--brass);
  margin-bottom: 8px;
}

.preset-stack {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.preset-btn {
  text-align: left;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.09);
  background: rgba(255, 255, 255, 0.03);
  cursor: pointer;
  transition: all 0.18s ease;
}
.preset-btn:hover {
  border-color: var(--brass);
  background: var(--brass-soft);
}
.preset-row {
  display: flex;
  justify-content: space-between;
  font-size: 12.5px;
  margin-bottom: 3px;
}
.preset-row span {
  font-size: 11px;
  color: var(--celadon);
}
.preset-btn small {
  font-size: 11px;
  color: var(--ink-muted);
  line-height: 1.4;
  display: block;
}

.upload-box {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10px;
  border-radius: 8px;
  border: 1px dashed var(--brass-border-strong);
  background: rgba(212, 174, 106, 0.06);
  font-size: 12px;
  color: var(--brass-bright);
  cursor: pointer;
}
.overlay-sliders {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.sl-row {
  font-size: 11px;
  color: var(--xuan-soft);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.op-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}

.apply-full-btn {
  margin-top: auto;
  padding: 12px;
  font-size: 14px;
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.2s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

@media (max-width: 860px) {
  .fp-grid {
    grid-template-columns: 1fr;
  }
}
</style>
