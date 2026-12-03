<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { EraTectonicDto } from '@/types/api'

const props = defineProps<{
  tectonics: EraTectonicDto[]
  activeEraIndex: number
}>()

const emit = defineEmits<{
  (e: 'selectEra', index: number): void
}>()

const canvasEl = ref<HTMLCanvasElement | null>(null)
const morphPos = ref<number>(props.activeEraIndex)
const showAlgorithmGrid = ref<boolean>(true)
const showSightlineCone = ref<boolean>(true)
const showDimensions = ref<boolean>(true)

let resizeObserver: ResizeObserver | null = null
let animRaf = 0
let targetMorph = props.activeEraIndex

watch(
  () => props.activeEraIndex,
  (nextIdx) => {
    targetMorph = nextIdx
    startSmoothTween()
  },
)

function startSmoothTween() {
  cancelAnimationFrame(animRaf)
  const step = () => {
    const diff = targetMorph - morphPos.value
    if (Math.abs(diff) < 0.004) {
      morphPos.value = targetMorph
      drawBlueprint()
      return
    }
    morphPos.value += diff * 0.16
    drawBlueprint()
    animRaf = requestAnimationFrame(step)
  }
  animRaf = requestAnimationFrame(step)
}

function onContinuousDrag() {
  cancelAnimationFrame(animRaf)
  targetMorph = morphPos.value
  const nearest = Math.round(morphPos.value)
  if (nearest !== props.activeEraIndex) {
    emit('selectEra', nearest)
  }
  drawBlueprint()
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t
}

const interpolated = computed(() => {
  const list = props.tectonics
  if (!list.length) return null
  const clamped = Math.max(0, Math.min(list.length - 1, morphPos.value))
  const i0 = Math.floor(clamped)
  const i1 = Math.min(list.length - 1, i0 + 1)
  const f = clamped - i0
  const a = list[i0]
  const b = list[i1]
  const weights = (a.roofCurveWeights || [0, 0.2, 0.45, 0.72, 1]).map((w, idx) =>
    lerp(w, b.roofCurveWeights?.[idx] ?? w, f),
  )
  return {
    dominant: f < 0.5 ? a : b,
    blendFactor: f,
    i0,
    i1,
    dougongRatio: lerp(a.dougongHeightRatio, b.dougongHeightRatio, f),
    eaveOverhangM: lerp(a.eaveOverhangM, b.eaveOverhangM, f),
    roofPitchRatio: lerp(a.roofPitchRatio, b.roofPitchRatio, f),
    columnLeanPermille: lerp(a.columnLeanPermille, b.columnLeanPermille, f),
    cornerRiseMm: Math.round(lerp(a.cornerRiseMm, b.cornerRiseMm, f)),
    intercolumnarSets: Math.round(lerp(a.intercolumnarSets, b.intercolumnarSets, f)),
    eyeHeightM: lerp(a.eyeHeightM, b.eyeHeightM, f),
    windowSillM: lerp(a.windowSillM, b.windowSillM, f),
    weights,
  }
})

function drawDimensionLine(
  ctx: CanvasRenderingContext2D,
  x1: number,
  y1: number,
  x2: number,
  y2: number,
  label: string,
  color: string,
  labelOffset: [number, number] = [0, -7],
) {
  ctx.save()
  ctx.strokeStyle = color
  ctx.fillStyle = color
  ctx.lineWidth = 1.15
  ctx.beginPath()
  ctx.moveTo(x1, y1)
  ctx.lineTo(x2, y2)
  ctx.stroke()

  const ang = Math.atan2(y2 - y1, x2 - x1)
  const nx = -Math.sin(ang) * 4.5
  const ny = Math.cos(ang) * 4.5
  ctx.beginPath()
  ctx.moveTo(x1 - nx, y1 - ny)
  ctx.lineTo(x1 + nx, y1 + ny)
  ctx.moveTo(x2 - nx, y2 - ny)
  ctx.lineTo(x2 + nx, y2 + ny)
  ctx.stroke()

  ctx.font = '600 11px "PingFang SC", "Noto Serif SC", sans-serif'
  ctx.textAlign = 'center'
  ctx.fillText(label, (x1 + x2) * 0.5 + labelOffset[0], (y1 + y2) * 0.5 + labelOffset[1])
  ctx.restore()
}

