<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { apiClient } from '@/api/client'
import WholeBuildingStage, {
  type PhysicsOverlayMode,
  type StageLightMood,
} from '@/components/common/WholeBuildingStage.vue'
import DetailSpecimenInspector from '@/components/chronicle/DetailSpecimenInspector.vue'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import { ATLAS_LANDMARKS_FALLBACK } from '@/constants/monumentsAndAtlasData'
import {
  buildSpecimenInspectionByCode,
  type DetailInspectionSpec,
} from '@/constants/monumentDetailCatalog'
import { useMentorStore } from '@/stores/useMentorStore'
import type { AtlasLandmarkDto } from '@/types/api'

const props = withDefaults(
  defineProps<{
    embedded?: boolean
  }>(),
  {
    embedded: false,
  },
)

const router = useRouter()
const mentorStore = useMentorStore()

type AtlasMapScope = 'CHINA' | 'JIANGXI' | 'CANON'

const allLandmarks = ref<AtlasLandmarkDto[]>(ATLAS_LANDMARKS_FALLBACK)
const mapScope = ref<AtlasMapScope>('CHINA')
const selectedCode = ref<string>('cn_gan_central')
const xrayRoof = ref(false)
const autoRotate = ref(true)
const atlasMood = ref<StageLightMood>('DUSK')
const physicsOverlay = ref<PhysicsOverlayMode>('WIND')

const mapEl = ref<HTMLElement | null>(null)
const geoLoadError = ref<string>('')
const stageRef = ref<InstanceType<typeof WholeBuildingStage> | null>(null)
const inspectingSpec = ref<DetailInspectionSpec | null>(null)

let chart: echarts.ECharts | null = null
let resizeObs: ResizeObserver | null = null
const registeredMaps = new Set<string>()

// 宋元及以前早期原构地理星火（山西独占 70%+ 北方核心 vs 闽浙粤高阶南方孤点 vs 江西样式雷故里）
interface CanonSparkSite {
  code: string
  name: string
  province: string
  lng: number
  lat: number
  badge: string
  eraSpan: string
  glbUrl: string
  deconstructCode?: string
  painPoint: string
  solution: string
  culturalNote: string
}

