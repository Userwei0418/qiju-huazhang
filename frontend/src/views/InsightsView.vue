<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import type { InsightsDashboardDto } from '@/types/api'
import { apiClient } from '@/api/client'
import { MOCK_INSIGHTS_DASHBOARD } from '@/data/mockData'
import {
  ERA_TECTONICS_FALLBACK,
  VERNACULAR_REGIONS_FALLBACK,
} from '@/constants/orientalTheme'
import { useThemeStore } from '@/stores/useThemeStore'
import ClassicalOrnament from '@/components/common/ClassicalOrnament.vue'

const themeStore = useThemeStore()

const dashboard = ref<InsightsDashboardDto>({
  ...MOCK_INSIGHTS_DASHBOARD,
  eraTectonics: ERA_TECTONICS_FALLBACK,
  vernacularRegions: VERNACULAR_REGIONS_FALLBACK,
})

const parallelChartEl = ref<HTMLElement | null>(null)
const radarChartEl = ref<HTMLElement | null>(null)
const schoolChartEl = ref<HTMLElement | null>(null)
const paletteChartEl = ref<HTMLElement | null>(null)
const topArtifactChartEl = ref<HTMLElement | null>(null)
const kgChartEl = ref<HTMLElement | null>(null)

const charts: echarts.ECharts[] = []
let resizeObserver: ResizeObserver | null = null

