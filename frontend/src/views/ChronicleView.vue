<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { apiClient } from '@/api/client'
import WholeBuildingStage, {
  type StageLightMood,
  type StageViewPreset,
} from '@/components/common/WholeBuildingStage.vue'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import TimberTectonicMorpher from '@/components/chronicle/TimberTectonicMorpher.vue'
import DetailSpecimenInspector from '@/components/chronicle/DetailSpecimenInspector.vue'
import RegionalAtlasView from '@/views/RegionalAtlasView.vue'
import { ERA_MONUMENTS_FALLBACK } from '@/constants/monumentsAndAtlasData'
import { ERA_TECTONICS_FALLBACK } from '@/constants/orientalTheme'
import {
  AUTHORITATIVE_REFERENCES,
  PROVINCE_TIMBER_CLUSTERS,
  SONG_YUAN_BOOK_SPREADS,
} from '@/constants/songYuanTimberCanon'
import {
  resolveDetailInspection,
  type DetailInspectionSpec,
} from '@/constants/monumentDetailCatalog'
import { useMentorStore } from '@/stores/useMentorStore'
import type { EraMonumentDto, EraTectonicDto, MonumentHotspotDto } from '@/types/api'

const route = useRoute()
const router = useRouter()
const mentorStore = useMentorStore()

type ChronicleMode = 'ERAS' | 'SECTION' | 'ATLAS'

const activeMode = ref<ChronicleMode>(
  route.query.tab === 'atlas' ? 'ATLAS' : route.query.tab === 'section' ? 'SECTION' : 'ERAS',
)

const allMonuments = ref<EraMonumentDto[]>(ERA_MONUMENTS_FALLBACK)
const tectonics = ref<EraTectonicDto[]>(ERA_TECTONICS_FALLBACK)

// ── 严谨八纪编年分期（彻底打通首页立体书与宋元原构权威正典！） ──
type DynastyKey =
  | 'qinhan'
  | 'tang'
  | 'wudai'
  | 'song'
  | 'liaojin'
  | 'yuan'
  | 'mingqing'
  | 'modern'

interface DynastyMeta {
  key: DynastyKey
  shortLabel: string
  fullLabel: string
  span: string
  tectonicEraCode: string
  tectonicIndex: number
  accentHex: string
}

const DYNASTY_DEFS: DynastyMeta[] = [
  {
    key: 'qinhan',
    shortLabel: '秦汉',
    fullLabel: '先秦两汉 · 高台崇阙',
    span: '前 221 — 220',
    tectonicEraCode: 'qinhan',
    tectonicIndex: 0,
    accentHex: '#C86D52',
  },
  {
    key: 'tang',
    shortLabel: '盛唐',
    fullLabel: '魏晋隋唐 · 豪劲大木',
    span: '618 — 907',
    tectonicEraCode: 'tang',
    tectonicIndex: 1,
    accentHex: '#DF8B57',
  },
  {
    key: 'wudai',
    shortLabel: '五代',
    fullLabel: '五代承启 · 江南孤构',
    span: '907 — 960',
    tectonicEraCode: 'tang',
    tectonicIndex: 1,
    accentHex: '#D1935A',
  },
  {
    key: 'song',
    shortLabel: '北宋',
    fullLabel: '两宋法式 · 材分举折',
    span: '960 — 1279',
    tectonicEraCode: 'song',
    tectonicIndex: 2,
    accentHex: '#7FB5A8',
  },
  {
    key: 'liaojin',
    shortLabel: '辽金',
    fullLabel: '辽金巨构 · 叉柱斜撑',
    span: '916 — 1234',
    tectonicEraCode: 'song',
    tectonicIndex: 2,
    accentHex: '#B6A578',
  },
  {
    key: 'yuan',
    shortLabel: '蒙元',
    fullLabel: '蒙元剧变 · 大额减柱',
    span: '1271 — 1368',
    tectonicEraCode: 'mingqing',
    tectonicIndex: 3,
    accentHex: '#5F9DA8',
  },
  {
    key: 'mingqing',
    shortLabel: '明清',
    fullLabel: '明清官式 · 样式雷脉',
    span: '1368 — 1911',
    tectonicEraCode: 'mingqing',
    tectonicIndex: 3,
    accentHex: '#E8BC5A',
  },
  {
    key: 'modern',
    shortLabel: '今传',
    fullLabel: '当代东方 · 地域转译',
    span: '1920s — 至今',
    tectonicEraCode: 'modern',
    tectonicIndex: 4,
    accentHex: '#9BB6B0',
  },
]

function resolveDynastyKey(m: EraMonumentDto): DynastyKey {
  if (m.monumentCode === 'wudai_hualin') return 'wudai'
  if (m.monumentCode === 'song_yingxian_pagoda' || m.monumentCode === 'liao_dulesi') return 'liaojin'
  if (m.monumentCode === 'yuan_yonglegong') return 'yuan'
  if (m.eraCode === 'qinhan') return 'qinhan'
  if (m.eraCode === 'tang') return 'tang'
  if (m.eraCode === 'song') return 'song'
  if (m.eraCode === 'mingqing') return 'mingqing'
  return 'modern'
}

