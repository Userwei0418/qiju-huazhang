<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { apiClient } from '@/api/client'
import {
  getStudioSubCategory,
  matchesEraFilter,
  PALETTES,
  SOLAR_TERMS,
  STUDIO_ERA_PILLS,
  STUDIO_SUBCATEGORIES,
  WINDOW_STYLES,
} from '@/constants/orientalTheme'
import {
  FLOOR_RUG_CODES,
  TABLETOP_PROP_CODES,
  WALL_APERTURE_CODES,
  WALL_HANGING_CODES,
} from '@/three/modelRegistry'
import { ProceduralIslandStage, type SolarTelemetryInfo } from '@/three/ProceduralIslandStage'
import { useAuthStore } from '@/stores/useAuthStore'
import { useMentorStore } from '@/stores/useMentorStore'
import { useStudioStore } from '@/stores/useStudioStore'
import Floorplan2DDrawer from '@/components/studio/Floorplan2DDrawer.vue'
import WebXRModal from '@/components/studio/WebXRModal.vue'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import type { ArtifactDto, OpeningType, WallOpening } from '@/types/api'

const router = useRouter()
const authStore = useAuthStore()
const studioStore = useStudioStore()
const mentorStore = useMentorStore()

const stageWrap = ref<HTMLElement | null>(null)
let stage: ProceduralIslandStage | null = null

const showFloorplanModal = ref(false)
const showXrModal = ref(false)
const showPublishModal = ref(false)

const activeEra = ref<string>('全部')
const activeSubCat = ref<string>('全部')
const keyword = ref('')
const autoCutaway = ref(true)
const autoPlaySun = ref(false)

// AI 3D Workshop State
const aiPrompt = ref('三星堆青铜神树分形氛围灯')
const aiStyleTag = ref('宋明新中式')
const aiGenerating = ref(false)
const aiStatusText = ref('')

const aiInspirationChips = [
  { label: '敦煌藻井落地灯', prompt: '敦煌藻井流光落地灯' },
  { label: '三星堆青铜神树灯', prompt: '三星堆青铜神树分形氛围灯' },
  { label: '鲁班斗拱榫卯猫爬架', prompt: '鲁班斗拱榫卯原木猫爬架' },
  { label: '元青花陶瓷蓝牙音箱', prompt: '元青花缠枝莲陶瓷蓝牙音箱' },
  { label: '青铜回纹胡桃木几', prompt: '青铜云雷回纹胡桃木边几' },
]

// Solar Telemetry
const solarInfo = ref<SolarTelemetryInfo>({
  elevationDeg: 38.5,
  isNight: false,
  shichenText: '申时 · 斜阳穿窗（15:30）',
  telemetryText: '太阳高度角 38.5° · 花窗竹影实时投射',
})

const saving = ref(false)
const toastBanner = ref<string>('')

const fourPaletteKeys = ['tianqing', 'qiuxiang', 'mushan', 'songyan'] as const

const studioArtifacts = computed(() => {
  return studioStore.artifacts.filter((a) => {
    if (a.category === 'ARCH_SECTION' || a.code.startsWith('arch_')) return false
    if (!matchesEraFilter(a.era, activeEra.value)) return false
    if (activeSubCat.value !== '全部' && getStudioSubCategory(a) !== activeSubCat.value) return false
    if (keyword.value.trim()) {
      const kw = keyword.value.trim().toLowerCase()
      const hit =
        a.name.toLowerCase().includes(kw) ||
        a.summary.toLowerCase().includes(kw) ||
        a.school.toLowerCase().includes(kw) ||
        a.tags.some((t) => t.toLowerCase().includes(kw))
      if (!hit) return false
    }
    return true
  })
})

const currentPaletteMeta = computed(
  () => PALETTES[studioStore.scene.palette] || PALETTES.tianqing,
)

const selectedArtifactMeta = computed<ArtifactDto | null>(() => {
  const item = studioStore.selectedItem
  if (!item) return null
  return studioStore.getArtifactByCode(item.code) || null
})

function getPlacementBadge(code: string): string {
  if (WALL_APERTURE_CODES.has(code)) return '嵌墙花窗'
  if (WALL_HANGING_CODES.has(code)) return '1.72m挂墙'
  if (FLOOR_RUG_CODES.has(code)) return '平铺地毯'
  if (TABLETOP_PROP_CODES.has(code)) return '自动登案'
  return ''
}