function initAllCharts(data: InsightsDashboardDto) {
  charts.forEach((c) => c.dispose())
  charts.length = 0

  const isLight = themeStore.mode === 'light'
  const cInk = isLight ? '#231A14' : '#EEE5D4'
  const cSub = isLight ? '#5C4B3B' : '#CFC2AB'
  const cMuted = isLight ? '#756453' : '#A1927D'
  const cGold = isLight ? '#7A5215' : '#E6CB8E'
  const cBrassLine = isLight ? 'rgba(138, 97, 30, 0.42)' : 'rgba(197, 155, 77, 0.42)'
  const cSplitLine = isLight ? 'rgba(120, 82, 24, 0.14)' : 'rgba(230, 203, 142, 0.08)'
  const cTipBg = isLight ? 'rgba(250, 245, 235, 0.98)' : 'rgba(28, 21, 17, 0.96)'
  const cTipBorder = isLight ? '#8A611E' : '#C59B4D'
  const cPieStroke = isLight ? '#F4ECDC' : '#1A1410'
  const cJiangxi = isLight ? '#9E231D' : '#FF6B57'
  const cCeladon = isLight ? '#35685E' : '#8FAEA8'

  const regions =
    data.vernacularRegions && data.vernacularRegions.length > 0
      ? data.vernacularRegions
      : VERNACULAR_REGIONS_FALLBACK

  const tectonics =
    data.eraTectonics && data.eraTectonics.length > 0 ? data.eraTectonics : ERA_TECTONICS_FALLBACK

  // 1. Nine-Region Geo-Climate -> Architectural Tectonic 6-Axis Parallel Coordinates
  if (parallelChartEl.value) {
    const cp = echarts.init(parallelChartEl.value)
    charts.push(cp)
    cp.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        backgroundColor: cTipBg,
        borderColor: cTipBorder,
        textStyle: { color: cInk, fontSize: 12 },
      },
      legend: {
        top: 2,
        textStyle: { color: cSub, fontSize: 11.5, fontWeight: 600 },
        data: ['江西江右营造双绝（赣派天井 / 赣南围屋）', '九州其他七大传统民居谱系'],
      },
      parallelAxis: [
        { dim: 0, name: '北纬 (°N)', min: 20, max: 42 },
        { dim: 1, name: '年降水 (mm)', min: 350, max: 1950 },
        { dim: 2, name: '院落高宽 D/H', min: 0.2, max: 3.2 },
        { dim: 3, name: '屋面坡度 (°)', min: 20, max: 34 },
        { dim: 4, name: '外墙厚度 (cm)', min: 10, max: 190 },
        { dim: 5, name: '热惰性 D', min: 1.0, max: 9.0 },
      ],
      parallel: {
        left: '6%',
        right: '8%',
        top: 50,
        bottom: 24,
        parallelAxisDefault: {
          type: 'value',
          nameLocation: 'end',
          nameGap: 10,
          nameTextStyle: { color: cGold, fontSize: 11, fontWeight: 700 },
          axisLine: { lineStyle: { color: cBrassLine } },
          axisTick: { lineStyle: { color: cBrassLine } },
          axisLabel: { color: cMuted, fontSize: 10 },
          splitLine: { show: false },
        },
      },
      series: [
        {
          name: '九州其他七大传统民居谱系',
          type: 'parallel',
          smooth: true,
          lineStyle: {
            width: 2,
            opacity: isLight ? 0.68 : 0.54,
            color: cCeladon,
          },
          emphasis: {
            lineStyle: { width: 4, opacity: 1, color: cGold },
          },
          data: regions
            .filter((r) => !r.isJiangxiFeatured)
            .map((r) => ({
              name: r.name,
              value: [
                r.latitude,
                r.annualRainfallMm,
                r.courtyardDhRatio,
                r.roofSlopeDeg,
                r.wallThicknessCm,
                r.thermalInertiaIndex,
              ],
            })),
        },
        {
          name: '江西江右营造双绝（赣派天井 / 赣南围屋）',
          type: 'parallel',
          smooth: true,
          lineStyle: {
            width: 4,
            opacity: 0.96,
            color: cJiangxi,
            shadowBlur: 10,
            shadowColor: isLight ? 'rgba(158,35,29,0.32)' : 'rgba(255,107,87,0.55)',
          },
          data: regions
            .filter((r) => r.isJiangxiFeatured)
            .map((r) => ({
              name: `◆ ${r.name}`,
              value: [
                r.latitude,
                r.annualRainfallMm,
                r.courtyardDhRatio,
                r.roofSlopeDeg,
                r.wallThicknessCm,
                r.thermalInertiaIndex,
              ],
            })),
        },
      ],
    })
  }

  // 2. Five-Dynasty Timber Tectonic Evolution 5-Axis Radar Comparison
  if (radarChartEl.value) {
    const cr = echarts.init(radarChartEl.value)
    charts.push(cr)
    const paletteCols = isLight
      ? ['#8A5A2B', '#A62620', '#2E6B60', '#7D5812', '#526A36']
      : ['#C28E5C', '#FF6B57', '#8FAEA8', '#E2BE78', '#9BA376']
    cr.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        backgroundColor: cTipBg,
        borderColor: cTipBorder,
        textStyle: { color: cInk, fontSize: 11.5 },
      },
      legend: {
        bottom: 0,
        textStyle: { color: cSub, fontSize: 11, fontWeight: 600 },
        data: tectonics.map((t) => t.eraName.split('·')[0].trim()),
      },
      radar: {
        center: ['50%', '45%'],
        radius: '62%',
        indicator: [
          { name: '斗拱/柱高比 (%)', max: 55 },
          { name: '出檐悬挑 (m)', max: 4.2 },
          { name: '屋面举高陡度 (%)', max: 42 },
          { name: '外柱侧脚 (‰)', max: 12 },
          { name: '起居视高 (m)', max: 1.3 },
        ],
        axisName: { color: cGold, fontSize: 11, fontWeight: 700 },
        splitArea: {
          areaStyle: {
            color: isLight
              ? ['rgba(138,97,30,0.03)', 'rgba(138,97,30,0.075)']
              : ['rgba(212,174,106,0.03)', 'rgba(212,174,106,0.07)'],
          },
        },
        axisLine: { lineStyle: { color: cBrassLine } },
        splitLine: { lineStyle: { color: cBrassLine } },
      },
      series: [
        {
          type: 'radar',
          symbolSize: 5,
          data: tectonics.map((t, idx) => ({
            name: t.eraName.split('·')[0].trim(),
            value: [
              +(t.dougongHeightRatio * 100).toFixed(1),
              t.eaveOverhangM,
              +(t.roofPitchRatio * 100).toFixed(1),
              t.columnLeanPermille,
              t.eyeHeightM,
            ],
            lineStyle: { width: idx === 1 || idx === 2 ? 2.6 : 1.9, color: paletteCols[idx % 5] },
            itemStyle: { color: paletteCols[idx % 5] },
            areaStyle: { opacity: isLight ? 0.14 : 0.12, color: paletteCols[idx % 5] },
          })),
        },
      ],
    })
  }

  // 3. Regional Schools Star Scatter
  if (schoolChartEl.value) {
    const c1 = echarts.init(schoolChartEl.value)
    charts.push(c1)
    c1.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        backgroundColor: cTipBg,
        borderColor: cTipBorder,
        textStyle: { color: cInk, fontSize: 12 },
        formatter: (params: { data: { raw: InsightsDashboardDto['regionalSchools'][number] } }) => {
          const r = params.data.raw
          return `
            <div style="max-width:265px;white-space:normal">
              <strong style="color:${cGold}">${r.province === '江西' ? '◆ ' : ''}${r.schoolName}</strong><br/>
              <span style="color:${cCeladon}">${r.regionName}（${r.lng}°E, ${r.lat}°N）</span><br/>
              代表技艺：${r.representativeCraft}<br/>
              收录非遗/文物条目：<strong>${r.heritageCount}</strong> 项<br/>
              <span style="color:${cMuted};font-size:11px">${r.featureDesc}</span>
            </div>
          `
        },
      },
      grid: { left: 48, right: 28, top: 34, bottom: 38 },
      xAxis: {
        name: '东经 (°E)',
        nameLocation: 'middle',
        nameGap: 24,
        min: 110,
        max: 123,
        nameTextStyle: { color: cGold, fontWeight: 600 },
        axisLine: { lineStyle: { color: cBrassLine } },
        splitLine: { lineStyle: { color: cSplitLine, type: 'dashed' } },
        axisLabel: { color: cMuted },
      },
      yAxis: {
        name: '北纬 (°N)',
        min: 21,
        max: 42,
        nameTextStyle: { color: cGold, fontWeight: 600 },
        axisLine: { lineStyle: { color: cBrassLine } },
        splitLine: { lineStyle: { color: cSplitLine, type: 'dashed' } },
        axisLabel: { color: cMuted },
      },
      series: [
        {
          type: 'effectScatter',
          rippleEffect: { brushType: 'stroke', scale: 3.2 },
          symbolSize: (val: number[]) => Math.max(18, val[2] / 10),
          label: {
            show: true,
            position: 'top',
            color: cInk,
            fontSize: 11,
            fontWeight: 600,
            formatter: (p: { data: { name: string } }) => p.data.name,
          },
          data: data.regionalSchools.map((r) => {
            const isJx = r.province === '江西'
            return {
              name: (isJx ? '◆ ' : '') + r.schoolName.slice(0, 7),
              value: [r.lng, r.lat, r.heritageCount],
              raw: r,
              itemStyle: {
                color: isJx
                  ? cJiangxi
                  : new echarts.graphic.RadialGradient(0.4, 0.3, 1, [
                      { offset: 0, color: isLight ? '#C99846' : '#F6E2B5' },
                      { offset: 0.65, color: isLight ? '#8A611E' : '#D4AE6A' },
                      { offset: 1, color: cCeladon },
                    ]),
                shadowBlur: isJx ? 16 : 10,
                shadowColor: isJx
                  ? isLight
                    ? 'rgba(158,35,29,0.4)'
                    : 'rgba(255,107,87,0.75)'
                  : 'rgba(197,155,77,0.32)',
              },
            }
          }),
        },
      ],
    })
  }

  // 4. Traditional Chinese Palette Nightingale Rose Ring
  if (paletteChartEl.value) {
    const c2 = echarts.init(paletteChartEl.value)
    charts.push(c2)
    c2.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        backgroundColor: cTipBg,
        borderColor: cTipBorder,
        textStyle: { color: cInk },
        formatter: '{b}<br/>全站采用微缩岛：<strong>{c} 座</strong> ({d}%)',
      },
      legend: {
        bottom: 4,
        textStyle: { color: cSub, fontSize: 11, fontWeight: 600 },
      },
      series: [
        {
          name: '中国传统色谱',
          type: 'pie',
          radius: ['28%', '70%'],
          center: ['50%', '45%'],
          roseType: 'area',
          itemStyle: {
            borderRadius: 5,
            borderColor: cPieStroke,
            borderWidth: 2,
          },
          label: { color: cInk, fontSize: 11.5, fontWeight: 600 },
          data: data.paletteRanks.map((p) => ({
            name: p.name,
            value: p.count,
            itemStyle: { color: p.hex },
          })),
        },
      ],
    })
  }

  // 5. Top Popular Heritage Artifacts Horizontal Bar Chart
  if (topArtifactChartEl.value) {
    const c3 = echarts.init(topArtifactChartEl.value)
    charts.push(c3)
    const sorted = [...data.topArtifacts].reverse()
    c3.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        backgroundColor: cTipBg,
        borderColor: cTipBorder,
        textStyle: { color: cInk },
      },
      grid: { left: 155, right: 36, top: 14, bottom: 24 },
      xAxis: {
        type: 'value',
        splitLine: { lineStyle: { color: cSplitLine } },
        axisLabel: { color: cMuted },
      },
      yAxis: {
        type: 'category',
        data: sorted.map((a) => a.name.slice(0, 13)),
        axisLine: { lineStyle: { color: cBrassLine } },
        axisLabel: { color: cInk, fontSize: 11, fontWeight: 500 },
      },
      series: [
        {
          type: 'bar',
          barWidth: 13,
          data: sorted.map((a) => a.count),
          itemStyle: {
            borderRadius: [0, 4, 4, 0],
            color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: isLight ? '#3B6F64' : '#8FAEA8' },
              { offset: 1, color: isLight ? '#982621' : '#D4AE6A' },
            ]),
          },
          label: {
            show: true,
            position: 'right',
            color: cGold,
            fontSize: 11,
            fontWeight: 700,
          },
        },
      ],
    })
  }

  // 6. 2-Hop Ancient Classics Knowledge Graph Force Network
  if (kgChartEl.value) {
    const c4 = echarts.init(kgChartEl.value)
    charts.push(c4)
    const categories = ['古籍典籍', '传世器物', '榫卯工艺', '造景法则']
    const catColors: Record<string, string> = isLight
      ? {
          古籍典籍: '#8A611E',
          传世器物: '#35685E',
          榫卯工艺: '#9E231D',
          造景法则: '#566A36',
        }
      : {
          古籍典籍: '#D4AE6A',
          传世器物: '#8FAEA8',
          榫卯工艺: '#CF4338',
          造景法则: '#9BA376',
        }
    c4.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        backgroundColor: cTipBg,
        borderColor: cTipBorder,
        textStyle: { color: cInk },
      },
      legend: {
        top: 4,
        data: categories,
        textStyle: { color: cSub, fontSize: 11.5, fontWeight: 600 },
      },
      series: [
        {
          type: 'graph',
          layout: 'force',
          roam: true,
          draggable: true,
          emphasis: { focus: 'adjacency' },
          categories: categories.map((name) => ({
            name,
            itemStyle: { color: catColors[name] },
          })),
          force: {
            repulsion: 240,
            edgeLength: [64, 118],
            gravity: 0.13,
          },
          label: {
            show: true,
            position: 'right',
            color: cInk,
            fontSize: 11,
            fontWeight: 600,
          },
          edgeSymbol: ['none', 'arrow'],
          edgeSymbolSize: [4, 8],
          edgeLabel: {
            show: false,
          },
          lineStyle: {
            color: cBrassLine,
            width: 1.4,
            curveness: 0.16,
          },
          data: data.kgOverview.nodes.map((n) => ({
            id: n.id,
            name: n.name,
            category: categories.indexOf(n.type) >= 0 ? categories.indexOf(n.type) : 1,
            symbolSize: n.symbolSize || 28,
            itemStyle: {
              color: catColors[n.type] || cCeladon,
              borderColor: isLight ? '#F7EFE0' : '#FFF3DA',
              borderWidth: 1.2,
            },
          })),
          links: data.kgOverview.edges.map((e) => ({
            source: e.source,
            target: e.target,
            value: e.label,
          })),
        },
      ],
    })
  }
}

