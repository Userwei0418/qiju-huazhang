<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import type { VernacularRegionDto } from '@/types/api'

const props = defineProps<{
  regions: VernacularRegionDto[]
}>()

const router = useRouter()
const selectedCode = ref<string>('gan_central')
const seasonMode = ref<'SUMMER_WIND' | 'WINTER_SUN' | 'PLUM_RAIN'>('SUMMER_WIND')
const simCanvas = ref<HTMLCanvasElement | null>(null)

const currentRegion = computed<VernacularRegionDto | undefined>(
  () => props.regions.find((r) => r.regionCode === selectedCode.value) || props.regions[0],
)

interface SimParticle {
  x: number
  y: number
  vx: number
  vy: number
  life: number
  maxLife: number
  temp: number // 0 cool cyan -> 1 warm amber
}

const particles: SimParticle[] = []
let rafId = 0
let clockSec = 0

function resetParticles() {
  particles.length = 0
  for (let i = 0; i < 46; i++) {
    particles.push({
      x: Math.random(),
      y: Math.random(),
      vx: 0,
      vy: 0,
      life: Math.random() * 100,
      maxLife: 85 + Math.random() * 55,
      temp: 0,
    })
  }
}

watch([selectedCode, seasonMode], () => {
  resetParticles()
})

function open3dTectonicModel(artifactCode?: string | null) {
  if (!artifactCode) return
  router.push({ path: '/deconstruct', query: { subject: artifactCode } })
}