const MONUMENT_SHORT_NAMES: Record<string, string> = {
  han_weiyang: '汉长安未央宫',
  han_watchtower_manor: '东汉绿釉望楼',
  han_gaoyi_que: '雅安高颐双石阙',
  tang_foguang: '五台佛光寺东大殿',
  tang_nanchan: '五台南禅寺 (782最古)',
  tang_daming_hanyuan: '大明宫含元殿',
  tang_dayanta: '长安慈恩大雁塔',
  wudai_hualin: '福州华林寺大殿 (964)',
  song_monidian: '正定摩尼殿 (十字抱厦)',
  song_tengwang: '宋画南昌滕王阁',
  song_jinci_hall: '太原晋祠圣母殿',
  song_yingxian_pagoda: '朔州应县释迦木塔',
  liao_dulesi: '蓟州独乐寺观音阁',
  yuan_yonglegong: '芮城永乐宫三清殿',
  mingqing_taihe: '紫禁城太和金殿',
  mingqing_qiniandian: '北京天坛祈年殿',
  mingqing_belltower: '明代西安钟楼',
  modern_jingdezhen_vault: '景德镇御窑双曲拱馆',
  modern_museum: '东方地域山水馆',
  modern_crown_pavilion: '东方之冠巨拱馆',
}

interface DynastyBucket {
  meta: DynastyMeta
  items: EraMonumentDto[]
}

const dynastyBuckets = computed<DynastyBucket[]>(() => {
  return DYNASTY_DEFS.map((meta) => {
    const items = allMonuments.value
      .filter((m) => resolveDynastyKey(m) === meta.key)
      .sort((a, b) => (a.subOrder ?? 1) - (b.subOrder ?? 1))
    return { meta, items }
  }).filter((b) => b.items.length > 0)
})

const orderedAllMonuments = computed<EraMonumentDto[]>(() =>
  dynastyBuckets.value.flatMap((b) => b.items),
)

const activeDynastyKey = ref<DynastyKey>('tang')
const selectedMonumentCode = ref<string>('tang_foguang')

const currentBucket = computed<DynastyBucket>(
  () =>
    dynastyBuckets.value.find((b) => b.meta.key === activeDynastyKey.value) ||
    dynastyBuckets.value[0],
)

const currentMonument = computed<EraMonumentDto>(() => {
  const inBucket = currentBucket.value?.items.find(
    (m) => m.monumentCode === selectedMonumentCode.value,
  )
  return inBucket || currentBucket.value?.items[0] || ERA_MONUMENTS_FALLBACK[0]
})

const globalIndex = computed(() => {
  const idx = orderedAllMonuments.value.findIndex(
    (m) => m.monumentCode === currentMonument.value.monumentCode,
  )
  return idx >= 0 ? idx : 0
})

const currentTectonic = computed<EraTectonicDto | undefined>(() => {
  const tCode = currentBucket.value?.meta.tectonicEraCode || currentMonument.value.eraCode
  return tectonics.value.find((t) => t.eraCode === tCode)
})

const sectionEraIndex = ref(1)

// ── 3D Stage & Craftsmanship Detail Inspection State ──
const stageRef = ref<InstanceType<typeof WholeBuildingStage> | null>(null)
const hoveredHotspotId = ref<string | null>(null)
const xrayRoof = ref(false)
const autoRotate = ref(true)
const lightMood = ref<StageLightMood>('DUSK')
const viewPreset = ref<StageViewPreset>('AERIAL')

// 细部匠心独览匣（点击任意细部或三维标牌，独立鉴赏建模 + 讲义！）
const inspectingDetailIdx = ref<number | null>(null)
const currentDetailSpecs = computed<DetailInspectionSpec[]>(() =>
  (currentMonument.value.hotspots || []).map((hp) =>
    resolveDetailInspection(currentMonument.value, hp),
  ),
)
const activeInspectionSpec = computed<DetailInspectionSpec | null>(() => {
  if (inspectingDetailIdx.value === null) return null
  return currentDetailSpecs.value[inspectingDetailIdx.value] || null
})

// 宋元 28 筑权威双索引侧滑抽屉
const showCanonDrawer = ref(false)
const canonDrawerTab = ref<'PERIOD' | 'PROVINCE'>('PERIOD')

function switchMode(mode: ChronicleMode) {
  activeMode.value = mode
  inspectingDetailIdx.value = null
  showCanonDrawer.value = false
  if (mode === 'SECTION') {
    sectionEraIndex.value = currentBucket.value?.meta.tectonicIndex ?? 1
  }
  router.replace({
    path: '/chronicle',
    query: mode === 'ATLAS' ? { tab: 'atlas' } : mode === 'SECTION' ? { tab: 'section' } : {},
  })
}

watch(
  () => route.query.tab,
  (tab) => {
    activeMode.value = tab === 'atlas' ? 'ATLAS' : tab === 'section' ? 'SECTION' : 'ERAS'
  },
)

function selectDynasty(key: DynastyKey) {
  activeDynastyKey.value = key
  const bucket = dynastyBuckets.value.find((b) => b.meta.key === key)
  if (bucket && bucket.items.length > 0) {
    selectedMonumentCode.value = bucket.items[0].monumentCode
    sectionEraIndex.value = bucket.meta.tectonicIndex
  }
  hoveredHotspotId.value = null
  inspectingDetailIdx.value = null
  viewPreset.value = 'AERIAL'
}

function selectMonument(mon: EraMonumentDto) {
  activeDynastyKey.value = resolveDynastyKey(mon)
  selectedMonumentCode.value = mon.monumentCode
  hoveredHotspotId.value = null
  inspectingDetailIdx.value = null
  viewPreset.value = 'AERIAL'
}