watch(
  () => themeStore.mode,
  () => {
    nextTick(() => initAllCharts(dashboard.value))
  },
)

onMounted(async () => {
  dashboard.value = await apiClient.getInsightsDashboard()
  await nextTick()
  initAllCharts(dashboard.value)

  resizeObserver = new ResizeObserver(() => {
    charts.forEach((c) => c.resize())
  })
  if (schoolChartEl.value?.parentElement) {
    resizeObserver.observe(document.body)
  }
})

onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  charts.forEach((c) => c.dispose())
})
</script>

<template>
  <main class="page-viewport insights-root">
    <!-- 额枋折线界格冠冕横眉（三段居中结构，彻底杜绝窄屏或绝对定位挤压标题） -->
    <header class="insights-crown">
      <div class="crown-title-row">
        <span class="lintel-wing left" aria-hidden="true"></span>
        <div class="crown-title-box">
          <ClassicalOrnament type="endless-knot" :size="20" class="crown-knot" />
          <span class="cinnabar-seal">器脉万象</span>
          <h1>华夏大木演进与江右风土营造数据总览</h1>
          <ClassicalOrnament type="endless-knot" :size="20" class="crown-knot" />
        </div>
        <span class="lintel-wing right" aria-hidden="true"></span>
      </div>
      <div class="crown-beam-wrap" aria-hidden="true">
        <ClassicalOrnament type="header-beam" />
      </div>
    </header>

    <!-- Top KPI Strip -->
    <section class="kpi-grid">
      <div class="kpi-card lacquer-card corner-ornament">
        <span class="brass-kicker">全站共创微缩雅居</span>
        <strong>{{ dashboard.totals.islands }} <small>座</small></strong>
      </div>
      <div class="kpi-card lacquer-card corner-ornament">
        <span class="brass-kicker">标准化三维古建与器物</span>
        <strong>{{ dashboard.totals.artifacts }} <small>件</small></strong>
      </div>
      <div class="kpi-card lacquer-card corner-ornament">
        <span class="brass-kicker">古籍与样式雷双层语料</span>
        <strong>{{ dashboard.totals.ragChunks }} <small>条</small></strong>
      </div>
      <div class="kpi-card lacquer-card corner-ornament">
        <span class="brass-kicker">营造×典籍知识图谱边</span>
        <strong>{{ dashboard.totals.kgEdges }} <small>条</small></strong>
      </div>
      <div class="kpi-card lacquer-card corner-ornament">
        <span class="brass-kicker">营造司南空间品鉴累计</span>
        <strong>{{ dashboard.totals.inspections }} <small>次</small></strong>
      </div>
    </section>

    <!-- 3x2 Six-Dimensional Architectural & Cultural Visualization Matrix -->
    <section class="charts-grid">
      <article class="chart-card lacquer-card corner-ornament">
        <div class="chart-head">
          <span class="brass-kicker">自然地理决定论 · 九大民居气候与构造六维耦合（朱砂高亮为江西双绝）</span>
          <h2>九州民居「纬度—降水—院落D/H—坡度—墙厚—热惰性」平行坐标图</h2>
        </div>
        <div ref="parallelChartEl" class="chart-canvas"></div>
      </article>

      <article class="chart-card lacquer-card corner-ornament">
        <div class="chart-head">
          <span class="brass-kicker">梁思成建筑史量化标尺 · 秦汉至当代大木演变</span>
          <h2>五朝大木结构「斗拱比—出檐—举高—侧脚—视高」五维雷达对比</h2>
        </div>
        <div ref="radarChartEl" class="chart-canvas"></div>
      </article>

      <article class="chart-card lacquer-card corner-ornament">
        <div class="chart-head">
          <span class="brass-kicker">经纬星罗 · 突出江西三大营造核心（抚州永修样式雷 / 赣南围屋 / 景德镇）</span>
          <h2>中国传统木作流派与江右古建非遗产区地理星图</h2>
        </div>
        <div ref="schoolChartEl" class="chart-canvas"></div>
      </article>

      <article class="chart-card lacquer-card corner-ornament">
        <div class="chart-head">
          <span class="brass-kicker">东方设色 · 雅居墙地面偏好</span>
          <h2>《中国传统色》南丁格尔玫瑰色谱环</h2>
        </div>
        <div ref="paletteChartEl" class="chart-canvas"></div>
      </article>

      <article class="chart-card lacquer-card corner-ornament">
        <div class="chart-head">
          <span class="brass-kicker">古器今用 · 青年居室与立体烫样高频标本</span>
          <h2>热门入室传世器物与古建烫样排行</h2>
        </div>
        <div ref="topArtifactChartEl" class="chart-canvas"></div>
      </article>

      <article class="chart-card lacquer-card corner-ornament">
        <div class="chart-head">
          <span class="brass-kicker">经义溯源 · 含《营造法式》《样式雷图档》《长物志》关联网络</span>
          <h2>古建法式与江右营造 2 跳知识图谱力导向网络</h2>
        </div>
        <div ref="kgChartEl" class="chart-canvas"></div>
      </article>
    </section>
  </main>