function drawSimulationFrame() {
  const canvas = simCanvas.value
  const reg = currentRegion.value
  if (!canvas || !reg) return

  const rect = canvas.getBoundingClientRect()
  if (rect.width < 40 || rect.height < 40) return
  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  if (canvas.width !== Math.round(rect.width * dpr) || canvas.height !== Math.round(rect.height * dpr)) {
    canvas.width = Math.round(rect.width * dpr)
    canvas.height = Math.round(rect.height * dpr)
  }

  const ctx = canvas.getContext('2d')
  if (!ctx) return
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

  const W = rect.width
  const H = rect.height
  const groundY = H - 24

  // Sky background by seasonMode
  const sky = ctx.createLinearGradient(0, 0, 0, H)
  if (seasonMode.value === 'WINTER_SUN') {
    sky.addColorStop(0, '#12202B')
    sky.addColorStop(1, '#1A2429')
  } else if (seasonMode.value === 'PLUM_RAIN') {
    sky.addColorStop(0, '#101A22')
    sky.addColorStop(1, '#16242C')
  } else {
    sky.addColorStop(0, '#18222B')
    sky.addColorStop(1, '#12181E')
  }
  ctx.fillStyle = sky
  ctx.fillRect(0, 0, W, H)

  // Ground base & drainage layer
  ctx.fillStyle = reg.isJiangxiFeatured ? 'rgba(148, 56, 44, 0.34)' : 'rgba(82, 89, 93, 0.38)'
  ctx.fillRect(10, groundY, W - 20, 14)
  ctx.strokeStyle = reg.accentHex || '#D4AE6A'
  ctx.lineWidth = 1.3
  ctx.beginPath()
  ctx.moveTo(10, groundY)
  ctx.lineTo(W - 10, groundY)
  ctx.stroke()

  const mode = reg.physicsMode
  const solarDeg =
    seasonMode.value === 'WINTER_SUN' ? reg.winterNoonSolarDeg : reg.summerNoonSolarDeg
  const solarRad = (solarDeg * Math.PI) / 180

  // 1. Draw Solar Parallel Rays (Winter vs Summer) when not raining
  if (seasonMode.value !== 'PLUM_RAIN') {
    ctx.save()
    const dx = -Math.cos(solarRad)
    const dy = Math.sin(solarRad)
    ctx.strokeStyle =
      seasonMode.value === 'WINTER_SUN'
        ? 'rgba(246, 218, 150, 0.38)'
        : 'rgba(255, 168, 92, 0.26)'
    ctx.lineWidth = 1.4
    ctx.setLineDash([5, 4])
    for (let sx = 45; sx < W + 70; sx += 34) {
      ctx.beginPath()
      ctx.moveTo(sx, 6)
      ctx.lineTo(sx + dx * 125, 6 + dy * 125)
      ctx.stroke()
    }
    ctx.setLineDash([])
    ctx.fillStyle = seasonMode.value === 'WINTER_SUN' ? '#F6DA96' : '#FFA85C'
    ctx.font = '600 10.5px "PingFang SC", sans-serif'
    ctx.fillText(
      `${seasonMode.value === 'WINTER_SUN' ? '冬至' : '夏至'}正午真太阳角 ${solarDeg.toFixed(1)}° (${reg.latitude.toFixed(1)}°N)`,
      12,
      16,
    )
    ctx.restore()
  } else {
    ctx.fillStyle = '#8FAEA8'
    ctx.font = '600 10.5px "PingFang SC", sans-serif'
    ctx.fillText(`年均降水 ${reg.annualRainfallMm}mm · 屋面倾角 ${reg.roofSlopeDeg}° 理水仿真`, 12, 16)
  }

  // 2. Draw Regional Section Architecture Geometry
  ctx.save()
  if (mode === 'STACK_SKYWELL') {
    // 赣派红石望火墙天井院 vs 徽派白墙马头墙
    const isGan = reg.regionCode === 'gan_central'
    const wallFill = isGan ? 'rgba(72, 82, 92, 0.85)' : 'rgba(228, 224, 216, 0.32)'
    const quoinColor = isGan ? '#C85A48' : '#D4AE6A'
    // Stepped gable outer walls (望火墙/马头墙)
    ctx.fillStyle = wallFill
    ctx.strokeStyle = quoinColor
    ctx.lineWidth = 1.6
    // Left building mass & narrow central skywell (x: 118..164)
    ctx.beginPath()
    ctx.moveTo(26, groundY)
    ctx.lineTo(26, 30)
    ctx.lineTo(44, 24) // upturned Wanghuo horn!
    ctx.lineTo(44, 42)
    ctx.lineTo(116, 66)
    ctx.lineTo(116, groundY)
    ctx.closePath()
    ctx.fill()
    ctx.stroke()

    // Right main hall with plump Winter-Melon Beam (冬瓜梁)
    ctx.beginPath()
    ctx.moveTo(W - 26, groundY)
    ctx.lineTo(W - 26, 28)
    ctx.lineTo(W - 44, 22)
    ctx.lineTo(W - 44, 40)
    ctx.lineTo(166, 66)
    ctx.lineTo(166, groundY)
    ctx.closePath()
    ctx.fill()
    ctx.stroke()

    if (isGan) {
      // Jiangxi Red Sandstone portal & corner quoins + plump Winter-Melon Beam!
      ctx.fillStyle = '#C85A48'
      for (let qy = groundY - 16; qy > 38; qy -= 18) {
        ctx.fillRect(24, qy, 7, 9)
        ctx.fillRect(W - 31, qy, 7, 9)
      }
      // Plump Tung-oil Winter-Melon Beam
      ctx.strokeStyle = '#D99B52'
      ctx.lineWidth = 4
      ctx.beginPath()
      ctx.moveTo(172, 86)
      ctx.quadraticCurveTo((172 + W - 34) * 0.5, 79, W - 34, 86)
      ctx.stroke()
    }

    // Sunken Skywell Pool + Dragon-Tiger Drainage Channel (四水明塘 + 龙虎暗沟)
    ctx.fillStyle = 'rgba(72, 168, 178, 0.55)'
    ctx.fillRect(122, groundY - 2, 38, 8)
    ctx.strokeStyle = quoinColor
    ctx.strokeRect(122, groundY - 2, 38, 8)
  } else if (mode === 'NINE_WELLS_MATRIX') {
    // 赣南关西新围：四角高耸炮楼 + 1.35m 三合土外堡墙 + 内部三口棋盘采光井与中轴三厅
    ctx.fillStyle = 'rgba(168, 128, 88, 0.55)'
    ctx.strokeStyle = '#D4AE6A'
    ctx.lineWidth = 1.6
    // Left & Right Watchtower Bastions (四角炮楼)
    ctx.fillRect(18, 28, 28, groundY - 28)
    ctx.strokeRect(18, 28, 28, groundY - 28)
    ctx.fillRect(W - 46, 28, 28, groundY - 28)
    ctx.strokeRect(W - 46, 28, 28, groundY - 28)
    // Pyramidal bastion caps
    ctx.fillStyle = '#2B3640'
    ctx.beginPath()
    ctx.moveTo(14, 28)
    ctx.lineTo(32, 16)
    ctx.lineTo(50, 28)
    ctx.moveTo(W - 50, 28)
    ctx.lineTo(W - 32, 16)
    ctx.lineTo(W - 14, 28)
    ctx.fill()
    ctx.stroke()

    // Three internal halls interspersed with 3 Skywells ("九井十八厅"剖面切片)
    const hallXs = [68, 134, 200]
    for (const hx of hallXs) {
      ctx.fillStyle = 'rgba(212, 174, 106, 0.18)'
      ctx.fillRect(hx, 62, 42, groundY - 62)
      ctx.strokeRect(hx, 62, 42, groundY - 62)
      ctx.beginPath()
      ctx.moveTo(hx - 5, 62)
      ctx.lineTo(hx + 21, 47)
      ctx.lineTo(hx + 47, 62)
      ctx.stroke()
    }
    // Three skywell water basins
    ctx.fillStyle = 'rgba(72, 168, 178, 0.55)'
    for (const wx of [49, 114, 180]) {
      ctx.fillRect(wx, groundY - 1, 16, 6)
    }
  } else if (mode === 'SOLAR_COURTYARD') {
    // 京派北方四合院：北房正房高大 + 宽敞庭院 D/H=2.85 + 南倒座房矮脊
    ctx.fillStyle = 'rgba(178, 53, 43, 0.28)'
    ctx.strokeStyle = '#D4AE6A'
    ctx.lineWidth = 1.6
    // North Main Hall (left-center) with front veranda overhang
    ctx.fillRect(28, 58, 86, groundY - 58)
    ctx.strokeRect(28, 58, 86, groundY - 58)
    ctx.beginPath()
    ctx.moveTo(20, 58)
    ctx.lineTo(72, 30)
    ctx.lineTo(132, 58)
    ctx.closePath()
    ctx.fill()
    ctx.stroke()
    // Thick north brick wall highlight
    ctx.fillStyle = '#8A969C'
    ctx.fillRect(26, 58, 10, groundY - 58)

    // Low South Hall on right leaving wide sunlit courtyard!
    ctx.fillStyle = 'rgba(212, 174, 106, 0.16)'
    ctx.fillRect(W - 76, 76, 52, groundY - 76)
    ctx.strokeRect(W - 76, 76, 52, groundY - 76)
    ctx.beginPath()
    ctx.moveTo(W - 82, 76)
    ctx.lineTo(W - 50, 58)
    ctx.lineTo(W - 18, 76)
    ctx.stroke()

    // Winter sunshine beam reaching deep inside North Hall!
    if (seasonMode.value === 'WINTER_SUN') {
      ctx.fillStyle = 'rgba(246, 226, 165, 0.24)'
      ctx.beginPath()
      ctx.moveTo(W - 50, 58)
      ctx.lineTo(42, groundY)
      ctx.lineTo(114, groundY)
      ctx.lineTo(126, 58)
      ctx.closePath()
      ctx.fill()
    }
  } else if (mode === 'THERMAL_VAULT') {
    // 晋派厚覆土砖券窑洞 + 单坡内落水顶
    ctx.fillStyle = 'rgba(186, 145, 85, 0.34)'
    ctx.strokeStyle = '#D4AE6A'
    ctx.lineWidth = 1.6
    ctx.beginPath()
    ctx.moveTo(24, groundY)
    ctx.lineTo(24, 32)
    ctx.lineTo(178, 56) // Single-slope inward roof!
    ctx.lineTo(178, groundY)
    ctx.closePath()
    ctx.fill()
    ctx.stroke()

    // Brick arch vault cavity inside thick loess mass
    ctx.fillStyle = '#12181E'
    ctx.strokeStyle = '#F2DFB6'
    ctx.lineWidth = 2.2
    ctx.beginPath()
    ctx.arc(98, groundY, 38, Math.PI, 0)
    ctx.closePath()
    ctx.fill()
    ctx.stroke()

    // Exterior ±14℃ wave vs Interior flat 21℃ thermal damping curve!
    ctx.strokeStyle = '#FF7B6B'
    ctx.lineWidth = 1.4
    ctx.beginPath()
    for (let x = 0; x < 64; x += 3) {
      const y = 48 + Math.sin(x * 0.22 + clockSec * 3) * 9
      if (x === 0) ctx.moveTo(192 + x, y)
      else ctx.lineTo(192 + x, y)
    }
    ctx.stroke()
    ctx.strokeStyle = '#8FAEA8'
    ctx.beginPath()
    ctx.moveTo(192, 68)
    ctx.lineTo(256, 68)
    ctx.stroke()
    ctx.fillStyle = '#DCD5C7'
    ctx.font = '9.5px "PingFang SC", sans-serif'
    ctx.fillText('外±14℃ → 窑内±1.5℃', 186, 82)
  } else if (mode === 'VENTURI_ALLEY') {
    // 岭南镬耳山墙 + 伯努利窄冷巷 + 五彩满洲窗彩影
    ctx.strokeStyle = '#5E9E8B'
    ctx.fillStyle = 'rgba(94, 158, 139, 0.20)'
    ctx.lineWidth = 1.7
    // Left & Right Wok-Ear Gables (弧形镬耳封火墙) framing a narrow Venturi Cool Alley
    ctx.beginPath()
    ctx.moveTo(26, groundY)
    ctx.lineTo(26, 48)
    ctx.quadraticCurveTo(68, 12, 112, 48)
    ctx.lineTo(112, groundY)
    ctx.fill()
    ctx.stroke()

    ctx.beginPath()
    ctx.moveTo(154, groundY)
    ctx.lineTo(154, 48)
    ctx.quadraticCurveTo(202, 12, 250, 48)
    ctx.lineTo(250, groundY)
    ctx.fill()
    ctx.stroke()

    // Stained-glass Manzhou Window jewel patches
    const cols = ['#C93B3B', '#3B78C9', '#E0B243', '#3BA878']
    cols.forEach((c, idx) => {
      ctx.fillStyle = c
      ctx.fillRect(172 + (idx % 2) * 14, 66 + Math.floor(idx / 2) * 14, 12, 12)
    })
  } else {
    // 苏派水乡敞厅 / 闽客圆土楼深挑檐 / 川西穿斗干栏吊脚楼
    ctx.strokeStyle = reg.accentHex || '#8FAEA8'
    ctx.fillStyle = 'rgba(143, 174, 168, 0.18)'
    ctx.lineWidth = 1.8
    const stiltOffset = mode === 'CHUANDOU_POROUS' ? 16 : 0
    const floorBase = groundY - stiltOffset
    // Curved flying eaves roof
    ctx.beginPath()
    ctx.moveTo(24, 54)
    ctx.quadraticCurveTo(W * 0.5, 20, W - 24, 54)
    ctx.lineTo(W - 44, 58)
    ctx.quadraticCurveTo(W * 0.5, 32, 44, 58)
    ctx.closePath()
    ctx.fill()
    ctx.stroke()

    // Dense Chuandou columns or thick earthen ring walls
    const xs = mode === 'EARTHEN_RING' ? [48, W - 62] : [56, 98, 140, 182, 224]
    for (const cxCol of xs) {
      ctx.lineWidth = mode === 'EARTHEN_RING' ? 11 : 2.4
      ctx.beginPath()
      ctx.moveTo(cxCol, 56)
      ctx.lineTo(cxCol, groundY)
      ctx.stroke()
    }
    if (stiltOffset > 0) {
      ctx.lineWidth = 1.5
      ctx.beginPath()
      ctx.moveTo(48, floorBase)
      ctx.lineTo(232, floorBase)
      ctx.stroke()
    }
  }
  ctx.restore()

  // 3. Update & Draw Dynamic Bioclimatic Stream Particles (拔风热压粒子 / 冷巷狭管流 / 四水归堂雨滴)
  for (const p of particles) {
    p.life += 1
    if (p.life > p.maxLife) {
      p.life = 0
      p.x = Math.random()
      p.y = Math.random()
      p.temp = 0
    }

    if (seasonMode.value === 'PLUM_RAIN') {
      // Raindrops falling and channeling inward into Skywell or outward off eaves!
      const t = p.life / p.maxLife
      let px = 24 + p.x * (W - 48)
      let py = t * (groundY + 4)
      if ((mode === 'STACK_SKYWELL' || mode === 'NINE_WELLS_MATRIX') && py > 54) {
        // Channel inward toward central skywell ("四水归堂")!
        const targetWellX = mode === 'STACK_SKYWELL' ? 141 : p.x < 0.35 ? 57 : p.x < 0.68 ? 122 : 188
        px = px + (targetWellX - px) * Math.min(1, (py - 54) / 48)
      }
      ctx.strokeStyle = 'rgba(143, 206, 220, 0.72)'
      ctx.lineWidth = 1.3
      ctx.beginPath()
      ctx.moveTo(px, py)
      ctx.lineTo(px - 1.5, py + 7)
      ctx.stroke()
    } else if (seasonMode.value === 'SUMMER_WIND') {
      const t = p.life / p.maxLife
      let px = 0
      let py = 0
      if (mode === 'STACK_SKYWELL') {
        // Cool air enters low from doors -> warms -> shoots UP narrow skywell chimney!
        const fromLeft = p.x < 0.5
        if (t < 0.45) {
          const u = t / 0.45
          px = fromLeft ? 28 + u * 108 : W - 28 - u * (W - 172)
          py = groundY - 10 - Math.sin(u * Math.PI) * 6
          p.temp = u * 0.4
        } else {
          const u = (t - 0.45) / 0.55
          px = 141 + Math.sin(u * 8 + p.x * 6) * 11
          py = groundY - 12 - u * (groundY - 18)
          p.temp = 0.4 + u * 0.6
        }
      } else if (mode === 'NINE_WELLS_MATRIX') {
        // Multi-well convective circulation across 3 skywells!
        const wellIdx = Math.floor(p.x * 3)
        const wx = [57, 122, 188][wellIdx] || 122
        if (t < 0.45) {
          px = 24 + (t / 0.45) * (wx - 24)
          py = groundY - 12
          p.temp = 0.2
        } else {
          const u = (t - 0.45) / 0.55
          px = wx + Math.sin(u * 7) * 6
          py = groundY - 12 - u * (groundY - 22)
          p.temp = 0.35 + u * 0.65
        }
      } else if (mode === 'VENTURI_ALLEY') {
        // Fast Venturi jet rushing upward/through narrow central cool alley (x: 116..150)!
        px = 120 + (p.x * 26)
        py = groundY - t * (groundY - 16)
        p.temp = 0.15
      } else {
        // Horizontal cross-breeze
        px = 18 + t * (W - 36)
        py = 68 + p.y * (groundY - 78) + Math.sin(t * 8 + p.x * 5) * 5
        p.temp = t * 0.45
      }

      ctx.fillStyle =
        p.temp > 0.55 ? 'rgba(245, 152, 86, 0.85)' : 'rgba(110, 214, 210, 0.85)'
      ctx.beginPath()
      ctx.arc(px, py, 2.2, 0, Math.PI * 2)
      ctx.fill()
    }
  }
}