function getActionLabel(code: string): string {
  if (WALL_APERTURE_CODES.has(code)) return '换轩窗'
  if (WALL_HANGING_CODES.has(code)) return '+ 挂墙'
  return '+ 入岛'
}

function triggerToast(msg: string) {
  toastBanner.value = msg
  window.setTimeout(() => {
    if (toastBanner.value === msg) toastBanner.value = ''
  }, 4200)
}

function handleAddArtifact(art: ArtifactDto) {
  if (WALL_APERTURE_CODES.has(art.code)) {
    handleChangeWindow(art.code as OpeningType)
    triggerToast(`◆ 已将房间轩窗换装为「${art.name}」`)
    return
  }

  studioStore.addItemToRoom(art.code, art)
  if (stage) {
    stage.setArtifactCatalog(studioStore.artifacts)
    stage.applyScene(studioStore.scene, false)
    stage.setSelectedUid(studioStore.selectedItemUid)
  }
  if (WALL_HANGING_CODES.has(art.code)) {
    triggerToast(`◆ 「${art.name}」已吸附悬挂于实墙内壁 y=1.72m 视平线`)
  } else if (TABLETOP_PROP_CODES.has(art.code)) {
    triggerToast(`◆ 「${art.name}」已入室（移至几案上方自动登案清供）`)
  }
}

function handleFloorplanApply(walls: [number, number][], openings: WallOpening[]) {
  studioStore.applyFloorplan(walls, openings)
  stage?.applyScene(studioStore.scene, false)
  triggerToast(`✓ 已按 ${studioStore.areaSqm}㎡ 户型重新挤出半剖微缩岛！`)
}

function handleChangeWindow(type: OpeningType) {
  studioStore.setWindowStyle(type)
  stage?.applyScene(studioStore.scene, false)
}

function handleChangePalette(code: string) {
  studioStore.scene.palette = code
  stage?.applyPalette(code)
}

function handleSolarChange() {
  stage?.setSolarState(studioStore.scene.solarTerm, studioStore.scene.solarHour)
}

function toggleSunTimelapse() {
  autoPlaySun.value = !autoPlaySun.value
  if (stage) {
    stage.autoPlaySun = autoPlaySun.value
  }
}

function toggleAutoCutaway() {
  autoCutaway.value = !autoCutaway.value
  if (stage) {
    stage.autoCutaway = autoCutaway.value
  }
}

function rotateSelected(deg: number) {
  studioStore.rotateSelectedItem(deg)
  stage?.applyScene(studioStore.scene, false)
}

function deleteSelected() {
  studioStore.removeSelectedItem()
  stage?.applyScene(studioStore.scene, false)
  stage?.setSelectedUid(studioStore.selectedItemUid)
}

async function handleRunAiGen3d() {
  if (!aiPrompt.value.trim() || aiGenerating.value) return
  aiGenerating.value = true
  aiStatusText.value = '① 解析东方纹样语义 → ② 构建三维榫卯网格 → ③ 米制尺度归一化入岛…'
  try {
    const res = await apiClient.generate3dArtifact({
      prompt: aiPrompt.value.trim(),
      styleTag: aiStyleTag.value,
    })
    studioStore.addItemToRoom(res.artifact.code, res.artifact)
    if (stage) {
      stage.setArtifactCatalog(studioStore.artifacts)
      stage.applyScene(studioStore.scene, false)
      stage.setSelectedUid(studioStore.selectedItemUid)
    }
    aiStatusText.value = `✓ 生成完毕（${res.providerMode}），「${res.artifact.name}」已落位至房间！`
    triggerToast(`◆ 灵犀造物成功：「${res.artifact.name}」已落位至微缩岛`)
  } finally {
    aiGenerating.value = false
  }
}