const CANON_SPARK_SITES: CanonSparkSite[] = [
  {
    code: 'spark_shanxi_tang',
    name: '山西五台 · 佛光寺东大殿 & 南禅寺',
    province: '山西省',
    lng: 113.59,
    lat: 38.87,
    badge: '华北核心 · 独占唐构 100%',
    eraSpan: '唐 782 / 857 · 山西占早期原构 70%+',
    glbUrl: '/models/monument_tang_foguang.glb',
    deconstructCode: 'arch_tang_dougong',
    painPoint: '华北黄土高原冬寒风烈、大跨度木殿极易积雪压塌，且须在无寸铁条件下悬挑四米深檐。',
    solution: '以金厢斗底槽柱网承托七铺作双抄双下昂巨型杠杆，外柱侧脚 10‰ 向心咬合，历经千年地震屹立不倾。',
    culturalNote: '全国现存三座唐代木构尽在山西（南禅、广仁王、佛光），元代原构更占全国八成以上，堪称华夏木构圣地。',
  },
  {
    code: 'spark_shanxi_yingxian',
    name: '山西朔州 · 应县佛宫寺释迦木塔',
    province: '山西省',
    lng: 113.18,
    lat: 39.56,
    badge: '辽代巨构 · 67.31米纯木塔',
    eraSpan: '辽清宁二年（1056）',
    glbUrl: '/models/monument_song_yingxian_pagoda.glb',
    deconstructCode: 'arch_tang_dougong',
    painPoint: '塞北强震带频发七级以上烈震与大风荷载，高层纯木塔极易发生倾覆与层间剪切破坏。',
    solution: '独创「明五暗四」八角双环筒中筒结构，暗层遍施斜撑剪力环，汇聚 54 种柔性耗能斗拱。',
    culturalNote: '全塔无一铁钉，屹立九百七十年仍巍然挺立，与巴黎埃菲尔铁塔、比萨斜塔并称世界三大奇塔。',
  },
  {
    code: 'spark_hebei_moni',
    name: '河北正定 · 隆兴寺摩尼殿',
    province: '河北省',
    lng: 114.58,
    lat: 38.14,
    badge: '北宋官式 · 十字抱厦孤品',
    eraSpan: '北宋皇祐四年（1052）',
    glbUrl: '/models/monument_song_monidian.glb',
    deconstructCode: 'arch_pavilion_section',
    painPoint: '大型正方形佛殿四面平直易显呆板，且难以在保持礼佛轴线的同时丰富空间光影过渡。',
    solution: '四面正中各探出一座山花向前之龟头屋歇山抱厦，配青灰布瓦绿琉璃剪边，成就宋画天宫实物孤例。',
    culturalNote: '梁思成盛赞「唯宋画中曾见，实物仅此一殿」，与正定慈氏阁、转轮藏共筑河北北宋官式重镇。',
  },
  {
    code: 'spark_tianjin_dule',
    name: '天津蓟州 · 独乐寺观音阁',
    province: '天津市',
    lng: 117.4,
    lat: 40.04,
    badge: '八大辽构 · 叉柱造楼阁魁首',
    eraSpan: '辽统和二年（984）',
    glbUrl: '/models/monument_liao_dulesi.glb',
    deconstructCode: 'arch_tang_dougong',
    painPoint: '既须在阁内包容十六米巨型观音立像，又要让三层纯木阁楼经受燕山强震考验。',
    solution: '采用「明二暗三」叉柱造，上层檐柱直接骑叉于下层平坐斗拱端头逐层内收，阁心留六角通高天井。',
    culturalNote: '1932 年梁思成发表《蓟县独乐寺观音阁山门考》，拉开中国现代建筑史田野科学测绘序幕。',
  },
  {
    code: 'spark_shanxi_yongle',
    name: '山西芮城 · 永乐宫三清殿',
    province: '山西省',
    lng: 110.69,
    lat: 34.72,
    badge: '蒙元正典 · 孔雀蓝琉璃脊',
    eraSpan: '元中统三年（1262）',
    glbUrl: '/models/monument_yuan_yonglegong.glb',
    deconstructCode: 'arch_tang_dougong',
    painPoint: '道教宏大朝元壁画需大面积连贯无柱墙面与开阔殿堂空间，传统密柱排布难以满足。',
    solution: '推行元代「大额减柱造」与补间斜拱，屋顶通施晋南孔雀蓝绿釉琉璃正脊与三米巨型鸱吻。',
    culturalNote: '1959 年因三门峡水库蓄水实施整座原貌迁建，成就新中国文物保护史上最壮丽的建筑迁移奇迹。',
  },
  {
    code: 'spark_fujian_hualin',
    name: '福建福州 · 华林寺大殿',
    province: '福建省',
    lng: 119.3,
    lat: 26.1,
    badge: '南方孤点 · 江南最古木构',
    eraSpan: '五代吴越（964）',
    glbUrl: '/models/monument_wudai_hualin.glb',
    deconstructCode: 'arch_tang_dougong',
    painPoint: '东南沿海台风肆虐、高湿多蚁，北方常规叠架木构极易在强风掀拔与潮湿腐朽中损毁。',
    solution: '采用雄浑七铺作双杪双下昂插昂穿柱构造，配圆浑卷杀梭柱，极大增强整体抗风拔刚度。',
    culturalNote: '长江以南现存最早原构木殿，其穿柱铺作技艺东传日本奈良东大寺，演为享誉东亚的「大佛样」。',
  },
  {
    code: 'spark_jiangxi_lei',
    name: '江西永修 · 样式雷故里与赣鄱十一市',
    province: '江西省',
    lng: 115.81,
    lat: 29.02,
    badge: '江右匠魂 · 样式雷立体烫样',
    eraSpan: '宋明至清代八代世系',
    glbUrl: '/models/monument_song_tengwang.glb',
    deconstructCode: 'arch_ganpai_skywell',
    painPoint: '江南盆地夏酷暑逾 40℃、春梅雨连绵，同时皇家大工又须以精准三维立体模型推演殿宇与园林。',
    solution: '民间创赣派红石天井拔风烟囱与赣南九井围屋；宫廷出永修「样式雷」百一可揭顶立体烫样。',
    culturalNote: '「一家样式雷，半部古建史」——点击上方「江西十一地市」即可下钻全景检阅赣鄱 12 座营造地标。',
  },
]

const selectedSparkCode = ref<string>('spark_shanxi_tang')

const scopedLandmarks = computed<AtlasLandmarkDto[]>(() => {
  const scopeKey = mapScope.value === 'JIANGXI' ? 'JIANGXI' : 'CHINA'
  return allLandmarks.value
    .filter((item) => item.scope === scopeKey)
    .sort((a, b) => a.sortOrder - b.sortOrder)
})

const currentLandmark = computed<AtlasLandmarkDto>(() => {
  const found = scopedLandmarks.value.find((item) => item.landmarkCode === selectedCode.value)
  return found || scopedLandmarks.value[0] || ATLAS_LANDMARKS_FALLBACK[0]
})

const currentSpark = computed<CanonSparkSite>(
  () => CANON_SPARK_SITES.find((s) => s.code === selectedSparkCode.value) || CANON_SPARK_SITES[0],
)

const activeGlbUrl = computed(() =>
  mapScope.value === 'CANON' ? currentSpark.value.glbUrl : currentLandmark.value.glbUrl,
)

const activeAccentHex = computed(() =>
  mapScope.value === 'CANON' ? '#E6CB8E' : currentLandmark.value.accentHex,
)