onMounted(() => {
  resetParticles()
  const loop = () => {
    clockSec += 0.016
    drawSimulationFrame()
    rafId = requestAnimationFrame(loop)
  }
  rafId = requestAnimationFrame(loop)
})

onBeforeUnmount(() => {
  cancelAnimationFrame(rafId)
})
</script>

<template>
  <div class="sandbox-card lacquer-card panel-box corner-ornament">
    <div class="sb-top">
      <div>
        <div class="box-kicker">九州风土 · 江右营造领衔九大民居微气候沙盘</div>
        <h3>地理日照 × 热压拔风 × 四水理水物理仿真</h3>
      </div>
      <span class="jx-seal">江右C位</span>
    </div>

    <!-- 9 Regional Tabs with Jiangxi Crown Jewels Highlighted First! -->
    <div class="region-tabs">
      <button
        v-for="reg in regions"
        :key="reg.regionCode"
        type="button"
        class="reg-tab"
        :class="{
          active: selectedCode === reg.regionCode,
          jx: reg.isJiangxiFeatured,
        }"
        @click="selectedCode = reg.regionCode"
      >
        <span v-if="reg.isJiangxiFeatured" class="star-dot">◆</span>
        {{ reg.name.split('·')[0].trim() }}
      </button>
    </div>

    <div v-if="currentRegion" class="detail-wrap" :style="{ borderColor: currentRegion.accentHex }">
      <div class="slice-header">
        <div>
          <strong>{{ currentRegion.name }}</strong>
          <small class="sub-loc">{{ currentRegion.subtitle }}</small>
        </div>
        <span class="celadon-pill">{{ currentRegion.province }}</span>
      </div>

      <!-- Season / Physics Mode Switcher -->
      <div class="season-bar">
        <button
          type="button"
          class="s-btn"
          :class="{ active: seasonMode === 'SUMMER_WIND' }"
          @click="seasonMode = 'SUMMER_WIND'"
        >
          <OrientalIcon name="wind" :size="12" />
          <span>夏至拔风对流</span>
        </button>
        <button
          type="button"
          class="s-btn"
          :class="{ active: seasonMode === 'WINTER_SUN' }"
          @click="seasonMode = 'WINTER_SUN'"
        >
          <OrientalIcon name="sun" :size="12" />
          <span>冬至纳阳保温</span>
        </button>
        <button
          type="button"
          class="s-btn"
          :class="{ active: seasonMode === 'PLUM_RAIN' }"
          @click="seasonMode = 'PLUM_RAIN'"
        >
          <OrientalIcon name="water" :size="12" />
          <span>梅雨四水归堂</span>
        </button>
      </div>

      <!-- Live 60fps Bioclimatic Physics Canvas -->
      <canvas ref="simCanvas" class="sim-canvas"></canvas>

      <!-- Quantitative Physical Metrics Grid -->
      <div class="kv-grid">
        <div>
          <span>院落高宽比 D/H</span>
          <strong>{{ currentRegion.courtyardDhRatio }} · 坡 {{ currentRegion.roofSlopeDeg }}°</strong>
        </div>
        <div>
          <span>墙厚与热惰性 D</span>
          <strong>{{ currentRegion.wallThicknessCm }}cm · D={{ currentRegion.thermalInertiaIndex }}</strong>
        </div>
        <div>
          <span>冬/夏正午太阳角</span>
          <strong>{{ currentRegion.winterNoonSolarDeg }}° / {{ currentRegion.summerNoonSolarDeg }}°</strong>
        </div>
        <div>
          <span>年降水量与挑檐</span>
          <strong>{{ currentRegion.annualRainfallMm }}mm · {{ currentRegion.eaveOverhangM }}m</strong>
        </div>
      </div>

      <p class="slice-note"><strong>构造体系：</strong>{{ currentRegion.structureType }}（{{ currentRegion.wallMaterial }}）</p>
      <p class="slice-note"><strong>物理营造学：</strong>{{ currentRegion.climateWisdom }}</p>
      <p class="slice-note jx-link"><strong>江右文脉坐标：</strong>{{ currentRegion.jiangxiCulturalLink }}</p>

      <button
        v-if="currentRegion.linkedArtifactCode"
        type="button"
        class="btn-cinnabar jump-3d-btn"
        @click="open3dTectonicModel(currentRegion.linkedArtifactCode)"
      >
        <OrientalIcon name="layers" :size="13" />
        <span>前往「格物解构」拆解此地域五层三维烫样 →</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.sandbox-card {
  padding: 14px 15px;
}