async function handleSaveIsland(publish: boolean) {
  saving.value = true
  try {
    const saved = await apiClient.saveIsland({
      id: studioStore.islandMeta.id,
      title: studioStore.islandMeta.title,
      subtitle: studioStore.islandMeta.subtitle,
      mode: studioStore.islandMeta.mode,
      paletteCode: studioStore.scene.palette,
      solarTerm: studioStore.scene.solarTerm,
      solarHour: studioStore.scene.solarHour,
      areaSqm: studioStore.areaSqm,
      scene: studioStore.scene,
      storyNote: studioStore.islandMeta.storyNote,
      publish,
    })
    studioStore.islandMeta.id = saved.id
    showPublishModal.value = false
    triggerToast(
      publish
        ? `◆ 微缩岛《${saved.title}》已发布至万家雅集群岛`
        : `◆ 草稿《${saved.title}》已妥善封存`,
    )
  } finally {
    saving.value = false
  }
}

watch(
  () => studioStore.smoothTweenVersion,
  () => {
    if (stage) {
      stage.setArtifactCatalog(studioStore.artifacts)
      stage.applyScene(studioStore.scene, true)
    }
  },
)

onMounted(async () => {
  await studioStore.fetchArtifacts()

  if (stageWrap.value) {
    stage = new ProceduralIslandStage({
      container: stageWrap.value,
      interactive: true,
      autoRotate: false,
      shadowMapSize: 4096,
      onSelectItem: (uid) => {
        studioStore.selectedItemUid = uid
      },
      onMoveItem: (uid, x, z, rotY) => {
        studioStore.updateItemPosition(uid, x, z, rotY)
      },
      onCollisionsChange: (uids) => {
        studioStore.collidingUids = uids
      },
      onSolarTelemetry: (info) => {
        solarInfo.value = info
        if (autoPlaySun.value && stage) {
          studioStore.scene.solarHour = Number(stage.getCurrentHour().toFixed(2))
        }
      },
    })
    stage.setArtifactCatalog(studioStore.artifacts)
    stage.applyScene(studioStore.scene, false)
    stage.setSelectedUid(studioStore.selectedItemUid)
  }
})

onBeforeUnmount(() => {
  stage?.dispose()
  stage = null
})
</script>