const PROVINCE_WARM_TINTS: Record<string, string> = {
  江西省: 'rgba(176, 54, 44, 0.56)',
  山西省: 'rgba(212, 166, 86, 0.44)',
  河北省: 'rgba(194, 146, 78, 0.34)',
  北京市: 'rgba(168, 62, 48, 0.34)',
  天津市: 'rgba(194, 146, 78, 0.36)',
  陕西省: 'rgba(182, 134, 72, 0.28)',
  甘肃省: 'rgba(176, 126, 68, 0.28)',
  江苏省: 'rgba(128, 158, 148, 0.28)',
  浙江省: 'rgba(128, 158, 148, 0.26)',
  安徽省: 'rgba(196, 180, 152, 0.26)',
  福建省: 'rgba(186, 98, 64, 0.36)',
  广东省: 'rgba(112, 148, 132, 0.30)',
  四川省: 'rgba(124, 148, 114, 0.26)',
  云南省: 'rgba(132, 152, 158, 0.26)',
  西藏自治区: 'rgba(164, 66, 54, 0.28)',
}

const CANON_PROVINCE_TINTS: Record<string, string> = {
  山西省: 'rgba(192, 54, 42, 0.72)', // 70%+ core!
  河北省: 'rgba(212, 166, 86, 0.54)',
  天津市: 'rgba(212, 166, 86, 0.54)',
  辽宁省: 'rgba(190, 146, 76, 0.38)',
  福建省: 'rgba(126, 174, 158, 0.52)',
  浙江省: 'rgba(126, 174, 158, 0.48)',
  广东省: 'rgba(126, 174, 158, 0.48)',
  江西省: 'rgba(198, 92, 62, 0.54)',
}

const JIANGXI_CITY_TINTS: Record<string, string> = {
  南昌市: 'rgba(184, 56, 44, 0.54)',
  九江市: 'rgba(136, 166, 158, 0.46)',
  抚州市: 'rgba(196, 86, 64, 0.46)',
  赣州市: 'rgba(212, 170, 96, 0.48)',
  上饶市: 'rgba(198, 182, 154, 0.36)',
  景德镇市: 'rgba(176, 68, 48, 0.50)',
  吉安市: 'rgba(188, 86, 62, 0.42)',
  宜春市: 'rgba(186, 142, 78, 0.38)',
  萍乡市: 'rgba(124, 148, 156, 0.38)',
  新余市: 'rgba(136, 162, 154, 0.40)',
  鹰潭市: 'rgba(168, 58, 46, 0.44)',
}

async function ensureGeoMapLoaded(isJiangxi: boolean): Promise<string> {
  const mapName = isJiangxi ? 'qiju_jiangxi' : 'qiju_china'
  if (registeredMaps.has(mapName)) return mapName

  const url = isJiangxi ? '/geo/jiangxi.json' : '/geo/china.json'
  const resp = await fetch(url)
  if (!resp.ok) throw new Error(`HTTP ${resp.status} loading ${url}`)
  const geoJson = await resp.json()
  echarts.registerMap(mapName, geoJson)
  registeredMaps.add(mapName)
  return mapName
}