function stepGlobalMonument(delta: number) {
  const list = orderedAllMonuments.value
  if (list.length === 0) return
  const next = (globalIndex.value + delta + list.length) % list.length
  selectMonument(list[next])
}

function openDetailByIndex(idx: number) {
  const hps = currentMonument.value.hotspots || []
  if (idx < 0 || idx >= hps.length) return
  hoveredHotspotId.value = hps[idx].id
  stageRef.value?.focusHotspot(hps[idx])
  inspectingDetailIdx.value = idx
}

function handleStageHotspotClick(hp: MonumentHotspotDto) {
  const hps = currentMonument.value.hotspots || []
  const idx = hps.findIndex((h) => h.id === hp.id)
  if (idx >= 0) {
    openDetailByIndex(idx)
  }
}

function stepInspectDetail(delta: number) {
  const total = currentDetailSpecs.value.length
  if (total === 0 || inspectingDetailIdx.value === null) return
  const next = (inspectingDetailIdx.value + delta + total) % total
  inspectingDetailIdx.value = next
  const hp = currentMonument.value.hotspots?.[next]
  if (hp) {
    hoveredHotspotId.value = hp.id
    stageRef.value?.focusHotspot(hp)
  }
}

function closeInspector() {
  inspectingDetailIdx.value = null
  hoveredHotspotId.value = null
}

function toggleCameraPreset() {
  xrayRoof.value = false
  const next: StageViewPreset = viewPreset.value === 'AWE' ? 'AERIAL' : 'AWE'
  viewPreset.value = next
  stageRef.value?.setCameraPreset(next)
}

function jumpToMonumentByGlb(glbUrl?: string) {
  if (!glbUrl) return
  const hit = allMonuments.value.find((m) => m.glbUrl === glbUrl)
  if (hit) {
    selectMonument(hit)
    showCanonDrawer.value = false
    activeMode.value = 'ERAS'
  }
}

function askMentorAboutMonument() {
  const m = currentMonument.value
  mentorStore.openDrawer('ask')
  mentorStore.runAsk(
    `请结合《营造法式》与潘谷西《中国建筑史》，解读「${m.monumentName}」在斗拱铺作、屋顶举折与空间格局上的时代特征。`,
  )
}

function askMentorAboutDetail(spec: DetailInspectionSpec) {
  mentorStore.openDrawer('ask')
  mentorStore.runAsk(
    `请详细讲解「${currentMonument.value.monumentName}」中的「${spec.title}」在力学构造、古籍制度与当代东方居室转译中的匠心。`,
  )
}

function openDeconstruct(code?: string) {
  const target = code || currentMonument.value.deconstructCode
  router.push(target ? { path: '/deconstruct', query: { code: target } } : '/deconstruct')
}

onMounted(async () => {
  const [monList, tecList] = await Promise.all([
    apiClient.getEraMonuments(),
    apiClient.getEraTectonics(),
  ])
  if (monList.length > 0) {
    const apiCodes = new Set(monList.map((m) => m.monumentCode))
    const extraCanon = ERA_MONUMENTS_FALLBACK.filter((m) => !apiCodes.has(m.monumentCode))
    allMonuments.value = [...monList, ...extraCanon]
  }
  if (tecList.length > 0) tectonics.value = tecList

  const qCode = typeof route.query.code === 'string' ? route.query.code : ''
  if (qCode) {
    const matched = allMonuments.value.find((m) => m.monumentCode === qCode)
    if (matched) selectMonument(matched)
  }
})
</script>