<template>
  <main class="studio-root">
    <!-- Fullscreen 3D Parametric Cutaway Island Viewport -->
    <div ref="stageWrap" class="studio-canvas"></div>

    <!-- Top Floating Studio Action Ribbon -->
    <div class="studio-top-ribbon lacquer-card">
      <button type="button" class="btn-brass" @click="showFloorplanModal = true">
        <OrientalIcon name="ruler" :size="14" />
        <span>2D 户型描摹 / 换户型（{{ studioStore.areaSqm }}㎡）</span>
      </button>

      <div class="cam-pills">
        <button type="button" class="btn-ghost" @click="stage?.flyCameraView('iso')">斜轴测</button>
        <button type="button" class="btn-ghost" @click="stage?.flyCameraView('top')">俯瞰平面</button>
        <button
          type="button"
          class="btn-ghost"
          :class="{ active: autoCutaway }"
          @click="toggleAutoCutaway"
          title="近端遮挡墙体每帧平滑降至 0.24m，远端背景墙升回 2.90m"
        >
          {{ autoCutaway ? '✓ 自动半剖降墙开启' : '四壁全高围合' }}
        </button>
      </div>

      <button
        type="button"
        class="btn-cinnabar"
        @click="mentorStore.runInspection(studioStore.scene)"
      >
        <OrientalIcon name="compass" :size="14" />
        <span>请先生品鉴此室</span>
      </button>
    </div>

    <!-- Toast Notification -->
    <transition name="fade-toast">
      <div v-if="toastBanner" class="studio-toast lacquer-card">
        <span>{{ toastBanner }}</span>
        <button
          v-if="toastBanner.includes('万家雅集')"
          type="button"
          class="btn-ghost"
          @click="router.push('/archipelago')"
        >
          前往群岛查看 →
        </button>
      </div>
    </transition>

    <!-- Red Collision Warning Banner -->
    <div v-if="studioStore.collidingUids.length > 0" class="collision-alert lacquer-card">
      <OrientalIcon name="alert" :size="14" />
      <span>空间尺度干涉警示：检测到 {{ studioStore.collidingUids.length }} 件地面家具投影重叠（已泛朱砂红提示），请拖拽拉开动线间距</span>
    </div>

    <!-- Bottom Floating Selected Furniture Gizmo Bar -->
    <div v-if="studioStore.selectedItem" class="selected-hud lacquer-card">
      <div class="sel-meta">
        <span class="cinnabar-seal">选中器物</span>
        <strong>{{ selectedArtifactMeta?.name || studioStore.selectedItem.code }}</strong>
        <small>
          坐标 ({{ studioStore.selectedItem.x.toFixed(2) }}m, {{ studioStore.selectedItem.z.toFixed(2) }}m) ·
          朝向 {{ studioStore.selectedItem.rotY }}°
        </small>
      </div>
      <div class="sel-btns">
        <button type="button" class="btn-ghost" @click="rotateSelected(-15)">↺ -15°</button>
        <button type="button" class="btn-ghost" @click="rotateSelected(15)">↻ +15°</button>
        <button type="button" class="btn-ghost" @click="rotateSelected(90)">⟳ 旋90°</button>
        <button type="button" class="btn-cinnabar" @click="deleteSelected">
          <OrientalIcon name="trash" :size="13" />
          <span>移除</span>
        </button>
      </div>
    </div>

    <!-- LEFT PANEL: 59-Asset Multi-Dimension Library + AI 3D Creation Workshop -->
    <aside class="studio-side left-panel">
      <div class="lacquer-card side-card corner-ornament">
        <div class="lib-head-row">
          <span class="brass-kicker">古今营造器物总库</span>
          <span class="count-pill">筛出 {{ studioArtifacts.length }} 件</span>
        </div>
        <h2>五朝传世器物 × 当代混搭入岛</h2>

        <input
          v-model="keyword"
          type="text"
          class="search-input"
          placeholder="搜器物：拔步床 / 满洲窗 / 古琴 / 猫爬架 / 千里江山…"
        />

        <!-- Era Filter Pills -->
        <div class="era-pills">
          <button
            v-for="era in STUDIO_ERA_PILLS"
            :key="era"
            type="button"
            class="era-btn"
            :class="{ active: activeEra === era }"
            @click="activeEra = era"
          >
            {{ era }}
          </button>
        </div>

        <!-- Category Sub-Filters -->
        <div class="cat-pills">
          <button
            v-for="cat in STUDIO_SUBCATEGORIES"
            :key="cat.id"
            type="button"
            class="cat-btn"
            :class="{ active: activeSubCat === cat.id }"
            @click="activeSubCat = cat.id"
          >
            {{ cat.label }}
          </button>
        </div>

        <div class="artifact-list">
          <div
            v-for="art in studioArtifacts"
            :key="art.id + '_' + art.code"
            class="artifact-item"
          >
            <div class="art-info">
              <div class="art-title-row">
                <strong>{{ art.name }}</strong>
                <span v-if="getPlacementBadge(art.code)" class="mount-tag">
                  {{ getPlacementBadge(art.code) }}
                </span>
                <span
                  v-else-if="art.puzzleLocked && !authStore.isCodeUnlocked(art.code, art.unlocked)"
                  class="lock-tag"
                  @click.stop="router.push('/deconstruct')"
                  title="点击前往格物解构闯关解锁印章"
                >
                  <OrientalIcon name="lock" :size="11" />
                  可闯关盖印
                </span>
              </div>
              <small>{{ art.era }} · {{ art.school }} · {{ art.bbox[0] }}×{{ art.bbox[2] }}m</small>
            </div>
            <button type="button" class="add-btn" @click="handleAddArtifact(art)">
              {{ getActionLabel(art.code) }}
            </button>
          </div>
        </div>
      </div>

      <!-- AI 3D Workshop Card -->
      <div class="lacquer-card side-card corner-ornament">
        <div class="brass-kicker">AI 造物工坊 · 文生新中式 3D 器物</div>
        <h2>灵感造器一键落位</h2>
        <div class="ai-quick-tags">
          <button
            v-for="chip in aiInspirationChips"
            :key="chip.label"
            type="button"
            :class="{ active: aiPrompt === chip.prompt }"
            @click="aiPrompt = chip.prompt"
          >
            {{ chip.label }}
          </button>
        </div>
        <input
          v-model="aiPrompt"
          type="text"
          class="search-input"
          placeholder="输入器物文创描述…"
        />
        <div class="ai-row">
          <select v-model="aiStyleTag" class="dark-select">
            <option value="宋明新中式">宋明新中式</option>
            <option value="古蜀吉金">古蜀吉金</option>
            <option value="敦煌唐风">敦煌唐风</option>
          </select>
          <button
            type="button"
            class="btn-brass"
            :disabled="aiGenerating"
            @click="handleRunAiGen3d"
          >
            <OrientalIcon name="spark" :size="14" />
            <span>{{ aiGenerating ? '造物中…' : '灵犀生成入岛' }}</span>
          </button>
        </div>
        <p v-if="aiStatusText" class="ai-status">{{ aiStatusText }}</p>
      </div>
    </aside>

    <!-- RIGHT PANEL: 9 Lattice Windows/Doors, Traditional Palettes, 24 Solar Terms Sundial, AR & Publish -->
    <aside class="studio-side right-panel">
      <!-- 1. All 9 Wall-Embedded Windows & Lattice Doors -->
      <div class="lacquer-card side-card corner-ornament">
        <div class="brass-kicker">《园冶》因借 · 9 款传统轩窗与隔扇门切换</div>
        <h2>古典漏窗与五彩满洲窗</h2>
        <div class="win-stack">
          <button
            v-for="w in WINDOW_STYLES"
            :key="w.type"
            type="button"
            class="win-btn"
            :class="{ active: studioStore.activeWindowType === w.type }"
            @click="handleChangeWindow(w.type)"
          >
            <div class="win-row-top">
              <strong>{{ w.stainedGlass ? '◆ ' : '' }}{{ w.name }}</strong>
              <span>{{ w.era.split('·')[1]?.trim() || w.era }}</span>
            </div>
            <small>{{ w.subtitle }}</small>
          </button>
        </div>
      </div>

      <!-- 2. Traditional Chinese Palettes -->
      <div class="lacquer-card side-card corner-ornament">
        <div class="brass-kicker">《中国传统色》诗词染境</div>
        <h2>四时东方墙地面色谱</h2>
        <div class="palette-grid">
          <button
            v-for="pKey in fourPaletteKeys"
            :key="pKey"
            type="button"
            class="pal-chip"
            :class="{ active: studioStore.scene.palette === pKey }"
            @click="handleChangePalette(pKey)"
          >
            <span class="swatch-duo">
              <i :style="{ background: PALETTES[pKey].primary }"></i>
              <i :style="{ background: PALETTES[pKey].secondary }"></i>
            </span>
            <div class="pal-meta">
              <strong>{{ PALETTES[pKey].name }}</strong>
              <small>{{ PALETTES[pKey].primary }}</small>
            </div>
          </button>
        </div>
        <blockquote class="pal-poem">{{ currentPaletteMeta.quote }}</blockquote>
      </div>

      <!-- 3. 24 Solar Terms × 12 Shichen Sundial -->
      <div class="lacquer-card side-card corner-ornament">
        <div class="brass-kicker">二十四节气 × 十二时辰真太阳阴影</div>
        <div class="sun-head">
          <h2>光影日晷罗盘</h2>
          <button type="button" class="btn-ghost" @click="toggleSunTimelapse">
            {{ autoPlaySun ? '⏸ 暂停流转' : '▶ 昼夜流转' }}
          </button>
        </div>

        <div class="solar-row">
          <div class="four-terms">
            <button
              v-for="tm in ['春分', '夏至', '秋分', '冬至']"
              :key="tm"
              type="button"
              class="term-btn"
              :class="{ active: studioStore.scene.solarTerm === tm }"
              @click="studioStore.scene.solarTerm = tm; handleSolarChange()"
            >
              {{ tm }}
            </button>
          </div>
          <select
            v-model="studioStore.scene.solarTerm"
            class="dark-select"
            @change="handleSolarChange"
          >
            <option v-for="st in SOLAR_TERMS" :key="st.name" :value="st.name">
              {{ st.name }}（赤纬 {{ st.declination > 0 ? '+' : '' }}{{ st.declination }}°）
            </option>
          </select>
        </div>

        <div class="hour-slider-wrap">
          <div class="shichen-row">
            <span>{{ solarInfo.shichenText }}</span>
          </div>
          <input
            v-model.number="studioStore.scene.solarHour"
            type="range"
            min="5"
            max="23"
            step="0.1"
            @input="handleSolarChange"
          />
          <div class="ticks">
            <span>卯时 06:00</span>
            <span>午时 12:00</span>
            <span>申时 16:00</span>
            <span>亥时 22:00</span>
          </div>
        </div>
        <p class="sun-telemetry">{{ solarInfo.telemetryText }}</p>
      </div>

      <!-- 4. Export / WebXR AR / Publish Actions -->
      <div class="lacquer-card side-card action-dock">
        <button type="button" class="btn-ghost" @click="showXrModal = true">
          <OrientalIcon name="mobile" :size="14" />
          <span>扫码 WebXR 实景投射</span>
        </button>
        <button type="button" class="btn-brass" @click="showPublishModal = true">
          <OrientalIcon name="save" :size="14" />
          <span>封存 / 发布群岛</span>
        </button>
      </div>
    </aside>

    <!-- 2D Floorplan Modal -->
    <Floorplan2DDrawer
      :visible="showFloorplanModal"
      :initial-walls="studioStore.scene.walls"
      :initial-openings="studioStore.scene.openings"
      @close="showFloorplanModal = false"
      @apply="handleFloorplanApply"
    />

    <!-- WebXR AR Modal -->
    <WebXRModal
      :visible="showXrModal"
      :island-title="studioStore.islandMeta.title"
      :palette-name="currentPaletteMeta.name"
      :item-count="studioStore.scene.items.length"
      @close="showXrModal = false"
    />

    <!-- Save & Publish Dialog -->
    <transition name="fade-toast">
      <div v-if="showPublishModal" class="pub-backdrop" @click.self="showPublishModal = false">
        <div class="pub-modal lacquer-card corner-ornament">
          <div class="pub-head">
            <div>
              <span class="brass-kicker">入驻万家雅集群岛 · 共创东方雅居</span>
              <h3>封存并发布微缩家岛</h3>
            </div>
            <button type="button" class="btn-ghost" @click="showPublishModal = false">✕</button>
          </div>

          <label class="field-lbl">
            <span>雅居题名</span>
            <input v-model="studioStore.islandMeta.title" type="text" class="search-input" />
          </label>
          <label class="field-lbl">
            <span>意境副题</span>
            <input v-model="studioStore.islandMeta.subtitle" type="text" class="search-input" />
          </label>
          <label class="field-lbl">
            <span>营造手记</span>
            <textarea v-model="studioStore.islandMeta.storyNote" rows="3" class="search-input"></textarea>
          </label>

          <div class="pub-summary">
            面积 <strong>{{ studioStore.areaSqm }} ㎡</strong> · 色谱
            <strong>{{ currentPaletteMeta.name }}</strong> · 器物
            <strong>{{ studioStore.scene.items.length }} 件</strong>
          </div>

          <div class="pub-btns">
            <button type="button" class="btn-ghost" :disabled="saving" @click="handleSaveIsland(false)">
              仅存私密草稿
            </button>
            <button type="button" class="btn-cinnabar" :disabled="saving" @click="handleSaveIsland(true)">
              <OrientalIcon name="lantern" :size="14" />
              <span>正式发布至万家雅集群岛</span>
            </button>
          </div>
        </div>
      </div>
    </transition>
  </main>