async function renderGeoChart() {
  if (!mapEl.value) return
  if (!chart) {
    chart = echarts.init(mapEl.value)
    chart.on('click', (params: Record<string, unknown>) => {
      const data = params.data as { landmarkCode?: string; sparkCode?: string } | undefined
      if (data?.sparkCode) {
        selectedSparkCode.value = data.sparkCode
        renderGeoChart()
        return
      }
      if (data?.landmarkCode) {
        selectLandmark(data.landmarkCode)
        return
      }
      const regionName = String(params.name || '')
      if (mapScope.value !== 'JIANGXI' && regionName === '江西省') {
        switchScope('JIANGXI')
        return
      }
      if (mapScope.value === 'CANON') {
        const spark = CANON_SPARK_SITES.find((s) => s.province === regionName)
        if (spark) {
          selectedSparkCode.value = spark.code
          renderGeoChart()
        }
        return
      }
      const matched = scopedLandmarks.value.find((l) => l.provinceOrCity === regionName)
      if (matched) selectLandmark(matched.landmarkCode)
    })
  }

  const isJx = mapScope.value === 'JIANGXI'
  let mapName = ''
  try {
    geoLoadError.value = ''
    mapName = await ensureGeoMapLoaded(isJx)
  } catch (err) {
    geoLoadError.value = '矢量舆图加载受阻，您仍可通过下方名录切换三维院落'
    console.warn('[RegionalAtlasView] GeoJSON load error:', err)
    return
  }

  const paletteMap =
    mapScope.value === 'JIANGXI'
      ? JIANGXI_CITY_TINTS
      : mapScope.value === 'CANON'
        ? CANON_PROVINCE_TINTS
        : PROVINCE_WARM_TINTS

  const activeRegion =
    mapScope.value === 'CANON' ? currentSpark.value.province : currentLandmark.value.provinceOrCity

  const regionStyles = Object.entries(paletteMap).map(([name, color]) => ({
    name,
    itemStyle: {
      areaColor: color,
      borderColor:
        name === activeRegion
          ? '#F6E2B2'
          : name === '江西省' || name === '山西省'
            ? 'rgba(232, 184, 108, 0.72)'
            : 'rgba(214, 178, 106, 0.3)',
      borderWidth: name === activeRegion ? 2 : 1,
    },
  }))

  const scatterPoints =
    mapScope.value === 'CANON'
      ? CANON_SPARK_SITES.map((sp) => {
          const isSel = sp.code === currentSpark.value.code
          return {
            name: sp.name.split(' · ')[0],
            sparkCode: sp.code,
            fullTitle: sp.name,
            climateZone: sp.badge,
            value: [sp.lng, sp.lat, isSel ? 20 : 14],
            itemStyle: {
              color: isSel ? '#FFE6A3' : '#DF8B57',
              shadowBlur: isSel ? 18 : 10,
              shadowColor: isSel ? '#FFE6A3' : '#C86D52',
            },
            label: {
              show: true,
              formatter: () => sp.name.split(' · ')[1]?.split(' ')[0] || sp.name.slice(0, 6),
              position: 'right',
              distance: 6,
              color: isSel ? '#FFF5D9' : '#E3D5BC',
              backgroundColor: 'rgba(20, 14, 11, 0.88)',
              borderColor: isSel ? '#E8C988' : 'rgba(214, 178, 106, 0.3)',
              borderWidth: 1,
              borderRadius: 2,
              padding: [2, 6],
              fontSize: isSel ? 11.5 : 10.5,
              fontWeight: isSel ? 'bold' : 'normal',
            },
          }
        })
      : scopedLandmarks.value.map((item) => {
          const isSelected = item.landmarkCode === currentLandmark.value.landmarkCode
          return {
            name: item.name.split(' · ')[0],
            landmarkCode: item.landmarkCode,
            fullTitle: item.name,
            climateZone: item.climateZone,
            value: [item.lng, item.lat, isSelected ? 20 : item.isJiangxi ? 16 : 13],
            itemStyle: {
              color: isSelected ? '#FFE6A3' : item.isJiangxi ? '#D95A46' : item.accentHex,
              shadowBlur: isSelected ? 18 : 8,
              shadowColor: isSelected ? '#FFE6A3' : item.accentHex,
            },
            label: {
              show: true,
              formatter: () =>
                isJx
                  ? `${item.provinceOrCity.replace('市', '')}·${item.name.split('·')[1]?.trim().slice(0, 4) || item.name.slice(0, 4)}`
                  : item.name.split(' · ')[0],
              position: item.landmarkCode === 'cn_gan_hakka' ? 'bottom' : 'right',
              distance: 5,
              color: isSelected ? '#FFF5D9' : item.isJiangxi ? '#F7C2B4' : '#DFD2BC',
              backgroundColor: 'rgba(20, 14, 11, 0.86)',
              borderColor: isSelected ? '#E8C988' : 'rgba(214, 178, 106, 0.26)',
              borderWidth: 1,
              borderRadius: 2,
              padding: [2, 6],
              fontSize: isSelected ? 11.5 : 10.5,
              fontWeight: isSelected ? 'bold' : 'normal',
            },
          }
        })

  chart.setOption(
    {
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(20, 14, 11, 0.96)',
        borderColor: 'rgba(214, 178, 106, 0.5)',
        textStyle: { color: '#F4ECDC', fontSize: 12 },
        formatter: (params: Record<string, unknown>) => {
          const d = params.data as { fullTitle?: string; climateZone?: string } | undefined
          if (d?.fullTitle) {
            return `<strong>${d.fullTitle}</strong><br/><span style="color:#E6CB8E">${d.climateZone || ''}</span>`
          }
          const name = String(params.name || '')
          if (!isJx && name === '江西省') {
            return `<strong>江西省 · 样式雷与赣鄱营造高地</strong><br/><span style="color:#E6CB8E">点击下钻江西省 11 地市舆图 →</span>`
          }
          return name
        },
      },
      geo: {
        map: mapName,
        roam: true,
        zoom: isJx ? 1.16 : 1.18,
        center: isJx ? [115.92, 27.62] : [106.5, 35.2],
        label: {
          show: isJx,
          color: 'rgba(241, 232, 214, 0.56)',
          fontSize: 10.5,
        },
        itemStyle: {
          areaColor: 'rgba(30, 22, 18, 0.92)',
          borderColor: 'rgba(214, 178, 106, 0.24)',
          borderWidth: 0.9,
        },
        emphasis: {
          label: { show: true, color: '#FFF6DC' },
          itemStyle: {
            areaColor: 'rgba(197, 155, 77, 0.3)',
            borderColor: '#F4DCAA',
          },
        },
        regions: regionStyles,
      },
      series: [
        {
          name: '舆图地标',
          type: 'effectScatter',
          coordinateSystem: 'geo',
          zlevel: 3,
          rippleEffect: { brushType: 'stroke', scale: 3.1 },
          symbolSize: (val: number[]) => val[2] || 14,
          data: scatterPoints,
        },
      ],
    },
    true,
  )
}

function selectLandmark(code: string) {
  selectedCode.value = code
  const item = allLandmarks.value.find((l) => l.landmarkCode === code)
  if (item) {
    if (item.physicsMode === 'SOLAR_COURTYARD' || item.physicsMode === 'THERMAL_VAULT') {
      physicsOverlay.value = 'SOLAR'
    } else if (item.physicsMode === 'WATER_PAVILION') {
      physicsOverlay.value = 'WATER'
    } else {
      physicsOverlay.value = 'WIND'
    }
  }
  renderGeoChart()
}

