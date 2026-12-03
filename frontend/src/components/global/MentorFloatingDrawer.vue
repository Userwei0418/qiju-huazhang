<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import { useMentorStore } from '@/stores/useMentorStore'
import { useStudioStore } from '@/stores/useStudioStore'
import type { KgGraphDto } from '@/types/api'

const route = useRoute()
const router = useRouter()
const mentorStore = useMentorStore()
const studioStore = useStudioStore()

const questionInput = ref('')
const kgChartEl = ref<HTMLElement | null>(null)
let kgChart: echarts.ECharts | null = null

const quickQuestions = [
  '什么是夹头榫与步步高赶枨？',
  '小户型次卧如何借《园冶》营造呼吸感？',
  '《长物志》对书案采光与屏风有何讲究？',
]

const activeKgGraph = computed<KgGraphDto | null>(() => {
  if (mentorStore.activeTab === 'inspect') {
    return mentorStore.inspectResult?.kgGraph || null
  }
  return mentorStore.askResult?.kgGraph || null
})

function renderMiniKg(graph: KgGraphDto | null) {
  if (!kgChartEl.value || !graph || !graph.nodes?.length) return
  if (!kgChart) {
    kgChart = echarts.init(kgChartEl.value)
  }
  const typeColor: Record<string, string> = {
    古籍典籍: '#C8A45C',
    传世器物: '#7DA89E',
    榫卯工艺: '#C5433B',
    造景法则: '#8F9B6E',
    当前空间: '#E8D5A3',
  }

  kgChart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      backgroundColor: 'rgba(24, 22, 20, 0.94)',
      borderColor: '#C8A45C',
      textStyle: { color: '#ECE7DE', fontSize: 12 },
    },
    series: [
      {
        type: 'graph',
        layout: 'force',
        roam: true,
        draggable: true,
        force: {
          repulsion: 185,
          edgeLength: [55, 92],
          gravity: 0.14,
        },
        label: {
          show: true,
          color: '#CAC2B4',
          fontSize: 11,
          position: 'right',
        },
        edgeSymbol: ['none', 'arrow'],
        edgeSymbolSize: [4, 7],
        edgeLabel: {
          show: true,
          fontSize: 9.5,
          color: '#9C958B',
          formatter: '{c}',
        },
        lineStyle: {
          color: 'rgba(200, 164, 92, 0.45)',
          width: 1.2,
          curveness: 0.14,
        },
        data: graph.nodes.map((n) => ({
          id: n.id,
          name: n.name,
          symbolSize: n.symbolSize || 26,
          itemStyle: {
            color: typeColor[n.type] || '#7DA89E',
            borderColor: '#F5EBCD',
            borderWidth: 1,
          },
        })),
        links: graph.edges.map((e) => ({
          source: e.source,
          target: e.target,
          value: e.label,
        })),
      },
    ],
  })
}

watch(
  () => [mentorStore.isOpen, mentorStore.activeTab, activeKgGraph.value] as const,
  async ([open, , graph]) => {
    if (!open) return
    if (mentorStore.activeTab === 'ask' && !mentorStore.askResult && !mentorStore.loading) {
      await mentorStore.runAsk('什么是夹头榫与步步高赶枨？', studioStore.scene)
    }
    if (mentorStore.activeTab === 'inspect' && !mentorStore.inspectResult && !mentorStore.loading) {
      await mentorStore.runInspection(studioStore.scene)
    }
    await nextTick()
    setTimeout(() => {
      kgChart?.resize()
      renderMiniKg(graph)
    }, 60)
  },
)

async function submitAsk(q?: string) {
  const target = (q ?? questionInput.value).trim()
  if (!target) return
  questionInput.value = target
  await mentorStore.runAsk(target, studioStore.scene)
}

async function triggerInspect() {
  await mentorStore.runInspection(
    studioStore.scene,
    questionInput.value.trim() || undefined,
  )
}

function handleApplyPatches() {
  if (!mentorStore.inspectResult?.patches) return
  studioStore.applyMentorPatches(mentorStore.inspectResult.patches)
  if (route.path !== '/studio') {
    router.push('/studio')
  }
}