</template>

<style scoped>
.studio-root {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
}

.studio-canvas {
  position: fixed;
  inset: 0;
  z-index: 1;
}

.studio-top-ribbon {
  position: fixed;
  top: calc(var(--header-height) + 16px);
  left: 50%;
  transform: translateX(-50%);
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 7px 11px;
  border-radius: 12px;
  white-space: nowrap;
}
.cam-pills {
  display: flex;
  gap: 6px;
}

.studio-toast {
  position: fixed;
  top: calc(var(--header-height) + 74px);
  left: 50%;
  transform: translateX(-50%);
  z-index: 50;
  padding: 9px 16px;
  border-color: var(--brass);
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12.5px;
  color: var(--brass-bright);
}

.collision-alert {
  position: fixed;
  top: calc(var(--header-height) + 74px);
  left: 50%;
  transform: translateX(-50%);
  z-index: 40;
  padding: 8px 15px;
  border-color: var(--cinnabar-bright);
  background: rgba(155, 34, 26, 0.88);
  color: #fff5ee;
  font-size: 12px;
  font-weight: 600;
}

.selected-hud {
  position: fixed;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 22;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 9px 15px;
  border-color: var(--brass);
}
.sel-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}
.sel-meta strong {
  font-size: 13px;
  color: var(--brass-bright);
}
.sel-meta small {
  font-size: 11px;
  color: var(--ink-muted);
}
.sel-btns {
  display: flex;
  gap: 6px;
}