async function switchScope(nextScope: AtlasMapScope) {
  mapScope.value = nextScope
  if (nextScope === 'CHINA' || nextScope === 'JIANGXI') {
    const first = allLandmarks.value.find((l) => l.scope === nextScope)
    if (first) selectedCode.value = first.landmarkCode
  }
  await nextTick()
  renderGeoChart()
}

function togglePhysics(mode: PhysicsOverlayMode) {
  physicsOverlay.value = physicsOverlay.value === mode ? 'NONE' : mode
}

function openAtlasDetailInspector() {
  if (mapScope.value === 'CANON') {
    const sp = currentSpark.value
    const byCode = sp.deconstructCode
      ? buildSpecimenInspectionByCode(sp.deconstructCode, sp.name)
      : null
    inspectingSpec.value =
      byCode || {
        id: `atlas::${sp.code}`,
        mode: 'LAYER_EXTRACT',
        modeLabel: '原构木骨剥离独览',
        badge: sp.badge,
        title: sp.name,
        subtitle: sp.eraSpan,
        summary: sp.solution,
        glbUrl: sp.glbUrl,
        extractLayer: 'frame',
        extractLayerLabel: '大木柱梁与斗拱铺作层',
        mechanicsTitle: '自然风土与原构营造解法',
        mechanicsNote: `${sp.painPoint} ${sp.solution}`,
        treatiseQuote: `「${sp.culturalNote}」`,
        treatiseCite: `${sp.province} · 中国现存宋元原构木建筑双索引`,
        interiorEcho: '可点击下方按钮步入「格物解构」或「方寸筑屿」，将此地域营造智慧转译进当代居室。',
        deconstructCode: sp.deconstructCode,
      }
    return
  }

  const lm = currentLandmark.value
  const byCode = lm.deconstructCode
    ? buildSpecimenInspectionByCode(lm.deconstructCode, lm.name)
    : null
  inspectingSpec.value =
    byCode || {
      id: `atlas::${lm.landmarkCode}`,
      mode: 'LAYER_EXTRACT',
      modeLabel: '地域院落木骨剥离',
      badge: lm.schoolBadge,
      title: lm.name,
      subtitle: `${lm.climateZone} · ${lm.locationDetail}`,
      summary: lm.architecturalSolution,
      glbUrl: lm.glbUrl,
      extractLayer: 'frame',
      extractLayerLabel: '大木构架与院落骨架',
      mechanicsTitle: '气候痛点与整院营造解法',
      mechanicsNote: `${lm.painPoint} ${lm.architecturalSolution}`,
      treatiseQuote: `「${lm.culturalStory}」`,
      treatiseCite: `${lm.provinceOrCity} · 九州营境气候民居志`,
      interiorEcho: '可将此地域的采光、通风与花窗比例直接引入「方寸筑屿」实时推演二十四节气日影。',
      deconstructCode: lm.deconstructCode || undefined,
    }
}

function askMentorAboutActive() {
  const title = mapScope.value === 'CANON' ? currentSpark.value.name : currentLandmark.value.name
  const climate =
    mapScope.value === 'CANON' ? currentSpark.value.badge : currentLandmark.value.climateZone
  mentorStore.openDrawer('ask')
  mentorStore.runAsk(
    `请解读「${title}」（${climate}）是如何以整栋构架化解当地风土痛点，并可以怎样启发当代东方居室设计？`,
  )
}

onMounted(async () => {
  const list = await apiClient.getAtlasLandmarks('ALL')
  if (list.length > 0) allLandmarks.value = list
  await renderGeoChart()

  if (mapEl.value) {
    resizeObs = new ResizeObserver(() => chart?.resize())
    resizeObs.observe(mapEl.value)
  }
})

watch(
  () => [currentLandmark.value.landmarkCode, selectedSparkCode.value],
  () => {
    renderGeoChart()
  },
)

onBeforeUnmount(() => {
  resizeObs?.disconnect()
  chart?.dispose()
  chart = null
})
</script>