<template>
  <main class="chronicle-hall">
    <!-- ══ 顶部极净无框一字眉栏（摒弃圆角方框与胶囊堆砌！） ══ -->
    <header class="chronicle-top-strip">
      <nav class="mode-tabs" aria-label="千秋筑脉视图切换">
        <button
          type="button"
          class="mode-tab"
          :class="{ active: activeMode === 'ERAS' }"
          @click="switchMode('ERAS')"
        >
          <OrientalIcon name="sundial" :size="14" />
          <span>编年殿宇 · 八纪 {{ orderedAllMonuments.length }} 筑</span>
        </button>

        <button
          type="button"
          class="mode-tab"
          :class="{ active: activeMode === 'SECTION' }"
          @click="switchMode('SECTION')"
        >
          <OrientalIcon name="ruler" :size="14" />
          <span>大木横剖 · 梁思成演进尺</span>
        </button>

        <button
          type="button"
          class="mode-tab"
          :class="{ active: activeMode === 'ATLAS' }"
          @click="switchMode('ATLAS')"
        >
          <OrientalIcon name="map" :size="14" />
          <span>山河舆图 · 九州与江西十一市</span>
        </button>
      </nav>

      <!-- 编年殿宇模式下的极简右侧微控 -->
      <div v-if="activeMode === 'ERAS'" class="top-right-tools">
        <div class="light-switches" aria-label="天光氛围">
          <button
            type="button"
            class="txt-tool"
            :class="{ active: lightMood === 'DUSK' }"
            @click="lightMood = 'DUSK'"
          >
            丹霞
          </button>
          <i class="tool-sep"></i>
          <button
            type="button"
            class="txt-tool"
            :class="{ active: lightMood === 'DAY' }"
            @click="lightMood = 'DAY'"
          >
            晴昼
          </button>
          <i class="tool-sep"></i>
          <button
            type="button"
            class="txt-tool"
            :class="{ active: lightMood === 'NIGHT' }"
            @click="lightMood = 'NIGHT'"
          >
            夜阑
          </button>
        </div>

        <button
          type="button"
          class="hairline-btn"
          :class="{ active: xrayRoof }"
          @click="xrayRoof = !xrayRoof"
        >
          <OrientalIcon name="layers" :size="13" />
          <span>{{ xrayRoof ? '合拢四层' : '四层揭顶' }}</span>
        </button>

        <button type="button" class="hairline-btn" @click="toggleCameraPreset">
          <OrientalIcon :name="viewPreset === 'AWE' ? 'aerial' : 'awe'" :size="13" />
          <span>{{ viewPreset === 'AWE' ? '鸟瞰' : '丹陛仰视' }}</span>
        </button>

        <button
          type="button"
          class="hairline-btn canon-btn"
          :class="{ active: showCanonDrawer }"
          @click="showCanonDrawer = !showCanonDrawer"
        >
          <OrientalIcon name="scroll" :size="13" />
          <span>宋元原构 28 筑名录</span>
        </button>
      </div>
    </header>

    <!-- ════════════════════════════════════════════════════════════════════
         MODE 1 · 编年殿宇：全幅沉檀明暗对照剧场 + 细部点击独览建模
         ════════════════════════════════════════════════════════════════════ -->
    <template v-if="activeMode === 'ERAS'">
      <div class="stage-fullbleed">
        <WholeBuildingStage
          ref="stageRef"
          :glb-url="currentMonument.glbUrl"
          :accent-hex="currentBucket?.meta.accentHex || '#E6CB8E'"
          :hotspots="currentMonument.hotspots"
          :active-hotspot-id="hoveredHotspotId"
          :xray-roof="xrayRoof"
          :auto-rotate="autoRotate"
          :light-mood="lightMood"
          :frustum-shift-x="0.14"
          :paused="Boolean(activeInspectionSpec)"
          @select-hotspot="handleStageHotspotClick"
        />
      </div>

      <!-- 柔和左侧沉檀暗角：衬托无框排字，右侧 70% 彻底通透留给整栋古建 -->
      <div class="stage-chiaroscuro" aria-hidden="true"></div>

      <!-- 左侧无框《营造考工笺》（告别 396px 黑盒方框！） -->
      <aside class="editorial-margin">
        <div class="ed-eyebrow">
          <span class="cinnabar-seal">{{ currentBucket?.meta.shortLabel }}</span>
          <span class="ed-span">{{ currentMonument.periodSpan }}</span>
          <span class="ed-dot">·</span>
          <span class="ed-loc">{{ currentMonument.locationLabel.split(' · ')[0] }}</span>
        </div>

        <h1 class="ed-title">
          {{ MONUMENT_SHORT_NAMES[currentMonument.monumentCode] || currentMonument.monumentName }}
        </h1>

        <p class="ed-tagline">{{ currentMonument.tagline }}</p>

        <!-- 无框泥金细线三项法式指标（告别廉价进度条！） -->
        <div v-if="currentTectonic" class="ed-metrics-strip">
          <div class="em-cell">
            <strong>{{ Math.round(currentTectonic.dougongHeightRatio * 100) }}<small>%</small></strong>
            <span>斗拱占柱高</span>
          </div>
          <div class="em-cell">
            <strong>{{ currentTectonic.eaveOverhangM.toFixed(1) }}<small>m</small></strong>
            <span>出檐悬挑</span>
          </div>
          <div class="em-cell">
            <strong>{{ currentTectonic.eyeHeightM.toFixed(2) }}<small>m</small></strong>
            <span>居室视高</span>
          </div>
        </div>

        <!-- 细部匠心索引：点击任一条目（或直接点击三维标牌），立即单独开启该细部三维建模与讲义！ -->
        <div class="detail-index-block">
          <div class="di-head">
            <span class="di-kicker">细部匠心 · 点击独览三维建模与讲义</span>
            <span class="di-count">{{ currentDetailSpecs.length }} 处可剖</span>
          </div>

          <div class="di-list" @mouseleave="hoveredHotspotId = null">
            <button
              v-for="(spec, idx) in currentDetailSpecs"
              :key="spec.id"
              type="button"
              class="di-row"
              :class="{ active: hoveredHotspotId === currentMonument.hotspots?.[idx]?.id }"
              @mouseenter="hoveredHotspotId = currentMonument.hotspots?.[idx]?.id || null"
              @focus="hoveredHotspotId = currentMonument.hotspots?.[idx]?.id || null"
              @click="openDetailByIndex(idx)"
            >
              <span class="di-num">0{{ idx + 1 }}</span>
              <div class="di-text">
                <strong>{{ spec.title }}</strong>
                <span>{{ spec.mode === 'SPECIMEN' ? '专器拆解建模' : '剥离该层独览' }} · {{ spec.badge }}</span>
              </div>
              <span class="di-cue">独览 ↗</span>
            </button>
          </div>
        </div>

        <!-- 底部极简文字延展 -->
        <div class="ed-links">
          <button type="button" class="ed-link-btn primary" @click="openDetailByIndex(0)">
            <OrientalIcon name="mortise" :size="13" />
            <span>开启细部独立观摩</span>
          </button>
          <button type="button" class="ed-link-btn" @click="askMentorAboutMonument">
            <OrientalIcon name="scroll" :size="13" />
            <span>请先生讲此殿</span>
          </button>
        </div>
      </aside>

      <!-- 底部两层无框编年长轴：上层同代名筑切换丝带 + 下层八纪一字界尺 -->
      <footer class="chronicle-bottom-rail">
        <div class="sub-monuments-row">
          <div class="sub-monuments-strip">
            <button
              v-for="mon in currentBucket?.items || []"
              :key="mon.monumentCode"
              type="button"
              class="sub-mon-btn"
              :class="{ active: mon.monumentCode === currentMonument.monumentCode }"
              @click="selectMonument(mon)"
            >
              <span class="smb-type">{{ mon.buildingType }}</span>
              <strong>{{ MONUMENT_SHORT_NAMES[mon.monumentCode] || mon.monumentName }}</strong>
            </button>
          </div>

          <div class="stepper-minimal">
            <button type="button" class="sm-arrow" title="上一座名筑" @click="stepGlobalMonument(-1)">
              ◀
            </button>
            <span class="sm-num">
              {{ String(globalIndex + 1).padStart(2, '0') }} / {{ orderedAllMonuments.length }}
            </span>
            <button type="button" class="sm-arrow" title="下一座名筑" @click="stepGlobalMonument(1)">
              ▶
            </button>
            <i class="tool-sep"></i>
            <button
              type="button"
              class="txt-tool"
              :class="{ active: autoRotate }"
              @click="autoRotate = !autoRotate"
            >
              {{ autoRotate ? '环视中' : '环视' }}
            </button>
          </div>
        </div>

        <!-- 八纪一字泥金编年轴（秦汉 · 盛唐 · 五代 · 北宋 · 辽金 · 蒙元 · 明清 · 今传） -->
        <div class="eight-dynasty-axis" role="tablist" aria-label="华夏建筑八纪编年">
          <button
            v-for="bucket in dynastyBuckets"
            :key="bucket.meta.key"
            type="button"
            class="dyn-cell"
            :class="{ active: bucket.meta.key === activeDynastyKey }"
            @click="selectDynasty(bucket.meta.key)"
          >
            <span class="dyn-brush" aria-hidden="true"></span>
            <div class="dyn-top">
              <strong>{{ bucket.meta.shortLabel }}</strong>
              <span class="dyn-cnt">{{ bucket.items.length }} 筑</span>
            </div>
            <span class="dyn-span">{{ bucket.meta.span }}</span>
          </button>
        </div>
      </footer>
    </template>

    <!-- ════════════════════════════════════════════════════════════════════
         MODE 2 · 大木横剖：泥金宋刻《梁思成断代演进横剖仪》（全幅主展！）
         ════════════════════════════════════════════════════════════════════ -->
    <section v-else-if="activeMode === 'SECTION'" class="section-stage-host">
      <TimberTectonicMorpher
        v-if="tectonics.length > 0"
        :tectonics="tectonics"
        :active-era-index="sectionEraIndex"
        @select-era="(idx: number) => (sectionEraIndex = idx)"
      />
    </section>

    <!-- ════════════════════════════════════════════════════════════════════
         MODE 3 · 山河舆图：古法泥金丹青九州与江西十一市舆图
         ════════════════════════════════════════════════════════════════════ -->
    <section v-else class="atlas-stage-host">
      <RegionalAtlasView :embedded="true" />
    </section>

    <!-- ══ 宋元原构 28 筑权威双索引侧滑抽屉 ══ -->
    <transition name="drawer-slide">
      <aside v-if="showCanonDrawer" class="canon-index-drawer">
        <div class="cid-head">
          <div>
            <span class="cid-kicker">中国现存宋元及以前原构木建筑权威双索引</span>
            <h3>时序六纪 × 分省七域国保谱系</h3>
          </div>
          <button type="button" class="cid-close" @click="showCanonDrawer = false">✕</button>
        </div>

        <div class="cid-tabs">
          <button
            type="button"
            :class="{ active: canonDrawerTab === 'PERIOD' }"
            @click="canonDrawerTab = 'PERIOD'"
          >
            按时序断代查阅
          </button>
          <button
            type="button"
            :class="{ active: canonDrawerTab === 'PROVINCE' }"
            @click="canonDrawerTab = 'PROVINCE'"
          >
            按分省地理分布（山西 70%+）
          </button>
        </div>

        <div class="cid-scroll">
          <template v-if="canonDrawerTab === 'PERIOD'">
            <div v-for="sp in SONG_YUAN_BOOK_SPREADS" :key="sp.id" class="cid-group">
              <div class="cid-group-title">
                <strong>{{ sp.folioTitle }}</strong>
                <span>{{ sp.survivingStat }}</span>
              </div>
              <div
                v-for="entry in sp.catalogEntries"
                :key="entry.name"
                class="cid-entry"
                :class="{ clickable: Boolean(entry.glbUrl) }"
                @click="jumpToMonumentByGlb(entry.glbUrl)"
              >
                <div class="ce-top">
                  <strong>{{ entry.name }}</strong>
                  <span v-if="entry.glbUrl" class="ce-3d-tag">三维升殿 ↗</span>
                  <span v-else class="ce-year">{{ entry.yearLabel }}</span>
                </div>
                <p>{{ entry.location }} · {{ entry.highlight }}</p>
              </div>
            </div>
          </template>

          <template v-else>
            <div v-for="cl in PROVINCE_TIMBER_CLUSTERS" :key="cl.province" class="cid-group">
              <div class="cid-group-title">
                <strong>{{ cl.province }}</strong>
                <span>{{ cl.badge }}</span>
              </div>
              <p class="cid-share-note">{{ cl.shareNote }}</p>
              <div v-for="row in cl.erasSummary" :key="row.era" class="cid-prov-row">
                <span class="cpr-era">{{ row.era }}</span>
                <span class="cpr-blds">{{ row.buildings }}</span>
              </div>
            </div>
          </template>

          <div class="cid-refs">
            <span>权威文献出处</span>
            <ul>
              <li v-for="r in AUTHORITATIVE_REFERENCES" :key="r">{{ r }}</li>
            </ul>
          </div>
        </div>
      </aside>
    </transition>

    <!-- ══ 细部匠心独立三维观摩匣（点击任何细节或 3D 热点，单独看建模与讲义！） ══ -->
    <transition name="fade-inspector">
      <DetailSpecimenInspector
        v-if="activeInspectionSpec && inspectingDetailIdx !== null"
        :spec="activeInspectionSpec"
        :parent-title="MONUMENT_SHORT_NAMES[currentMonument.monumentCode] || currentMonument.monumentName"
        :detail-index="inspectingDetailIdx"
        :detail-total="currentDetailSpecs.length"
        @close="closeInspector"
        @step-detail="stepInspectDetail"
        @ask-mentor="askMentorAboutDetail"
        @open-deconstruct="openDeconstruct"
      />
    </transition>
  </main>