</template>

<style scoped>
.insights-root {
  padding-left: 20px;
  padding-right: 20px;
  padding-bottom: 28px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.insights-crown {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 4px 0 2px;
}
.crown-title-row {
  width: 100%;
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 18px;
}
.lintel-wing {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--brass-border-strong));
}
.lintel-wing.right {
  background: linear-gradient(90deg, var(--brass-border-strong), transparent);
}
.crown-title-box {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  white-space: nowrap;
}
.crown-knot {
  color: var(--cinnabar-bright);
  opacity: 0.85;
}
.crown-title-box h1 {
  font-size: 21px;
  letter-spacing: 0.1em;
  color: var(--xuan);
}
.crown-beam-wrap {
  width: 100%;
  max-width: 1120px;
  margin-top: -10px;
  color: var(--brass);
  pointer-events: none;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
}

.kpi-card {
  padding: 14px 16px;
  border-top: 3px solid var(--brass);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.kpi-card:nth-child(odd) {
  border-top-color: var(--cinnabar-bright);
}
.kpi-card strong {
  font-family: var(--font-serif);
  font-size: 28px;
  color: var(--brass-bright);
  line-height: 1;
}
.kpi-card strong small {
  font-size: 12px;
  color: var(--ink-muted);
  font-weight: 400;
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.chart-card {
  padding: 15px 18px;
  border-top: 3px solid var(--brass);
  display: flex;
  flex-direction: column;
}
.chart-card:nth-child(3n + 1) {
  border-top-color: var(--cinnabar-bright);
}
.chart-card:nth-child(3n + 3) {
  border-top-color: #365278;
}
.chart-head {
  margin-bottom: 8px;
}
.chart-head h2 {
  font-size: 15.5px;
  margin-top: 2px;
  color: var(--xuan);
}
.chart-canvas {
  width: 100%;
  height: 305px;
}

@media (max-width: 1060px) {
  .crown-title-box {
    white-space: normal;
    text-align: center;
  }
  .kpi-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .charts-grid {
    grid-template-columns: 1fr;
  }
}
</style>