onBeforeUnmount(() => {
  kgChart?.dispose()
  kgChart = null
})
</script>

<template>
  <transition name="drawer-slide">
    <aside v-if="mentorStore.isOpen" class="mentor-drawer lacquer-card corner-ornament">
      <div class="drawer-head">
        <div>
          <div class="head-badges">
            <span class="cinnabar-seal">营造司南</span>
            <span class="celadon-pill">
              {{
                (mentorStore.activeTab === 'inspect'
                  ? mentorStore.inspectResult?.providerMode
                  : mentorStore.askResult?.providerMode) || 'LOCAL_HYBRID_RAG'
              }}
            </span>
          </div>
          <h3>场景感知型古籍营造顾问</h3>
        </div>
        <button type="button" class="close-btn" @click="mentorStore.closeDrawer()">✕</button>
      </div>

      <div class="tab-bar">
        <button
          type="button"
          class="tab-btn"
          :class="{ active: mentorStore.activeTab === 'inspect' }"
          @click="mentorStore.activeTab = 'inspect'"
        >
          <OrientalIcon name="compass" :size="14" />
          <span>执罗盘品鉴此室</span>
        </button>
        <button
          type="button"
          class="tab-btn"
          :class="{ active: mentorStore.activeTab === 'ask' }"
          @click="mentorStore.activeTab = 'ask'"
        >
          <OrientalIcon name="scroll" :size="14" />
          <span>古籍经义问对</span>
        </button>
      </div>

      <div class="drawer-body">
        <div v-if="mentorStore.loading" class="loading-box">
          <div class="spinner-ring"></div>
          <p>正在检阅三维空间拓扑，并检索《营造法式》《园冶》《长物志》双层语料…</p>
        </div>

        <!-- TAB 1: SCENE INSPECTION -->
        <template v-else-if="mentorStore.activeTab === 'inspect'">
          <div class="inspect-top-bar">
            <button type="button" class="btn-brass" style="width: 100%" @click="triggerInspect">
              <OrientalIcon name="refresh" :size="14" />
              <span>重新扫描当前三维微缩岛并品鉴</span>
            </button>
          </div>

          <template v-if="mentorStore.inspectResult">
            <div class="score-banner">
              <div class="score-ring">
                <strong>{{ mentorStore.inspectResult.score }}</strong>
                <small>雅度评分</small>
              </div>
              <div class="score-summary">
                <div class="scene-pill">{{ mentorStore.inspectResult.sceneSummary }}</div>
                <p>{{ mentorStore.inspectResult.mentorCommentary }}</p>
              </div>
            </div>

            <div v-if="mentorStore.inspectResult.defects?.length" class="defect-section">
              <div class="section-label">◆ 空间动线与法度诊断</div>
              <div
                v-for="d in mentorStore.inspectResult.defects"
                :key="d.code"
                class="defect-card"
                :class="d.severity.toLowerCase()"
              >
                <strong>
                  {{ d.severity === 'WARN' ? '堪舆提醒' : '雅化建议' }} · {{ d.title }}
                </strong>
                <p>{{ d.detail }}</p>
              </div>
            </div>

            <div v-if="mentorStore.inspectResult.patches?.length" class="patch-box">
              <div class="section-label">◆ 先生空间调改方案（一键驱动三维器物移位）</div>
              <ul class="patch-list">
                <li v-for="(p, idx) in mentorStore.inspectResult.patches" :key="idx">
                  {{ p.label }}
                </li>
              </ul>
              <div class="patch-actions">
                <button type="button" class="btn-cinnabar" @click="handleApplyPatches">
                  <OrientalIcon name="check" :size="13" />
                  <span>{{ studioStore.mentorApplied ? '已采纳调改（点击再次校准）' : '采纳先生建议 · 驱动器物移位' }}</span>
                </button>
                <button
                  v-if="studioStore.mentorApplied && studioStore.preMentorSnapshot"
                  type="button"
                  class="btn-ghost"
                  @click="studioStore.revertMentorPatches()"
                >
                  ↺ 撤回原貌
                </button>
              </div>
            </div>

            <div class="citations-section">
              <div class="section-label">◆ 古籍混合检索溯源（RRF 重排）</div>
              <div
                v-for="(c, idx) in mentorStore.inspectResult.citations"
                :key="idx"
                class="cite-card"
              >
                <div class="cite-head">
                  <strong>{{ c.bookTitle }} · {{ c.sectionTitle }}</strong>
                  <span>RRF {{ c.rrfScore.toFixed(2) }}</span>
                </div>
                <blockquote class="classical">「{{ c.classicalText }}」</blockquote>
                <p class="vernacular">{{ c.vernacularNote }}</p>
              </div>
            </div>
          </template>
        </template>

        <!-- TAB 2: ANCIENT CLASSICS Q&A -->
        <template v-else>
          <div class="ask-input-group">
            <div class="quick-chips">
              <button
                v-for="q in quickQuestions"
                :key="q"
                type="button"
                class="chip-btn"
                @click="submitAsk(q)"
              >
                {{ q }}
              </button>
            </div>
            <form class="ask-form" @submit.prevent="submitAsk()">
              <input
                v-model="questionInput"
                type="text"
                placeholder="请教营造先生：如「什么是夹头榫？」「如何用冰裂纹漏窗借景？」"
              />
              <button type="submit" class="btn-brass">问对</button>
            </form>
          </div>

          <template v-if="mentorStore.askResult">
            <div class="answer-card">
              <div class="section-label">◆ 先生答卷</div>
              <p class="answer-text">{{ mentorStore.askResult.answer }}</p>
            </div>

            <div class="citations-section">
              <div class="section-label">◆ 典籍引证出处</div>
              <div
                v-for="(c, idx) in mentorStore.askResult.citations"
                :key="idx"
                class="cite-card"
              >
                <div class="cite-head">
                  <strong>{{ c.bookTitle }} · {{ c.sectionTitle }}</strong>
                  <span>RRF {{ c.rrfScore.toFixed(2) }}</span>
                </div>
                <blockquote class="classical">「{{ c.classicalText }}」</blockquote>
                <p class="vernacular">{{ c.vernacularNote }}</p>
              </div>
            </div>
          </template>
        </template>

        <!-- Shared 2-Hop Knowledge Graph Mini View -->
        <div v-if="activeKgGraph?.nodes?.length && !mentorStore.loading" class="kg-mini-wrap">
          <div class="section-label">◆ 二跳文化实体知识图谱关联</div>
          <div ref="kgChartEl" class="kg-mini-canvas"></div>
        </div>
      </div>
    </aside>
  </transition>