</template>

<style scoped>
.chronicle-hall {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
  padding-top: var(--header-height);
  background: #140e0b;
  color: #f4ecdc;
  display: flex;
  flex-direction: column;
}

/* ── 顶部极净无框一字眉栏 ── */
.chronicle-top-strip {
  position: relative;
  z-index: 25;
  height: 46px;
  padding: 0 36px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  background: linear-gradient(180deg, rgba(16, 11, 9, 0.92) 0%, rgba(16, 11, 9, 0.45) 100%);
  border-bottom: 1px solid rgba(214, 178, 106, 0.2);
  flex-shrink: 0;
}

.mode-tabs {
  display: flex;
  align-items: stretch;
  height: 100%;
  gap: 26px;
}

.mode-tab {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  background: transparent;
  border: none;
  padding: 0 2px;
  color: #a99880;
  font-family: var(--font-serif);
  font-size: 13px;
  letter-spacing: 0.08em;
  cursor: pointer;
  transition: color 0.2s ease;
  white-space: nowrap;
}
.mode-tab:hover {
  color: #f2e4ca;
}
.mode-tab.active {
  color: #f6dfaa;
  font-weight: 700;
}
.mode-tab.active::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 2px;
  background: linear-gradient(90deg, #b83730, #f0d59c);
}

