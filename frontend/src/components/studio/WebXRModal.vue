<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import OrientalIcon from '@/components/common/OrientalIcon.vue'

const props = defineProps<{
  visible: boolean
  islandTitle: string
  paletteName: string
  itemCount: number
}>()

const emit = defineEmits<{
  (e: 'close'): void
}>()

const qrCanvas = ref<HTMLCanvasElement | null>(null)
const xrSupported = ref<boolean | null>(null)

const shareUrl = computed(() => {
  const origin = typeof window !== 'undefined' ? window.location.origin : 'http://127.0.0.1:5178'
  return `${origin}/studio?mode=webxr-ar&title=${encodeURIComponent(props.islandTitle)}`
})

function drawStylizedQr(text: string) {
  const canvas = qrCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  const size = 200
  const cells = 25
  const pad = 14
  const cellW = (size - pad * 2) / cells

  ctx.fillStyle = '#12181D'
  ctx.fillRect(0, 0, size, size)

  // Hash seed from text
  let seed = 20261203
  for (let i = 0; i < text.length; i++) {
    seed = (seed * 31 + text.charCodeAt(i)) >>> 0
  }

  const isFinder = (r: number, c: number) =>
    (r < 7 && c < 7) || (r < 7 && c >= cells - 7) || (r >= cells - 7 && c < 7)

  // Draw data modules
  ctx.fillStyle = '#E6C88C'
  for (let r = 0; r < cells; r++) {
    for (let c = 0; c < cells; c++) {
      if (isFinder(r, c)) continue
      seed = (seed * 1664525 + 1013904223) >>> 0
      if ((seed & 3) === 0 || ((r + c) % 5 === 0 && (seed & 1) === 1)) {
        ctx.fillRect(pad + c * cellW + 0.6, pad + r * cellW + 0.6, cellW - 1.2, cellW - 1.2)
      }
    }
  }

  // Draw 3 standard QR position finder patterns
  const drawFinder = (r0: number, c0: number) => {
    const x = pad + c0 * cellW
    const y = pad + r0 * cellW
    ctx.strokeStyle = '#D4AE6A'
    ctx.lineWidth = cellW * 0.9
    ctx.strokeRect(x + cellW * 0.5, y + cellW * 0.5, cellW * 6, cellW * 6)
    ctx.fillStyle = '#B2352B'
    ctx.fillRect(x + cellW * 2, y + cellW * 2, cellW * 3, cellW * 3)
  }
  drawFinder(0, 0)
  drawFinder(0, cells - 7)
  drawFinder(cells - 7, 0)
}

watch(
  () => props.visible,
  async (v) => {
    if (v) {
      await nextTick()
      drawStylizedQr(shareUrl.value)
    }
  },
)

onMounted(async () => {
  const nav = navigator as Navigator & { xr?: { isSessionSupported: (mode: string) => Promise<boolean> } }
  if (nav.xr?.isSessionSupported) {
    try {
      xrSupported.value = await nav.xr.isSessionSupported('immersive-ar')
    } catch {
      xrSupported.value = false
    }
  } else {
    xrSupported.value = false
  }
})
</script>

<template>
  <transition name="modal-fade">
    <div v-if="visible" class="xr-backdrop" @click.self="emit('close')">
      <div class="xr-modal lacquer-card corner-ornament">
        <div class="xr-head">
          <div>
            <span class="brass-kicker">WebXR Spatial Preview · 1:10 案头沙盘 / 1:1 实景落位</span>
            <h3>
              <OrientalIcon name="mobile" :size="16" />
              <span>手机扫码 AR 实景投射预览</span>
            </h3>
          </div>
          <button type="button" class="btn-ghost" @click="emit('close')">✕</button>
        </div>

        <div class="xr-body">
          <div class="qr-box">
            <canvas ref="qrCanvas" width="200" height="200" class="qr-canvas"></canvas>
            <span class="cinnabar-seal">咫尺实景</span>
          </div>

          <div class="xr-info">
            <h4>{{ islandTitle }}</h4>
            <p class="xr-desc">
              使用支持 WebXR / QuickLook 的移动设备扫描左侧罗盘二维码，即可将当前微缩雅居（含
              <strong>{{ itemCount }} 件</strong> 器物 · <strong>{{ paletteName }}</strong> 色谱）以
              <strong>1:10 案头微缩沙盘</strong> 或 <strong>1:1 真实客厅尺度</strong> 投射于您家地板之上。
            </p>

            <div class="xr-telemetry">
              <div>
                <span>当前浏览器 WebXR 状态：</span>
                <strong>{{
                  xrSupported ? '✓ 支持 Immersive-AR 原生会话' : '桌面端预览模式（请用移动端扫码启动相机平面检测）'
                }}</strong>
              </div>
              <div class="share-url">{{ shareUrl }}</div>
            </div>

            <div class="xr-steps">
              <span>① 手机同局域网扫码</span>
              <span>→</span>
              <span>② 对准地面识别特征网格</span>
              <span>→</span>
              <span>③ 双指旋转摆放东方小岛</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.xr-backdrop {
  position: fixed;
  inset: 0;
  z-index: 95;
  background: rgba(6, 9, 12, 0.78);
  backdrop-filter: blur(8px);
  display: grid;
  place-items: center;
  padding: 20px;
}

.xr-modal {
  width: min(650px, 95vw);
  padding: 20px 22px;
  border-top: 3px solid var(--cinnabar-bright);
  background: var(--bg-lacquer-elevated);
}

.xr-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}
.xr-head h3 {
  font-size: 18px;
  margin-top: 3px;
}

.xr-body {
  display: grid;
  grid-template-columns: 216px 1fr;
  gap: 18px;
  align-items: center;
}

.qr-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 10px;
  border-radius: 6px;
  border: 1px solid var(--brass-border);
  background: #1a1410;
}
.qr-canvas {
  border-radius: 8px;
  border: 1px solid rgba(212, 174, 106, 0.35);
}

.xr-info h4 {
  font-family: var(--font-serif);
  font-size: 16px;
  color: var(--brass-bright);
  margin-bottom: 8px;
}
.xr-desc {
  font-size: 12.5px;
  line-height: 1.65;
  color: var(--xuan-soft);
  margin-bottom: 12px;
}
.xr-telemetry {
  padding: 9px 11px;
  border-radius: 8px;
  background: rgba(143, 174, 168, 0.1);
  border: 1px solid rgba(143, 174, 168, 0.28);
  font-size: 11.5px;
  color: var(--celadon);
  margin-bottom: 12px;
}
.share-url {
  margin-top: 5px;
  font-size: 10.5px;
  color: var(--ink-muted);
  word-break: break-all;
}
.xr-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 11.5px;
  color: var(--brass);
}

@media (max-width: 640px) {
  .xr-body {
    grid-template-columns: 1fr;
  }
}
</style>