<template>
  <section class="atlas-hall" :class="{ embedded: props.embedded }">
    <div class="atlas-split">
      <!-- 左侧 39%：沉檀泥金古舆图长卷 -->
      <section class="map-pane">
        <div class="scope-tabs">
          <button
            type="button"
            class="st-btn"
            :class="{ active: mapScope === 'CHINA' }"
            @click="switchScope('CHINA')"
          >
            九州民居（15院）
          </button>
          <button
            type="button"
            class="st-btn"
            :class="{ active: mapScope === 'JIANGXI' }"
            @click="switchScope('JIANGXI')"
          >
            江西十一市（12标）
          </button>
          <button
            type="button"
            class="st-btn"
            :class="{ active: mapScope === 'CANON' }"
            @click="switchScope('CANON')"
          >
            宋元原构星火
          </button>
        </div>

        <p class="map-note">
          <template v-if="mapScope === 'CHINA'">
            覆盖全国七大气候区 15 座整栋民居 · <strong>点击「江西省」可直接下钻 11 设区市</strong>
          </template>
          <template v-else-if="mapScope === 'JIANGXI'">
            江西 11 市全域点亮（南昌/九江/景德镇/抚州/赣州等）
            <button type="button" class="inline-back" @click="switchScope('CHINA')">← 返回全国</button>
          </template>
          <template v-else>
            <strong>山西独占早期原构 70%+ 北方核心</strong> × 闽浙粤高阶孤点 × 江西样式雷故里
          </template>
        </p>

        <div v-if="geoLoadError" class="geo-err">{{ geoLoadError }}</div>
        <div ref="mapEl" class="geo-canvas"></div>

        <!-- 极净无框名录快选带 -->
        <div class="atlas-roster">
          <template v-if="mapScope === 'CANON'">
            <button
              v-for="sp in CANON_SPARK_SITES"
              :key="sp.code"
              type="button"
              class="roster-chip"
              :class="{ active: sp.code === currentSpark.code }"
              @click="selectedSparkCode = sp.code"
            >
              <span class="rc-prov">{{ sp.province.replace(/省|市/g, '') }}</span>
              <span class="rc-name">{{ sp.name.split(' · ')[1] || sp.name }}</span>
            </button>
          </template>
          <template v-else>
            <button
              v-for="lm in scopedLandmarks"
              :key="lm.landmarkCode"
              type="button"
              class="roster-chip"
              :class="{
                active: lm.landmarkCode === currentLandmark.landmarkCode,
                jx: lm.isJiangxi,
              }"
              @click="selectLandmark(lm.landmarkCode)"
            >
              <span class="rc-prov">{{ lm.provinceOrCity.replace(/省|市|壮族自治区/g, '') }}</span>
              <span class="rc-name">{{ lm.name.split(' · ')[1] || lm.name }}</span>
            </button>
          </template>
        </div>
      </section>

      <!-- 右侧 61%：全幅三维整栋院落剧场 + 无框三折风土志 -->
      <section class="compound-pane">
        <div class="compound-stage-wrap">
          <WholeBuildingStage
            ref="stageRef"
            :glb-url="activeGlbUrl"
            :accent-hex="activeAccentHex"
            :xray-roof="xrayRoof"
            :auto-rotate="autoRotate"
            :light-mood="atlasMood"
            :physics-overlay="mapScope === 'CANON' ? 'NONE' : physicsOverlay"
            :winter-solar-deg="currentLandmark.winterNoonSolarDeg"
            :summer-solar-deg="currentLandmark.summerNoonSolarDeg"
            :physics-mode="currentLandmark.physicsMode"
            :paused="Boolean(inspectingSpec)"
          />

          <!-- 左上无框标牌 -->
          <div class="compound-head-unboxed">
            <div class="chu-eyebrow">
              <span class="cinnabar-seal">
                {{ mapScope === 'CANON' ? currentSpark.badge : currentLandmark.schoolBadge }}
              </span>
              <span class="chu-meta">
                {{ mapScope === 'CANON' ? currentSpark.eraSpan : currentLandmark.climateZone }}
              </span>
            </div>
            <h2>{{ mapScope === 'CANON' ? currentSpark.name : currentLandmark.name }}</h2>
          </div>

          <!-- 底部极简物理场与独览控台 -->
          <div class="compound-dock">
            <button
              type="button"
              class="cd-btn"
              :class="{ active: xrayRoof }"
              @click="xrayRoof = !xrayRoof"
            >
              <OrientalIcon name="layers" :size="13" />
              <span>{{ xrayRoof ? '合拢四层' : '四层揭顶' }}</span>
            </button>

            <template v-if="mapScope !== 'CANON'">
              <button
                type="button"
                class="cd-btn"
                :class="{ active: physicsOverlay === 'SOLAR' }"
                @click="togglePhysics('SOLAR')"
              >
                <OrientalIcon name="sun" :size="13" />
                <span>冬夏太阳角</span>
              </button>
              <button
                type="button"
                class="cd-btn"
                :class="{ active: physicsOverlay === 'WIND' }"
                @click="togglePhysics('WIND')"
              >
                <OrientalIcon name="wind" :size="13" />
                <span>拔风穿堂风</span>
              </button>
              <button
                type="button"
                class="cd-btn"
                :class="{ active: physicsOverlay === 'WATER' }"
                @click="togglePhysics('WATER')"
              >
                <OrientalIcon name="water" :size="13" />
                <span>四水归堂</span>
              </button>
            </template>

            <button
              type="button"
              class="cd-btn"
              :class="{ active: atlasMood === 'NIGHT' }"
              @click="atlasMood = atlasMood === 'NIGHT' ? 'DUSK' : 'NIGHT'"
            >
              <OrientalIcon :name="atlasMood === 'NIGHT' ? 'dusk' : 'lantern'" :size="13" />
              <span>{{ atlasMood === 'NIGHT' ? '丹霞' : '夜阑' }}</span>
            </button>

            <button type="button" class="cd-btn highlight" @click="openAtlasDetailInspector">
              <OrientalIcon name="mortise" :size="13" />
              <span>独览细部建模 ↗</span>
            </button>
          </div>
        </div>

        <!-- 底部无框水墨三折风土志（取代红绿黄三色卡片！） -->
        <div class="atlas-monograph-bar">
          <div class="amb-three-cols">
            <article class="amb-col">
              <span class="amb-kicker">壹 · 风土之困</span>
              <p>{{ mapScope === 'CANON' ? currentSpark.painPoint : currentLandmark.painPoint }}</p>
            </article>
            <article class="amb-col">
              <span class="amb-kicker">贰 · 整院破局</span>
              <p>
                {{
                  mapScope === 'CANON'
                    ? currentSpark.solution
                    : currentLandmark.architecturalSolution
                }}
              </p>
            </article>
            <article class="amb-col">
              <span class="amb-kicker">叁 · 山河文脉</span>
              <p>
                {{ mapScope === 'CANON' ? currentSpark.culturalNote : currentLandmark.culturalStory }}
              </p>
            </article>
          </div>

          <div class="amb-foot">
            <div v-if="mapScope !== 'CANON'" class="amb-inline-metrics">
              <span v-for="m in currentLandmark.keyMetrics.slice(0, 3)" :key="m.label">
                {{ m.label }} <strong>{{ m.value }}</strong>
              </span>
              <span>
                冬/夏至正午太阳角
                <strong>
                  {{ currentLandmark.winterNoonSolarDeg.toFixed(1) }}° /
                  {{ currentLandmark.summerNoonSolarDeg.toFixed(1) }}°
                </strong>
              </span>
            </div>
            <div v-else class="amb-inline-metrics">
              <span><strong>北方核心：</strong>山西独占早期原构 70%+ · 元构 80%+</span>
              <span><strong>南方孤点：</strong>闽华林 · 浙保国 · 粤祖庙</span>
            </div>

            <div class="amb-actions">
              <button type="button" class="amb-btn" @click="router.push('/studio')">
                引入「方寸筑屿」→
              </button>
              <button type="button" class="amb-btn crimson" @click="askMentorAboutActive">
                请先生讲此院
              </button>
            </div>
          </div>
        </div>
      </section>
    </div>

    <!-- 细部独立建模与讲义观摩匣 -->
    <transition name="fade-inspector">
      <DetailSpecimenInspector
        v-if="inspectingSpec"
        :spec="inspectingSpec"
        :parent-title="mapScope === 'CANON' ? currentSpark.name : currentLandmark.name"
        @close="inspectingSpec = null"
        @ask-mentor="askMentorAboutActive"
        @open-deconstruct="(code: string) => router.push({ path: '/deconstruct', query: { code } })"
      />
    </transition>
  </section>