.sb-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 8px;
}

.box-kicker {
  font-size: 10.5px;
  color: var(--brass);
  letter-spacing: 1.2px;
  margin-bottom: 3px;
}

.sandbox-card h3 {
  font-size: 14.5px;
  color: var(--xuan);
}

.jx-seal {
  background: linear-gradient(135deg, #c43d32 0%, #8f231b 100%);
  border: 1px solid rgba(255, 224, 195, 0.45);
  color: #fff6ec;
  font-size: 10.5px;
  font-weight: 700;
  padding: 3px 7px;
  border-radius: 6px;
  white-space: nowrap;
}

.region-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-bottom: 9px;
}

.reg-tab {
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.035);
  font-size: 11px;
  color: var(--ink-muted);
  cursor: pointer;
  transition: all 0.16s ease;
}
.reg-tab.jx {
  border-color: rgba(207, 67, 56, 0.45);
  color: #f4d6b8;
}
.reg-tab .star-dot {
  color: #ff7b6b;
  margin-right: 2px;
}
.reg-tab.active {
  border-color: var(--brass);
  background: var(--brass-soft);
  color: var(--brass-bright);
  font-weight: 600;
}

.detail-wrap {
  padding: 10px 11px;
  border-radius: 6px;
  background: var(--surface-input);
  border: 1px solid var(--brass-border);
}