.studio-side {
  position: fixed;
  top: calc(var(--header-height) + 18px);
  bottom: 16px;
  width: 318px;
  z-index: 15;
  display: flex;
  flex-direction: column;
  gap: 10px;
  overflow-y: auto;
}
.left-panel {
  left: 14px;
}
.right-panel {
  right: 14px;
  width: 320px;
}

.side-card {
  padding: 12px 14px;
}
.lib-head-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.count-pill {
  font-size: 10.5px;
  color: var(--celadon);
}
.side-card h2 {
  font-size: 14.5px;
  margin-top: 2px;
  margin-bottom: 8px;
}

.search-input {
  width: 100%;
  background: var(--surface-input);
  border: 1px solid var(--brass-border);
  border-radius: 5px;
  padding: 7px 10px;
  font-size: 12px;
  color: var(--xuan);
  outline: none;
  margin-bottom: 7px;
}
.search-input:focus {
  border-color: var(--brass);
}

.era-pills {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 4px;
  margin-bottom: 6px;
}
.era-btn {
  padding: 4px 2px;
  border-radius: 4px;
  border: 1px solid var(--border-subtle);
  background: var(--surface-input);
  color: var(--ink-muted);
  font-size: 10.5px;
  cursor: pointer;
}
.era-btn.active {
  border-color: var(--cinnabar-bright);
  background: rgba(178, 53, 43, 0.24);
  color: #ffe8e2;
  font-weight: 600;
}