</template>

<style scoped>
.atlas-hall {
  width: 100%;
  height: 100%;
  min-height: calc(100vh - var(--header-height) - 46px);
  background: #140e0b;
  color: #f4ecdc;
}
.atlas-hall:not(.embedded) {
  padding-top: var(--header-height);
  min-height: 100vh;
}

.atlas-split {
  width: 100%;
  height: 100%;
  min-height: inherit;
  display: grid;
  grid-template-columns: 39% 1fr;
}

/* 左侧沉檀泥金古舆图 */
.map-pane {
  padding: 16px 22px 16px 36px;
  border-right: 1px solid rgba(214, 178, 106, 0.2);
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 0;
}

.scope-tabs {
  display: flex;
  gap: 18px;
  border-bottom: 1px solid rgba(214, 178, 106, 0.22);
}

.st-btn {
  position: relative;
  padding: 6px 2px 9px;
  background: transparent;
  border: none;
  font-family: var(--font-serif);
  font-size: 12.6px;
  color: #9e8d76;
  cursor: pointer;
  white-space: nowrap;
  transition: color 0.18s ease;
}
.st-btn:hover {
  color: #f2e4ca;
}
.st-btn.active {
  color: #f6dfaa;
  font-weight: 700;
}
.st-btn.active::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 2px;
  background: linear-gradient(90deg, #b83730, #f0d59c);
}

.map-note {
  font-size: 11.6px;
  color: #a99880;
  line-height: 1.5;
}
.map-note strong {
  color: #f2d79c;
  font-family: var(--font-serif);
}
.inline-back {
  margin-left: 8px;
  padding: 1px 7px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.36);
  background: transparent;
  color: #ebd098;
  font-family: var(--font-serif);
  font-size: 11px;
  cursor: pointer;
}

.geo-err {
  font-size: 11.5px;
  color: #f4b7ab;
}

.geo-canvas {
  flex: 1;
  min-height: 310px;
  width: 100%;
  background: radial-gradient(circle at 50% 48%, rgba(44, 30, 22, 0.45) 0%, rgba(18, 12, 10, 0.96) 100%);
  border-top: 1px solid rgba(214, 178, 106, 0.16);
  border-bottom: 1px solid rgba(214, 178, 106, 0.16);
}

.atlas-roster {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 5px;
  max-height: 138px;
  overflow-y: auto;
  padding-right: 2px;
}