.top-right-tools {
  display: flex;
  align-items: center;
  gap: 12px;
}

.light-switches {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding-right: 6px;
}

.txt-tool {
  background: transparent;
  border: none;
  color: #9e8d76;
  font-family: var(--font-serif);
  font-size: 12px;
  cursor: pointer;
  transition: color 0.18s ease;
  white-space: nowrap;
}
.txt-tool:hover {
  color: #f2e2c2;
}
.txt-tool.active {
  color: #f3d79a;
  font-weight: 700;
}

.tool-sep {
  display: inline-block;
  width: 1px;
  height: 11px;
  background: rgba(214, 178, 106, 0.28);
}

.hairline-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.3);
  background: rgba(20, 14, 11, 0.56);
  color: #e6d4b5;
  font-family: var(--font-serif);
  font-size: 11.8px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s ease;
}
.hairline-btn:hover {
  border-color: #f0d59c;
  color: #fff8eb;
}
.hairline-btn.active {
  background: linear-gradient(180deg, #96241f 0%, #641512 100%);
  border-color: #f5dca4;
  color: #fff8eb;
}
.hairline-btn.canon-btn {
  border-color: rgba(184, 55, 48, 0.52);
  color: #f4d8a2;
}

/* ── 全幅三维殿宇剧场 + 左侧暗角 ── */
.stage-fullbleed {
  position: absolute;
  inset: 0;
  z-index: 1;
}

.stage-chiaroscuro {
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
  background:
    linear-gradient(
      90deg,
      rgba(15, 10, 8, 0.94) 0%,
      rgba(17, 12, 9, 0.8) 25%,
      rgba(17, 12, 9, 0.16) 44%,
      transparent 64%
    ),
    linear-gradient(180deg, rgba(14, 9, 7, 0.45) 0%, transparent 18%, transparent 74%, rgba(13, 9, 7, 0.94) 100%);
}

/* ── 左侧无框《营造考工笺》 ── */
.editorial-margin {
  position: relative;
  z-index: 12;
  margin-top: auto;
  margin-bottom: auto;
  padding: 0 0 18px 36px;
  max-width: 410px;
  display: flex;
  flex-direction: column;
  gap: 11px;
  pointer-events: auto;
}

.ed-eyebrow {
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: var(--font-serif);
  font-size: 11.8px;
  color: #d6ba84;
}
.ed-dot {
  opacity: 0.5;
}
.ed-loc {
  color: #a99880;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ed-title {
  font-family: var(--font-serif);
  font-size: clamp(25px, 2.35vw, 33px);
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: 0.08em;
  background: linear-gradient(180deg, #fff9ec 0%, #edd8b1 68%, #cfa55b 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 8px 22px rgba(0, 0, 0, 0.65));
}

.ed-tagline {
  font-size: 12.6px;
  line-height: 1.72;
  color: #cbbba4;
  border-left: 2px solid #b83730;
  padding-left: 11px;
}

/* 无框三项法式指标 */
.ed-metrics-strip {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 6px 0;
}

.em-cell {
  position: relative;
  padding-right: 20px;
}
.em-cell:not(:last-child)::after {
  content: '';
  position: absolute;
  right: 0;
  top: 4px;
  bottom: 4px;
  width: 1px;
  background: linear-gradient(180deg, transparent, rgba(214, 178, 106, 0.36), transparent);
}
.em-cell strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.05;
  color: #f3d79b;
}
.em-cell strong small {
  font-size: 11.5px;
  margin-left: 2px;
  color: #c5a86d;
}
.em-cell span {
  display: block;
  margin-top: 2px;
  font-size: 10.8px;
  color: #9e8d76;
}

/* 细部匠心索引列表 */
.detail-index-block {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.di-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: var(--font-serif);
  font-size: 11.2px;
  letter-spacing: 0.12em;
  color: #dfc084;
}
.di-count {
  color: #9b8a72;
  letter-spacing: 0.04em;
}

.di-list {
  display: flex;
  flex-direction: column;
  border-top: 1px solid rgba(214, 178, 106, 0.28);
}

.di-row {
  display: grid;
  grid-template-columns: 24px 1fr auto;
  align-items: center;
  gap: 10px;
  padding: 7px 6px 7px 2px;
  background: transparent;
  border: none;
  border-bottom: 1px solid rgba(214, 178, 106, 0.14);
  text-align: left;
  cursor: pointer;
  transition: all 0.22s var(--ease-ink);
}
.di-row:hover,
.di-row.active {
  background: linear-gradient(90deg, rgba(152, 38, 33, 0.26) 0%, transparent 100%);
  padding-left: 8px;
}

.di-num {
  font-family: var(--font-serif);
  font-size: 11.5px;
  font-weight: 700;
  color: #d4b26f;
}

.di-text {
  min-width: 0;
}
.di-text strong {
  display: block;
  font-family: var(--font-serif);
  font-size: 12.6px;
  color: #f3e7d1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.di-text span {
  display: block;
  font-size: 10.6px;
  color: #9e8d76;
  margin-top: 1px;
}
.di-row:hover .di-text span,
.di-row.active .di-text span {
  color: #d6c2a1;
}

.di-cue {
  font-family: var(--font-serif);
  font-size: 11px;
  color: rgba(230, 203, 142, 0.56);
  white-space: nowrap;
  transition: all 0.2s ease;
}
.di-row:hover .di-cue,
.di-row.active .di-cue {
  color: #ffe3a8;
  transform: translateX(2px);
}

.ed-links {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-top: 2px;
}

.ed-link-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 13px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.36);
  background: rgba(22, 16, 12, 0.72);
  color: #ecd6aa;
  font-family: var(--font-serif);
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.ed-link-btn:hover {
  border-color: #ffe2a6;
  color: #fff8eb;
}
.ed-link-btn.primary {
  background: linear-gradient(180deg, #982621 0%, #681613 100%);
  border-color: rgba(242, 215, 158, 0.55);
  color: #fff6e6;
}
.ed-link-btn.primary:hover {
  box-shadow: 0 6px 20px rgba(152, 38, 33, 0.45);
}

/* ── 底部两层无框编年长轴 ── */
.chronicle-bottom-rail {
  position: relative;
  z-index: 15;
  margin-top: auto;
  padding: 0 36px 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sub-monuments-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.sub-monuments-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.sub-mon-btn {
  display: inline-flex;
  align-items: baseline;
  gap: 6px;
  padding: 5px 11px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.24);
  background: rgba(20, 14, 11, 0.78);
  color: #bfb09a;
  cursor: pointer;
  transition: all 0.18s ease;
}
.sub-mon-btn:hover {
  border-color: #e6cb8e;
  color: #faf0de;
}
.sub-mon-btn.active {
  background: linear-gradient(135deg, #8b221d 0%, #561411 100%);
  border-color: #f0d59c;
  color: #fff7e8;
}
.smb-type {
  font-size: 10px;
  color: #d6b67a;
}
.sub-mon-btn strong {
  font-family: var(--font-serif);
  font-size: 12.2px;
}

.stepper-minimal {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.sm-arrow {
  width: 24px;
  height: 24px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.3);
  background: rgba(20, 14, 11, 0.72);
  color: #e6cb8e;
  font-size: 10px;
  cursor: pointer;
}
.sm-arrow:hover {
  background: #8b221d;
  border-color: #ffe3aa;
  color: #fff8eb;
}
.sm-num {
  font-family: var(--font-serif);
  font-size: 11.8px;
  color: #d8c6a6;
  min-width: 44px;
  text-align: center;
}

.eight-dynasty-axis {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  border-top: 1px solid rgba(214, 178, 106, 0.3);
  background: rgba(16, 11, 9, 0.76);
  backdrop-filter: blur(12px);
}

.dyn-cell {
  position: relative;
  padding: 9px 12px 8px;
  background: transparent;
  border: none;
  text-align: left;
  cursor: pointer;
  transition: background-color 0.22s ease;
}
.dyn-cell:not(:last-child) {
  border-right: 1px solid rgba(214, 178, 106, 0.14);
}
.dyn-cell:hover,
.dyn-cell.active {
  background: linear-gradient(180deg, rgba(152, 38, 33, 0.22) 0%, transparent 100%);
}

.dyn-brush {
  position: absolute;
  top: -1px;
  left: 0;
  height: 2.5px;
  width: 0%;
  background: linear-gradient(90deg, #b83730, #f2d79c);
  transition: width 0.35s var(--ease-ink);
}
.dyn-cell.active .dyn-brush,
.dyn-cell:hover .dyn-brush {
  width: 100%;
}

.dyn-top {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 4px;
}
.dyn-top strong {
  font-family: var(--font-serif);
  font-size: 14px;
  color: #d9cbb3;
  letter-spacing: 0.08em;
}
.dyn-cell.active .dyn-top strong {
  color: #f8e2b2;
}
.dyn-cnt {
  font-size: 10px;
  color: #9e8d76;
}
.dyn-cell.active .dyn-cnt {
  color: #e6c688;
}
.dyn-span {
  display: block;
  margin-top: 2px;
  font-size: 10px;
  color: #847562;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ── 大木横剖 & 山河舆图全幅容器 ── */
.section-stage-host,
.atlas-stage-host {
  position: relative;
  z-index: 10;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}
.atlas-stage-host {
  overflow-y: auto;
}

/* ── 宋元原构 28 筑权威双索引侧滑抽屉 ── */
.canon-index-drawer {
  position: fixed;
  top: calc(var(--header-height) + 46px);
  right: 0;
  bottom: 0;
  width: min(460px, 92vw);
  z-index: 48;
  background: rgba(18, 13, 10, 0.96);
  border-left: 1px solid rgba(214, 178, 106, 0.32);
  backdrop-filter: blur(20px);
  display: flex;
  flex-direction: column;
  padding: 20px 24px;
}

.cid-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(214, 178, 106, 0.22);
}
.cid-kicker {
  font-family: var(--font-serif);
  font-size: 11px;
  letter-spacing: 0.14em;
  color: #dfc084;
}
.cid-head h3 {
  font-family: var(--font-serif);
  font-size: 17px;
  color: #faf0df;
  margin-top: 3px;
}
.cid-close {
  width: 28px;
  height: 28px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.34);
  background: transparent;
  color: #ebd3a3;
  cursor: pointer;
}

.cid-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin: 12px 0;
}
.cid-tabs button {
  padding: 7px 8px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.24);
  background: rgba(28, 20, 16, 0.72);
  color: #bfb09a;
  font-family: var(--font-serif);
  font-size: 11.8px;
  cursor: pointer;
}
.cid-tabs button.active {
  background: linear-gradient(135deg, #8b221d 0%, #561411 100%);
  border-color: #f0d59c;
  color: #fff6e6;
  font-weight: 700;
}

.cid-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding-right: 4px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.cid-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.cid-group-title {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding-bottom: 5px;
  border-bottom: 1px solid rgba(214, 178, 106, 0.24);
}
.cid-group-title strong {
  font-family: var(--font-serif);
  font-size: 13.5px;
  color: #f4d99e;
}
.cid-group-title span {
  font-size: 10.8px;
  color: #a6957e;
}

.cid-entry {
  padding: 7px 8px;
  border-bottom: 1px solid rgba(214, 178, 106, 0.1);
  transition: background-color 0.18s ease;
}
.cid-entry.clickable {
  cursor: pointer;
}
.cid-entry.clickable:hover {
  background: rgba(152, 38, 33, 0.22);
}
.ce-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.ce-top strong {
  font-family: var(--font-serif);
  font-size: 12.6px;
  color: #f4ead6;
}
.ce-3d-tag {
  font-family: var(--font-serif);
  font-size: 10.5px;
  color: #f4d89b;
  border: 1px solid rgba(230, 203, 142, 0.45);
  padding: 1px 6px;
  border-radius: 2px;
  flex-shrink: 0;
}
.ce-year {
  font-size: 10.8px;
  color: #9e8d76;
  flex-shrink: 0;
}
.cid-entry p {
  font-size: 11.4px;
  line-height: 1.54;
  color: #b5a58d;
  margin-top: 2px;
}

.cid-share-note {
  font-size: 11.6px;
  color: #d8c29a;
  line-height: 1.5;
}
.cid-prov-row {
  display: grid;
  grid-template-columns: 78px 1fr;
  gap: 8px;
  padding: 5px 0;
  border-bottom: 1px solid rgba(214, 178, 106, 0.1);
  font-size: 11.5px;
}
.cpr-era {
  font-family: var(--font-serif);
  color: #e6c688;
}
.cpr-blds {
  color: #c5b69f;
  line-height: 1.5;
}

.cid-refs {
  padding-top: 10px;
  border-top: 1px solid rgba(214, 178, 106, 0.2);
}
.cid-refs span {
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: #dfc084;
}
.cid-refs ul {
  margin: 6px 0 0;
  padding-left: 16px;
  font-size: 11px;
  line-height: 1.66;
  color: #9f8f78;
}

.drawer-slide-enter-active,
.drawer-slide-leave-active {
  transition: transform 0.28s var(--ease-ink), opacity 0.24s ease;
}
.drawer-slide-enter-from,
.drawer-slide-leave-to {
  transform: translateX(36px);
  opacity: 0;
}

.fade-inspector-enter-active,
.fade-inspector-leave-active {
  transition: opacity 0.26s ease;
}
.fade-inspector-enter-from,
.fade-inspector-leave-to {
  opacity: 0;
}

@media (max-width: 1180px) {
  .chronicle-top-strip {
    padding: 0 18px;
  }
  .editorial-margin {
    padding-left: 18px;
    max-width: 340px;
  }
  .chronicle-bottom-rail {
    padding: 0 18px 12px;
  }
  .eight-dynasty-axis {
    grid-template-columns: repeat(4, 1fr);
  }
}
</style>