.cat-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 8px;
}
.cat-btn {
  padding: 3px 7px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.09);
  background: rgba(255, 255, 255, 0.03);
  color: var(--ink-muted);
  font-size: 10.5px;
  cursor: pointer;
}
.cat-btn.active {
  border-color: var(--brass);
  background: var(--brass-soft);
  color: var(--brass-bright);
  font-weight: 600;
}

.artifact-list {
  max-height: 265px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding-right: 2px;
}
.artifact-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 7px;
  padding: 6px 8px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.035);
  border: 1px solid rgba(255, 255, 255, 0.07);
}
.artifact-item:hover {
  border-color: rgba(212, 174, 106, 0.42);
}
.art-title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 5px;
}
.art-info strong {
  font-size: 11.5px;
  color: var(--xuan);
}
.art-info small {
  display: block;
  font-size: 10px;
  color: var(--ink-muted);
  margin-top: 2px;
}
.mount-tag {
  font-size: 9.5px;
  padding: 1px 5px;
  border-radius: 4px;
  background: rgba(143, 174, 168, 0.18);
  color: var(--celadon);
  border: 1px solid rgba(143, 174, 168, 0.3);
}
.lock-tag {
  font-size: 9.5px;
  padding: 1px 5px;
  border-radius: 4px;
  background: rgba(178, 53, 43, 0.25);
  color: #ffb8ae;
  cursor: pointer;
}
.add-btn {
  flex-shrink: 0;
  padding: 5px 8px;
  border-radius: 6px;
  border: 1px solid var(--brass-border-strong);
  background: var(--brass-soft);
  color: var(--brass-bright);
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
}
.add-btn:hover {
  background: var(--brass);
  color: #191208;
}