</template>

<style scoped>
.mentor-drawer {
  position: fixed;
  top: calc(var(--header-height) + 14px);
  right: 16px;
  bottom: 16px;
  width: min(448px, calc(100vw - 28px));
  z-index: 80;
  display: flex;
  flex-direction: column;
  padding: 18px 20px;
  background: var(--bg-lacquer-elevated);
  border: 1px solid var(--brass-border-strong);
}

.drawer-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}
.head-badges {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}
.drawer-head h3 {
  font-size: 16px;
  color: var(--brass-bright);
}
.close-btn {
  background: var(--surface-subtle);
  border: 1px solid var(--border-subtle);
  color: var(--xuan);
  width: 28px;
  height: 28px;
  border-radius: 5px;
  cursor: pointer;
}

.tab-bar {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  padding: 4px;
  border-radius: 6px;
  background: var(--surface-input);
  border: 1px solid var(--brass-border);
  margin-bottom: 12px;
}
.tab-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 10px;
  border-radius: 4px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--ink-muted);
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.18s ease;
}
.tab-btn.active {
  background: var(--brass-soft);
  color: var(--brass-bright);
  border-color: var(--brass);
}

.drawer-body {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-right: 3px;
}

.loading-box {
  padding: 38px 16px;
  text-align: center;
  color: var(--xuan-soft);
  font-size: 13px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
}
.spinner-ring {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid var(--brass-border);
  border-top-color: var(--brass);
  animation: spin 0.9s linear infinite;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.score-banner {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 12px;
  border-radius: 8px;
  background: var(--brass-soft);
  border: 1px solid var(--brass-border);
}
.score-ring {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  border: 1.5px solid var(--brass);
  background: var(--bg-obsidian);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.score-ring strong {
  font-size: 22px;
  color: var(--brass-bright);
  font-family: var(--font-serif);
  line-height: 1;
}
.score-ring small {
  font-size: 10px;
  color: var(--ink-muted);
  margin-top: 3px;
}
.scene-pill {
  font-size: 11px;
  color: var(--celadon);
  margin-bottom: 5px;
  line-height: 1.4;
}
.score-summary p {
  font-size: 12px;
  line-height: 1.58;
  color: var(--xuan);
}

.section-label {
  font-size: 11.5px;
  font-weight: 600;
  font-family: var(--font-serif);
  color: var(--brass);
  letter-spacing: 0.08em;
  margin-bottom: 6px;
}

.defect-card {
  padding: 9px 11px;
  border-radius: 6px;
  background: var(--surface-subtle);
  border-left: 2.5px solid var(--celadon);
  margin-bottom: 7px;
}
.defect-card.warn {
  border-left-color: var(--cinnabar-bright);
  background: var(--cinnabar-soft);
}
.defect-card strong {
  display: block;
  font-size: 12px;
  color: var(--xuan);
  margin-bottom: 3px;
}
.defect-card p {
  font-size: 11.5px;
  line-height: 1.52;
  color: var(--xuan-soft);
}

.patch-box {
  padding: 12px;
  border-radius: 8px;
  background: var(--cinnabar-soft);
  border: 1px solid var(--brass-border);
}
.patch-list {
  padding-left: 18px;
  font-size: 12px;
  line-height: 1.6;
  color: var(--xuan);
  margin-bottom: 10px;
}
.patch-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.cite-card {
  padding: 9px 11px;
  border-radius: 0 6px 6px 0;
  border-left: 2px solid var(--brass);
  background: var(--surface-subtle);
  margin-bottom: 8px;
}
.cite-head {
  display: flex;
  justify-content: space-between;
  font-size: 11.5px;
  color: var(--brass-bright);
  margin-bottom: 4px;
}
.cite-head span {
  font-size: 10.5px;
  color: var(--celadon);
}
.classical {
  font-family: var(--font-serif);
  font-size: 12px;
  color: var(--xuan);
  line-height: 1.58;
  margin-bottom: 4px;
}
.vernacular {
  font-size: 11px;
  color: var(--ink-muted);
  line-height: 1.52;
}

.quick-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}
.chip-btn {
  padding: 4px 10px;
  border-radius: 4px;
  border: 1px solid var(--brass-border);
  background: var(--brass-soft);
  color: var(--xuan-soft);
  font-size: 11px;
  cursor: pointer;
}
.chip-btn:hover {
  border-color: var(--brass);
  color: var(--brass-bright);
}
.ask-form {
  display: flex;
  gap: 7px;
}
.ask-form input {
  flex: 1;
  background: var(--surface-input);
  border: 1px solid var(--brass-border);
  border-radius: 6px;
  padding: 8px 11px;
  font-size: 12.5px;
  color: var(--xuan);
  outline: none;
}
.ask-form input:focus {
  border-color: var(--brass);
}

.answer-card {
  padding: 11px 13px;
  border-radius: 8px;
  background: var(--celadon-soft);
  border: 1px solid rgba(125, 168, 158, 0.3);
}
.answer-text {
  font-size: 12.5px;
  line-height: 1.7;
  color: var(--xuan);
  white-space: pre-line;
}

.kg-mini-wrap {
  padding: 10px;
  border-radius: 8px;
  background: var(--surface-input);
  border: 1px solid var(--brass-border);
}
.kg-mini-canvas {
  width: 100%;
  height: 195px;
}

.drawer-slide-enter-active,
.drawer-slide-leave-active {
  transition: opacity 0.22s ease, transform 0.26s var(--ease-ink);
}
.drawer-slide-enter-from,
.drawer-slide-leave-to {
  opacity: 0;
  transform: translateX(24px);
}
</style>