.slice-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 6px;
  margin-bottom: 7px;
}
.slice-header strong {
  display: block;
  font-size: 13px;
  color: var(--xuan);
}
.sub-loc {
  display: block;
  font-size: 10.5px;
  color: var(--ink-muted);
  margin-top: 1px;
}

.season-bar {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 5px;
  margin-bottom: 7px;
}
.s-btn {
  padding: 4px 6px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.09);
  background: rgba(255, 255, 255, 0.03);
  color: var(--ink-muted);
  font-size: 10.5px;
  cursor: pointer;
}
.s-btn.active {
  border-color: var(--brass);
  background: rgba(212, 174, 106, 0.18);
  color: var(--brass-bright);
  font-weight: 600;
}

.sim-canvas {
  width: 100%;
  height: 134px;
  border-radius: 8px;
  border: 1px solid rgba(212, 174, 106, 0.22);
  display: block;
  margin-bottom: 8px;
}

.kv-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 5px;
  margin-bottom: 7px;
}
.kv-grid div {
  background: rgba(255, 255, 255, 0.03);
  padding: 5px 7px;
  border-radius: 6px;
}
.kv-grid span {
  display: block;
  font-size: 9.5px;
  color: var(--ink-muted);
}
.kv-grid strong {
  font-size: 11px;
  color: var(--brass-bright);
}

.slice-note {
  font-size: 11px;
  line-height: 1.5;
  color: var(--xuan-soft);
  margin-top: 4px;
}
.slice-note strong {
  color: var(--brass-bright);
}
.slice-note.jx-link {
  padding-top: 4px;
  border-top: 1px dashed rgba(212, 174, 106, 0.2);
}

.jump-3d-btn {
  width: 100%;
  margin-top: 8px;
  font-size: 11.5px;
  padding: 7px 10px;
}
</style>