function drawBlueprint() {
  const canvas = canvasEl.value
  const state = interpolated.value
  if (!canvas || !state) return
  const rect = canvas.getBoundingClientRect()
  if (rect.width < 40 || rect.height < 40) return

  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  canvas.width = Math.round(rect.width * dpr)
  canvas.height = Math.round(rect.height * dpr)

  const ctx = canvas.getContext('2d')
  if (!ctx) return
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

  const W = rect.width
  const H = rect.height

  // 1. Warm Song-Dynasty Palace-Lacquer & Gilt Architectural Drafting Surface
  const bgGrad = ctx.createRadialGradient(W * 0.5, H * 0.45, 30, W * 0.5, H * 0.5, W * 0.68)
  bgGrad.addColorStop(0, '#221712')
  bgGrad.addColorStop(1, '#120C09')
  ctx.fillStyle = bgGrad
  ctx.fillRect(0, 0, W, H)

  // Subtle architectural modular grid (营造尺泥金方格网)
  ctx.strokeStyle = 'rgba(214, 178, 106, 0.075)'
  ctx.lineWidth = 1
  const gridStep = 28
  ctx.beginPath()
  for (let gx = 0; gx < W; gx += gridStep) {
    ctx.moveTo(gx, 0)
    ctx.lineTo(gx, H)
  }
  for (let gy = 0; gy < H; gy += gridStep) {
    ctx.moveTo(0, gy)
    ctx.lineTo(W, gy)
  }
  ctx.stroke()

  // Coordinate system: meters -> pixels
  // Span = 8.4m clear bay depth, centered at cx
  const ppm = Math.min((W - 220) / 14.2, (H - 150) / 10.2)
  const cx = W * 0.5
  const groundY = H * 0.80

  // Platform height: high rammed-earth terrace in Qin-Han -> Xumi stone plinth in Tang-Song-Qing
  const hanWeight = Math.max(0, 1 - morphPos.value)
  const plinthH_m = 0.44 + hanWeight * 0.48
  const plinthTopY = groundY - plinthH_m * ppm
  const halfSpanM = 4.15
  const colFootLeftX = cx - halfSpanM * ppm
  const colFootRightX = cx + halfSpanM * ppm

  // Ground line
  ctx.strokeStyle = 'rgba(212, 174, 106, 0.35)'
  ctx.lineWidth = 1.5
  ctx.beginPath()
  ctx.moveTo(cx - 7.2 * ppm, groundY)
  ctx.lineTo(cx + 7.2 * ppm, groundY)
  ctx.stroke()

  // 2. Plinth (夯土崇台 vs 须弥石座)
  const plinthW = (halfSpanM + 1.45 + hanWeight * 0.45) * ppm
  ctx.fillStyle = hanWeight > 0.4 ? 'rgba(138, 104, 72, 0.42)' : 'rgba(92, 104, 112, 0.42)'
  ctx.strokeStyle = '#D4AE6A'
  ctx.lineWidth = 1.4
  ctx.beginPath()
  ctx.moveTo(cx - plinthW, groundY)
  ctx.lineTo(cx - plinthW + hanWeight * 12, plinthTopY)
  ctx.lineTo(cx + plinthW - hanWeight * 12, plinthTopY)
  ctx.lineTo(cx + plinthW, groundY)
  ctx.closePath()
  ctx.fill()
  ctx.stroke()

  // Column stone bases (覆盆莲瓣柱础)
  for (const bx of [colFootLeftX, colFootRightX]) {
    ctx.fillStyle = 'rgba(212, 174, 106, 0.28)'
    ctx.beginPath()
    ctx.ellipse(bx, plinthTopY, 0.26 * ppm, 0.08 * ppm, 0, Math.PI, 0)
    ctx.fill()
    ctx.stroke()
  }

  // 3. Eave Columns with Inward Lean (侧脚) & Entasis (梭柱收分)
  // Column height increases from Tang (~4.8m) to Qing (~5.6m)
  const colH_m = lerp(4.55, 5.55, Math.min(1, morphPos.value / 3))
  const leanOffsetPx = (state.columnLeanPermille / 1000) * colH_m * ppm * 3.8 // magnified 3.8x visually with true‰ label so lean is crystal clear!
  const colTopY = plinthTopY - colH_m * ppm
  const colTopLeftX = colFootLeftX + leanOffsetPx
  const colTopRightX = colFootRightX - leanOffsetPx
  const colRadPx = Math.max(5, 0.19 * ppm)

  // Vertical reference plumb line for 侧脚
  if (showDimensions.value && state.columnLeanPermille > 0.5) {
    ctx.save()
    ctx.setLineDash([4, 4])
    ctx.strokeStyle = 'rgba(143, 174, 168, 0.55)'
    ctx.beginPath()
    ctx.moveTo(colFootLeftX, plinthTopY)
    ctx.lineTo(colFootLeftX, colTopY - 12)
    ctx.stroke()
    ctx.fillStyle = '#8FAEA8'
    ctx.font = '10.5px "PingFang SC", sans-serif'
    ctx.textAlign = 'right'
    ctx.fillText(
      `侧脚内倾 ${state.columnLeanPermille.toFixed(1)}‰ · 角柱生起 +${state.cornerRiseMm}mm`,
      colFootLeftX - 10,
      colTopY + 18,
    )
    ctx.restore()
  }

  // Draw Left & Right Eave Columns
  for (const [fx, tx] of [
    [colFootLeftX, colTopLeftX],
    [colFootRightX, colTopRightX],
  ]) {
    ctx.fillStyle = 'rgba(182, 82, 58, 0.62)'
    ctx.strokeStyle = '#F0C987'
    ctx.lineWidth = 1.4
    ctx.beginPath()
    ctx.moveTo(fx - colRadPx, plinthTopY)
    ctx.lineTo(tx - colRadPx * 0.86, colTopY)
    ctx.lineTo(tx + colRadPx * 0.86, colTopY)
    ctx.lineTo(fx + colRadPx, plinthTopY)
    ctx.closePath()
    ctx.fill()
    ctx.stroke()
  }

  // Tie Beam (阑额 + 普拍枋)
  ctx.fillStyle = 'rgba(196, 128, 72, 0.35)'
  ctx.strokeStyle = 'rgba(240, 201, 135, 0.75)'
  ctx.fillRect(colTopLeftX, colTopY - 0.18 * ppm, colTopRightX - colTopLeftX, 0.18 * ppm)
  ctx.strokeRect(colTopLeftX, colTopY - 0.18 * ppm, colTopRightX - colTopLeftX, 0.18 * ppm)

  // 4. Parametric Dougong Bracket Sets (柱头铺作层：高度按 dougongRatio * colH 实时缩放！)
  const dgH_m = colH_m * state.dougongRatio
  const dgTopY = colTopY - dgH_m * ppm
  const eaveOutPx = state.eaveOverhangM * ppm

  const drawDougongCluster = (baseX: number, dir: -1 | 1) => {
    const tiers = state.dougongRatio > 0.4 ? 4 : state.dougongRatio > 0.25 ? 3 : 2
    const tierH = (dgH_m * ppm) / tiers
    // Lu-dou (栌斗)
    ctx.fillStyle = 'rgba(207, 67, 56, 0.75)'
    ctx.strokeStyle = '#F6DFB2'
    ctx.lineWidth = 1.2
    const ldW = colRadPx * 2.5
    ctx.fillRect(baseX - ldW * 0.5, colTopY - tierH * 0.75, ldW, tierH * 0.75)
    ctx.strokeRect(baseX - ldW * 0.5, colTopY - tierH * 0.75, ldW, tierH * 0.75)

    // Cantilevered Hua-gong tiers
    for (let t = 1; t <= tiers; t++) {
      const reach = (t / tiers) * Math.min(eaveOutPx * 0.62, dgH_m * ppm * 1.35)
      const y = colTopY - t * tierH
      ctx.fillStyle = t % 2 === 0 ? 'rgba(212, 174, 106, 0.55)' : 'rgba(178, 53, 43, 0.65)'
      ctx.beginPath()
      ctx.rect(baseX - reach * (dir < 0 ? 1 : 0.45), y, reach * 1.45, tierH * 0.68)
      ctx.fill()
      ctx.stroke()
    }

    // Tang / Song Diagonal Lever Arm "下昂" (Xia-Ang)!
    if (state.dougongRatio >= 0.27) {
      ctx.save()
      ctx.strokeStyle = '#FFD98E'
      ctx.lineWidth = state.dougongRatio > 0.42 ? 3.4 : 2.2
      const angOut = Math.min(eaveOutPx * 0.72, dgH_m * ppm * 1.45)
      ctx.beginPath()
      ctx.moveTo(baseX - dir * angOut * 0.55, dgTopY - tierH * 0.2)
      ctx.lineTo(baseX + dir * angOut, colTopY - tierH * 0.3)
      ctx.stroke()
      if (state.dougongRatio > 0.42) {
        // Double Xia-Ang for Foguang Temple 7-Puzuo!
        ctx.beginPath()
        ctx.moveTo(baseX - dir * angOut * 0.45, dgTopY + tierH * 0.45)
        ctx.lineTo(baseX + dir * angOut * 0.86, colTopY + tierH * 0.05)
        ctx.stroke()
      }
      ctx.restore()
    }
  }

  drawDougongCluster(colTopLeftX, -1)
  drawDougongCluster(colTopRightX, 1)

  // Intercolumnar Bracket Sets (补间铺作 / 平身科朵数: 1 -> 2 -> 5)
  const interCount = state.intercolumnarSets
  for (let k = 1; k <= interCount; k++) {
    const ix = lerp(colTopLeftX, colTopRightX, k / (interCount + 1))
    const miniW = Math.max(8, dgH_m * ppm * 0.55)
    const miniH = dgH_m * ppm * 0.68
    ctx.fillStyle = 'rgba(212, 174, 106, 0.26)'
    ctx.strokeStyle = 'rgba(212, 174, 106, 0.65)'
    ctx.fillRect(ix - miniW * 0.5, colTopY - miniH, miniW, miniH)
    ctx.strokeRect(ix - miniW * 0.5, colTopY - miniH, miniW, miniH)
  }

  // 5. Roof Frame & Curvature (举折 vs 举架)
  const eaveLeftX = colTopLeftX - eaveOutPx
  const eaveRightX = colTopRightX + eaveOutPx
  const eaveY = dgTopY
  const totalRoofSpanPx = eaveRightX - eaveLeftX
  const ridgeRisePx = (colTopRightX - colTopLeftX + eaveOutPx * 0.75) * state.roofPitchRatio
  const ridgeY = eaveY - ridgeRisePx

  // Compute purlin points (槫点: 0=eave, 1..3=rafter steps, 4=ridge)
  const leftPurlins: [number, number][] = []
  const rightPurlins: [number, number][] = []
  const steps = 4
  for (let s = 0; s <= steps; s++) {
    const u = s / steps
    const wy = state.weights[s] ?? u
    // Add slight corner fly-eave upturn near u=0
    const flyLift = s === 0 ? (0.12 + (1 - Math.abs(morphPos.value - 2) * 0.25) * 0.08) * ppm : 0
    const py = eaveY - wy * ridgeRisePx - flyLift
    leftPurlins.push([lerp(eaveLeftX, cx, u), py])
    rightPurlins.push([lerp(eaveRightX, cx, u), py])
  }

  // Algorithm Construction Overlay (宋举折顶向下折线 vs 唐人字大叉手 vs 清五七九举阶梯)
  if (showAlgorithmGrid.value) {
    ctx.save()
    const algo = state.dominant.roofCurveAlgorithm
    if (algo === 'SONG_JUZHE' || algo === 'EARLY_JUZHE') {
      // Draw straight reference chord from Ridge to Eave + downward 1/10, 1/20, 1/40 deflection arrows!
      ctx.setLineDash([5, 4])
      ctx.strokeStyle = 'rgba(143, 174, 168, 0.72)'
      ctx.lineWidth = 1.2
      ctx.beginPath()
      ctx.moveTo(cx, ridgeY)
      ctx.lineTo(eaveLeftX, eaveY)
      ctx.moveTo(cx, ridgeY)
      ctx.lineTo(eaveRightX, eaveY)
      ctx.stroke()
      ctx.setLineDash([])

      for (let s = 1; s < steps; s++) {
        const u = s / steps
        const chordY = lerp(eaveY, ridgeY, u)
        const [px, py] = rightPurlins[s]
        ctx.strokeStyle = '#8FAEA8'
        ctx.beginPath()
        ctx.moveTo(px, chordY)
        ctx.lineTo(px, py)
        ctx.stroke()
      }
      ctx.fillStyle = '#8FAEA8'
      ctx.font = '600 11px "PingFang SC", sans-serif'
      ctx.textAlign = 'left'
      ctx.fillText(
        algo === 'EARLY_JUZHE'
          ? '唐制：平缓举高 (1:4.8) + 平梁人字「大叉手」三角传力（无蜀柱）'
          : '宋《营造法式》自上而下「举折法」：先连脊橑直线，再按 H/10、H/20 向下折出反宇凹曲',
        cx - totalRoofSpanPx * 0.34,
        ridgeY - 14,
      )
    } else if (algo === 'QING_JUJIA') {
      // Draw Qing bottom-up stepped 5-ju, 7-ju, 9-ju right triangles!
      ctx.strokeStyle = 'rgba(242, 223, 182, 0.78)'
      ctx.lineWidth = 1.2
      const juLabels = ['五举(0.5)', '六五举', '七五举', '九举(0.9)']
      for (let s = 0; s < steps; s++) {
        const [x0, y0] = rightPurlins[s]
        const [x1, y1] = rightPurlins[s + 1]
        ctx.beginPath()
        ctx.moveTo(x0, y0)
        ctx.lineTo(x1, y0)
        ctx.lineTo(x1, y1)
        ctx.stroke()
        if (s === 0 || s === 3) {
          ctx.fillStyle = '#F2DFB6'
          ctx.font = '10px "PingFang SC", sans-serif'
          ctx.fillText(juLabels[s], (x0 + x1) * 0.5, y0 + 12)
        }
      }
      ctx.fillStyle = '#F2DFB6'
      ctx.font = '600 11px "PingFang SC", sans-serif'
      ctx.textAlign = 'center'
      ctx.fillText('清《工程做法则例》自下而上「举架法」：五举→七举→九举层累陡升', cx, ridgeY - 14)
    }
    ctx.restore()
  }

  // Interior Timber Beam Frame (月梁 / 平梁 + 大叉手 vs 瓜柱叠梁)
  const mainBeamY = dgTopY + 0.08 * ppm
  ctx.strokeStyle = '#D4AE6A'
  ctx.lineWidth = 4
  ctx.beginPath()
  ctx.moveTo(colTopLeftX - 0.15 * ppm, mainBeamY)
  ctx.lineTo(colTopRightX + 0.15 * ppm, mainBeamY)
  ctx.stroke()

  const upperBeamY = lerp(mainBeamY, ridgeY, 0.52)
  const upperHalfW = (colTopRightX - colTopLeftX) * 0.27
  ctx.lineWidth = 3.2
  ctx.beginPath()
  ctx.moveTo(cx - upperHalfW, upperBeamY)
  ctx.lineTo(cx + upperHalfW, upperBeamY)
  ctx.stroke()

  if (morphPos.value >= 0.5 && morphPos.value <= 1.65) {
    // Tang Signature Inverted-V "大叉手" (Da Chashou) without king post!
    ctx.strokeStyle = '#FF6B57'
    ctx.lineWidth = 3.2
    ctx.beginPath()
    ctx.moveTo(cx - upperHalfW * 0.85, upperBeamY)
    ctx.lineTo(cx, ridgeY + 4)
    ctx.lineTo(cx + upperHalfW * 0.85, upperBeamY)
    ctx.stroke()
    ctx.fillStyle = '#FF8A78'
    ctx.font = '600 10.5px "PingFang SC", sans-serif'
    ctx.textAlign = 'center'
    ctx.fillText('人字大叉手', cx, (upperBeamY + ridgeY) * 0.5 + 10)
  } else {
    // King Post / Melon Posts (蜀柱 / 驼峰 / 瓜柱)
    ctx.strokeStyle = '#D4AE6A'
    ctx.lineWidth = 2.6
    ctx.beginPath()
    ctx.moveTo(cx, upperBeamY)
    ctx.lineTo(cx, ridgeY + 4)
    ctx.moveTo(cx - upperHalfW * 0.9, mainBeamY)
    ctx.lineTo(cx - upperHalfW * 0.9, upperBeamY)
    ctx.moveTo(cx + upperHalfW * 0.9, mainBeamY)
    ctx.lineTo(cx + upperHalfW * 0.9, upperBeamY)
    ctx.stroke()
  }

  // Draw Curved Tile Roof Silhouette
  ctx.save()
  ctx.fillStyle = 'rgba(42, 54, 64, 0.78)'
  ctx.strokeStyle = '#F2DFB6'
  ctx.lineWidth = 2.6
  ctx.beginPath()
  ctx.moveTo(leftPurlins[0][0], leftPurlins[0][1])
  for (let s = 1; s <= steps; s++) {
    ctx.lineTo(leftPurlins[s][0], leftPurlins[s][1])
  }
  for (let s = steps - 1; s >= 0; s--) {
    ctx.lineTo(rightPurlins[s][0], rightPurlins[s][1])
  }
  // Thickness return
  for (let s = 0; s <= steps; s++) {
    ctx.lineTo(rightPurlins[s][0], rightPurlins[s][1] + 9)
  }
  for (let s = steps - 1; s >= 0; s--) {
    ctx.lineTo(leftPurlins[s][0], leftPurlins[s][1] + 9)
  }
  ctx.closePath()
  ctx.fill()
  ctx.stroke()

  // Owl-tail Chiwen finials on ridge (鸱吻)
  ctx.fillStyle = '#D4AE6A'
  ctx.fillRect(cx - 8, ridgeY - 10, 16, 10)
  ctx.restore()

  // 6. Interior Posture × Window Sill Sightline Coupling (席地跪坐 0.55m -> 垂足高坐 1.15m)
  if (showSightlineCone.value) {
    const sillY = plinthTopY - state.windowSillM * ppm * 1.65 // scaled gently for human legibility inside 5m hall
    const winTopY = sillY - 1.35 * ppm
    const winWallX = colFootLeftX + leanOffsetPx * 0.35

    // Sill apron wall (槛墙)
    ctx.fillStyle = 'rgba(212, 174, 106, 0.25)'
    ctx.strokeStyle = '#D4AE6A'
    ctx.lineWidth = 1.6
    ctx.fillRect(winWallX - 4, sillY, 8, plinthTopY - sillY)
    ctx.strokeRect(winWallX - 4, sillY, 8, plinthTopY - sillY)

    // Lattice window opening
    ctx.strokeStyle = '#8FAEA8'
    ctx.lineWidth = 2.2
    ctx.beginPath()
    ctx.moveTo(winWallX, sillY)
    ctx.lineTo(winWallX, winTopY)
    ctx.stroke()

    // Human silhouette + Furniture inside hall
    const personX = cx - 1.35 * ppm
    const eyeY = plinthTopY - state.eyeHeightM * ppm * 1.65
    const seatH_px = Math.max(6, (state.eyeHeightM - 0.45) * ppm * 1.3)

    // Seat & Table silhouette
    ctx.strokeStyle = '#F2DFB6'
    ctx.fillStyle = 'rgba(212, 174, 106, 0.32)'
    ctx.lineWidth = 1.6
    // Seat / Mat
    ctx.fillRect(personX - 14, plinthTopY - seatH_px, 28, seatH_px)
    // Desk / Low An in front of person toward window
    const deskH_px = seatH_px + 0.28 * ppm * 1.4
    ctx.beginPath()
    ctx.moveTo(personX - 48, plinthTopY - deskH_px)
    ctx.lineTo(personX - 20, plinthTopY - deskH_px)
    ctx.moveTo(personX - 44, plinthTopY - deskH_px)
    ctx.lineTo(personX - 44, plinthTopY)
    ctx.moveTo(personX - 24, plinthTopY - deskH_px)
    ctx.lineTo(personX - 24, plinthTopY)
    ctx.stroke()

    // Person head & torso
    ctx.fillStyle = '#F6E2B5'
    ctx.beginPath()
    ctx.arc(personX, eyeY, 6.5, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.moveTo(personX, eyeY + 7)
    ctx.lineTo(personX, plinthTopY - seatH_px)
    ctx.stroke()

    // Golden Sightline Cone passing cleanly over the window sill to exterior bamboo/courtyard!
    const coneGrad = ctx.createLinearGradient(personX, eyeY, winWallX - 110, eyeY - 25)
    coneGrad.addColorStop(0, 'rgba(246, 226, 181, 0.34)')
    coneGrad.addColorStop(1, 'rgba(143, 174, 168, 0.02)')
    ctx.fillStyle = coneGrad
    ctx.beginPath()
    ctx.moveTo(personX, eyeY)
    ctx.lineTo(winWallX - 95, winTopY + 8)
    ctx.lineTo(winWallX - 95, sillY + 4)
    ctx.closePath()
    ctx.fill()

    ctx.strokeStyle = 'rgba(246, 226, 181, 0.65)'
    ctx.setLineDash([3, 3])
    ctx.beginPath()
    ctx.moveTo(personX, eyeY)
    ctx.lineTo(winWallX - 95, (winTopY + sillY) * 0.5)
    ctx.stroke()
    ctx.setLineDash([])

    ctx.fillStyle = '#F6E2B5'
    ctx.font = '600 11px "PingFang SC", sans-serif'
    ctx.textAlign = 'left'
    ctx.fillText(
      `${state.dominant.postureLabel}（视高 ${state.eyeHeightM.toFixed(2)}m ↔ 窗槛 ${state.windowSillM.toFixed(2)}m）`,
      personX + 14,
      eyeY + 4,
    )
  }

  // 7. Key Engineering Dimension Callouts
  if (showDimensions.value) {
    const dimX = colTopRightX + eaveOutPx + 26
    drawDimensionLine(
      ctx,
      dimX,
      colTopY,
      dimX,
      plinthTopY,
      `柱高 ${colH_m.toFixed(2)}m`,
      '#9CA8AC',
      [34, 4],
    )
    drawDimensionLine(
      ctx,
      dimX,
      dgTopY,
      dimX,
      colTopY,
      `铺作 ${(state.dougongRatio * 100).toFixed(0)}%`,
      '#FF7B6B',
      [34, 4],
    )
    drawDimensionLine(
      ctx,
      colTopLeftX,
      eaveY - 22,
      eaveLeftX,
      eaveY - 22,
      `出檐 ${state.eaveOverhangM.toFixed(2)}m`,
      '#F2DFB6',
      [0, -7],
    )
  }
}

onMounted(() => {
  drawBlueprint()
  if (canvasEl.value?.parentElement) {
    resizeObserver = new ResizeObserver(() => drawBlueprint())
    resizeObserver.observe(canvasEl.value.parentElement)
  }
})

onBeforeUnmount(() => {
  cancelAnimationFrame(animRaf)
  resizeObserver?.disconnect()
})
</script>

<template>
  <div class="morpher-wrap">
    <canvas ref="canvasEl" class="blueprint-canvas"></canvas>

    <!-- Top Blueprint Overlay Legend & Layer Switches -->
    <div v-if="interpolated" class="bp-top-bar lacquer-card">
      <div class="bp-meta">
        <span class="cinnabar-seal">营造测绘剖面</span>
        <div>
          <strong>{{ interpolated.dominant.representativeMonument }}</strong>
          <small>{{ interpolated.dominant.classicTreatise }} · {{ interpolated.dominant.modularSystem }}</small>
        </div>
      </div>

      <div class="bp-toggles">
        <label class="chk-pill">
          <input v-model="showAlgorithmGrid" type="checkbox" @change="drawBlueprint" />
          <span>举折/举架推演网</span>
        </label>
        <label class="chk-pill">
          <input v-model="showSightlineCone" type="checkbox" @change="drawBlueprint" />
          <span>跪坐→高坐穿窗视高锥</span>
        </label>
        <label class="chk-pill">
          <input v-model="showDimensions" type="checkbox" @change="drawBlueprint" />
          <span>大木法式标尺</span>
        </label>
      </div>
    </div>

    <!-- Continuous Morphing Scrubber & 4 Quantitative Gauges -->
    <div v-if="interpolated" class="bp-bottom-hud lacquer-card">
      <div class="scrub-row">
        <span class="brass-kicker">连续参数变形推演（支持无级拖动观察唐→宋→清大木骨相渐变）：</span>
        <input
          v-model.number="morphPos"
          type="range"
          min="0"
          :max="Math.max(1, tectonics.length - 1)"
          step="0.02"
          class="continuous-slider"
          @input="onContinuousDrag"
        />
      </div>

      <div class="gauge-strip">
        <div class="g-item">
          <span>铺作高 : 檐柱高</span>
          <strong>{{ (interpolated.dougongRatio * 100).toFixed(1) }}%</strong>
          <small>补间 {{ interpolated.intercolumnarSets }} 朵/攒</small>
        </div>
        <div class="g-item">
          <span>屋檐水平悬挑</span>
          <strong>{{ interpolated.eaveOverhangM.toFixed(2) }} m</strong>
          <small>护壁排雨挑深</small>
        </div>
        <div class="g-item">
          <span>屋顶举高跨度比</span>
          <strong>1 : {{ (1 / interpolated.roofPitchRatio).toFixed(2) }}</strong>
          <small>{{ interpolated.dominant.roofCurveAlgorithm }}</small>
        </div>
        <div class="g-item">
          <span>坐姿视高 ↔ 窗槛</span>
          <strong>{{ interpolated.eyeHeightM.toFixed(2) }}m / {{ interpolated.windowSillM.toFixed(2) }}m</strong>
          <small>{{ interpolated.dominant.windowStyle }}</small>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.morpher-wrap {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.blueprint-canvas {
  width: 100%;
  height: 100%;
  display: block;
}

.bp-top-bar {
  position: absolute;
  top: 16px;
  left: 36px;
  right: 36px;
  z-index: 16;
  padding: 10px 16px;
  background: rgba(20, 14, 11, 0.78);
  border: none;
  border-bottom: 1px solid rgba(214, 178, 106, 0.28);
  border-radius: 2px;
  box-shadow: none;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.bp-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}
.bp-meta strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 14px;
  color: #f4dca6;
}
.bp-meta small {
  font-size: 11.5px;
  color: #b7a68f;
}

.bp-toggles {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.chk-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 2px;
  background: rgba(28, 20, 16, 0.75);
  border: 1px solid rgba(214, 178, 106, 0.3);
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: #ece0cb;
  cursor: pointer;
}
.chk-pill input {
  accent-color: #c59b4d;
}

.bp-bottom-hud {
  position: absolute;
  bottom: 18px;
  left: 50%;
  transform: translateX(-50%);
  width: min(940px, calc(100% - 72px));
  z-index: 16;
  padding: 12px 18px;
  background: rgba(18, 13, 10, 0.84);
  border: none;
  border-top: 1px solid rgba(214, 178, 106, 0.34);
  border-bottom: 1px solid rgba(214, 178, 106, 0.16);
  border-radius: 2px;
  box-shadow: none;
}

.scrub-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}
.continuous-slider {
  flex: 1;
  accent-color: #b83730;
}

.gauge-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0;
  border-top: 1px solid rgba(214, 178, 106, 0.2);
  padding-top: 8px;
}
.g-item {
  background: transparent;
  border: none;
  border-radius: 0;
  padding: 2px 12px;
}
.g-item:not(:last-child) {
  border-right: 1px solid rgba(214, 178, 106, 0.16);
}
.g-item span {
  display: block;
  font-size: 10.5px;
  color: #a99982;
}
.g-item strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 15px;
  color: #f3d79b;
  margin: 2px 0;
}
.g-item small {
  display: block;
  font-size: 10.5px;
  color: #8faea8;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

@media (max-width: 1024px) {
  .bp-top-bar {
    left: 16px;
    right: 16px;
  }
  .bp-bottom-hud {
    width: calc(100% - 32px);
  }
  .gauge-strip {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }
}
</style>