.ai-quick-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-bottom: 7px;
}
.ai-quick-tags button {
  padding: 3px 7px;
  border-radius: 999px;
  border: 1px solid var(--brass-border);
  background: rgba(212, 174, 106, 0.08);
  color: var(--xuan-soft);
  font-size: 10px;
  cursor: pointer;
}
.ai-quick-tags button.active,
.ai-quick-tags button:hover {
  border-color: var(--brass);
  background: var(--brass-soft);
  color: var(--brass-bright);
}
.ai-row {
  display: flex;
  gap: 6px;
}
.dark-select {
  background: var(--surface-input);
  border: 1px solid var(--brass-border);
  border-radius: 5px;
  padding: 6px 8px;
  font-size: 11.5px;
  color: var(--xuan);
  outline: none;
}
.ai-status {
  margin-top: 7px;
  font-size: 11px;
  color: var(--celadon);
  line-height: 1.45;
}

.win-stack {
  max-height: 195px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding-right: 2px;
}
.win-btn {
  text-align: left;
  padding: 6px 9px;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(255, 255, 255, 0.03);
  cursor: pointer;
}
.win-row-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.win-btn strong {
  font-size: 11.5px;
  color: var(--xuan);
}
.win-row-top span {
  font-size: 9.5px;
  color: var(--celadon);
}
.win-btn small {
  display: block;
  font-size: 10px;
  color: var(--ink-muted);
  margin-top: 2px;
}
.win-btn.active {
  border-color: var(--brass);
  background: var(--brass-soft);
}
.win-btn.active strong {
  color: var(--brass-bright);
}

.palette-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}
.pal-chip {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(255, 255, 255, 0.03);
  cursor: pointer;
  text-align: left;
}
.pal-chip.active {
  border-color: var(--brass);
  background: var(--brass-soft);
}
.swatch-duo {
  width: 18px;
  height: 26px;
  border-radius: 4px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  border: 1px solid rgba(255, 255, 255, 0.25);
  flex-shrink: 0;
}
.swatch-duo i {
  flex: 1;
}
.pal-meta strong {
  display: block;
  font-size: 11.5px;
}
.pal-meta small {
  font-size: 9.5px;
  color: var(--ink-muted);
}
.pal-poem {
  margin-top: 8px;
  padding: 6px 9px;
  border-left: 2px solid var(--brass);
  background: rgba(255, 255, 255, 0.03);
  font-size: 10.5px;
  line-height: 1.48;
  color: var(--xuan-soft);
}

.sun-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 7px;
}
.sun-head h2 {
  margin-bottom: 0;
}
.solar-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 8px;
}
.four-terms {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 5px;
}
.term-btn {
  padding: 5px 4px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.03);
  color: var(--ink-muted);
  font-size: 11.5px;
  cursor: pointer;
}
.term-btn.active {
  border-color: var(--brass);
  background: var(--brass-soft);
  color: var(--brass-bright);
  font-weight: 600;
}
.shichen-row {
  font-size: 11.5px;
  color: var(--brass-bright);
  margin-bottom: 5px;
}
.ticks {
  display: flex;
  justify-content: space-between;
  font-size: 9.5px;
  color: var(--ink-muted);
  margin-top: 3px;
}
.sun-telemetry {
  margin-top: 7px;
  font-size: 10.5px;
  line-height: 1.45;
  color: var(--celadon);
}

.action-dock {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 7px;
}

.pub-backdrop {
  position: fixed;
  inset: 0;
  z-index: 95;
  background: rgba(6, 9, 12, 0.78);
  backdrop-filter: blur(8px);
  display: grid;
  place-items: center;
  padding: 20px;
}
.pub-modal {
  width: min(480px, 94vw);
  padding: 20px 22px;
  border-top: 3px solid var(--cinnabar-bright);
  background: var(--bg-lacquer-elevated);
}
.pub-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 14px;
}
.field-lbl {
  display: block;
  margin-bottom: 8px;
}
.field-lbl span {
  display: block;
  font-size: 11.5px;
  color: var(--brass);
  margin-bottom: 4px;
}
.pub-summary {
  padding: 8px 11px;
  border-radius: 8px;
  background: rgba(143, 174, 168, 0.1);
  font-size: 12px;
  color: var(--celadon);
  margin-bottom: 14px;
}
.pub-btns {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.fade-toast-enter-active,
.fade-toast-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.fade-toast-enter-from,
.fade-toast-leave-to {
  opacity: 0;
  transform: translate(-50%, -8px);
}

@media (max-width: 1180px) {
  .studio-top-ribbon {
    display: none;
  }
}
</style>