.roster-chip {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 5px 7px;
  border-radius: 2px;
  background: rgba(24, 17, 13, 0.72);
  border: 1px solid rgba(214, 178, 106, 0.16);
  color: #bfb09a;
  font-size: 11px;
  cursor: pointer;
  text-align: left;
  overflow: hidden;
  transition: all 0.16s ease;
}
.roster-chip:hover {
  border-color: rgba(230, 203, 142, 0.48);
  color: #faf0de;
}
.roster-chip.active {
  background: linear-gradient(135deg, rgba(143, 36, 31, 0.72) 0%, rgba(86, 20, 17, 0.85) 100%);
  border-color: #f0d59c;
  color: #fff8eb;
}
.rc-prov {
  font-family: var(--font-serif);
  font-size: 10px;
  color: #dfb974;
  flex-shrink: 0;
}
.roster-chip.jx .rc-prov {
  color: #f7b8a8;
}
.rc-name {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 右侧全幅三维院落 + 无框三折风土志 */
.compound-pane {
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.compound-stage-wrap {
  position: relative;
  flex: 1;
  min-height: 360px;
  overflow: hidden;
}

.compound-head-unboxed {
  position: absolute;
  top: 18px;
  left: 26px;
  z-index: 10;
  pointer-events: none;
  max-width: 440px;
}
.chu-eyebrow {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}
.chu-meta {
  font-family: var(--font-serif);
  font-size: 11.5px;
  color: #dfc084;
  letter-spacing: 0.08em;
}
.compound-head-unboxed h2 {
  font-family: var(--font-serif);
  font-size: clamp(19px, 1.8vw, 25px);
  color: #faf0df;
  letter-spacing: 0.06em;
  text-shadow: 0 4px 18px rgba(0, 0, 0, 0.75);
}

.compound-dock {
  position: absolute;
  left: 50%;
  bottom: 14px;
  transform: translateX(-50%);
  z-index: 10;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  border-radius: 2px;
  background: rgba(18, 13, 10, 0.86);
  border: 1px solid rgba(214, 178, 106, 0.3);
  backdrop-filter: blur(12px);
}

.cd-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.24);
  background: transparent;
  color: #dfd1ba;
  font-family: var(--font-serif);
  font-size: 11.5px;
  white-space: nowrap;
  cursor: pointer;
  transition: all 0.18s ease;
}
.cd-btn:hover {
  border-color: #e6cb8e;
  color: #fff8eb;
}
.cd-btn.active {
  background: #c59b4d;
  border-color: #f4d89e;
  color: #181007;
  font-weight: 700;
}
.cd-btn.highlight {
  background: linear-gradient(180deg, #982621 0%, #681613 100%);
  border-color: rgba(242, 215, 158, 0.56);
  color: #fff6e6;
}

.atlas-monograph-bar {
  padding: 14px 28px 16px;
  border-top: 1px solid rgba(214, 178, 106, 0.24);
  background: linear-gradient(180deg, #17110e 0%, #130e0b 100%);
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.amb-three-cols {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0;
}
.amb-col {
  padding: 0 16px;
}
.amb-col:first-child {
  padding-left: 0;
}
.amb-col:not(:last-child) {
  border-right: 1px solid rgba(214, 178, 106, 0.16);
}
.amb-kicker {
  display: block;
  font-family: var(--font-serif);
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.12em;
  color: #e6c688;
  margin-bottom: 4px;
}
.amb-col p {
  font-size: 11.8px;
  line-height: 1.62;
  color: #c5b69f;
}

.amb-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 9px;
  border-top: 1px solid rgba(214, 178, 106, 0.14);
}

.amb-inline-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 11.2px;
  color: #9e8d76;
}
.amb-inline-metrics strong {
  color: #f0d59c;
  font-family: var(--font-serif);
  margin-left: 3px;
}

.amb-actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}
.amb-btn {
  padding: 5px 12px;
  border-radius: 2px;
  border: 1px solid rgba(214, 178, 106, 0.36);
  background: transparent;
  color: #ecd4a2;
  font-family: var(--font-serif);
  font-size: 11.6px;
  cursor: pointer;
}
.amb-btn:hover {
  border-color: #ffe3aa;
  color: #fff8eb;
}
.amb-btn.crimson {
  background: linear-gradient(180deg, #982621 0%, #681613 100%);
  border-color: rgba(240, 213, 156, 0.52);
  color: #fff6e6;
}

.fade-inspector-enter-active,
.fade-inspector-leave-active {
  transition: opacity 0.24s ease;
}
.fade-inspector-enter-from,
.fade-inspector-leave-to {
  opacity: 0;
}

@media (max-width: 1160px) {
  .atlas-split {
    grid-template-columns: 1fr;
  }
  .map-pane {
    padding: 14px 18px;
    border-right: none;
    border-bottom: 1px solid rgba(214, 178, 106, 0.2);
  }
  .amb-three-cols {
    grid-template-columns: 1fr;
    gap: 10px;
  }
  .amb-col {
    padding: 0;
    border-right: none !important;
  }
}
</style>
