<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import type { IslandDto } from '@/types/api'
import { apiClient } from '@/api/client'
import { formatShichen, PALETTES } from '@/constants/orientalTheme'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import { ProceduralIslandStage } from '@/three/ProceduralIslandStage'
import { useStudioStore } from '@/stores/useStudioStore'

const router = useRouter()
const studioStore = useStudioStore()

const islands = ref<IslandDto[]>([])
const activePaletteFilter = ref<string>('ALL')
const selectedIslandId = ref<number | null>(null)
const keepMyFloorplanOnFork = ref<boolean>(true)
const forkingId = ref<number | null>(null)
const likedIds = ref<Set<number>>(new Set())

const previewStageEl = ref<HTMLElement | null>(null)
let previewStage: ProceduralIslandStage | null = null

const filteredIslands = computed(() => {
  if (activePaletteFilter.value === 'ALL') return islands.value
  return islands.value.filter((i) => i.paletteCode === activePaletteFilter.value)
})

const activeIsland = computed<IslandDto | null>(() => {
  return (
    islands.value.find((i) => i.id === selectedIslandId.value) ||
    filteredIslands.value[0] ||
    null
  )
})

function selectIslandForPreview(isl: IslandDto) {
  selectedIslandId.value = isl.id
  previewStage?.applyScene(isl.scene, true)
}

async function handleLike(isl: IslandDto) {
  const res = await apiClient.likeIsland(isl.id)
  isl.likeCount = res.likeCount
  likedIds.value.add(isl.id)
}

async function handleForkToStudio(isl: IslandDto) {
  forkingId.value = isl.id
  try {
    const payload = keepMyFloorplanOnFork.value
      ? {
          targetWalls: studioStore.scene.walls,
          targetOpenings: studioStore.scene.openings,
        }
      : {
          targetWalls: isl.scene.walls,
          targetOpenings: isl.scene.openings,
        }

    const res = await apiClient.forkIsland(isl.id, payload)
    isl.forkCount = res.forkCount
    studioStore.loadFullScene(res.forkedScene, {
      title: `借景自《${res.sourceTitle.slice(0, 12)}》`,
      subtitle: isl.subtitle,
      id: null,
    })
    router.push('/studio')
  } finally {
    forkingId.value = null
  }
}

function getSvgMiniPoints(walls: [number, number][]): string {
  if (!walls?.length) return ''
  return walls.map(([x, z]) => `${60 + x * 15},${45 + z * 15}`).join(' ')
}

onMounted(async () => {
  await studioStore.fetchArtifacts()

  if (previewStageEl.value) {
    previewStage = new ProceduralIslandStage({
      container: previewStageEl.value,
      interactive: false,
      autoRotate: true,
      shadowMapSize: 2048,
    })
    previewStage.setArtifactCatalog(studioStore.artifacts)
  }

  islands.value = await apiClient.getIslands('PUBLISHED')
  if (islands.value.length > 0) {
    selectIslandForPreview(islands.value[0])
  }
})

onBeforeUnmount(() => {
  previewStage?.dispose()
  previewStage = null
})
</script>

<template>
  <main class="page-viewport arch-root">
    <!-- Top Header & Palette Filter -->
    <section class="arch-hero lacquer-card corner-ornament">
      <div>
        <span class="brass-kicker">万家雅集群岛 · 漫游全站 3D 微缩东方雅居</span>
        <h1>借他人良辰美器，入我家方寸乾坤</h1>
      </div>

      <div class="arch-controls">
        <label class="fork-mode-toggle">
          <input v-model="keepMyFloorplanOnFork" type="checkbox" />
          <span>Fork 时保留我当前工作台的真实户型墙线（智能缩放套入）</span>
        </label>

        <div class="filter-pills">
          <button
            type="button"
            class="btn-ghost"
            :class="{ active: activePaletteFilter === 'ALL' }"
            @click="activePaletteFilter = 'ALL'"
          >
            全部群岛
          </button>
          <button
            v-for="pk in ['tianqing', 'qiuxiang', 'mushan', 'songyan', 'tang_jin', 'qinhan_zhu']"
            :key="pk"
            type="button"
            class="btn-ghost"
            :class="{ active: activePaletteFilter === pk }"
            @click="activePaletteFilter = pk"
          >
            {{ PALETTES[pk].name }}
          </button>
        </div>
      </div>
    </section>

    <div class="arch-layout">
      <!-- Left: Interactive Live 3D Miniature Island Stage -->
      <section class="live-preview-panel lacquer-card corner-ornament">
        <div ref="previewStageEl" class="preview-3d-box"></div>

        <div v-if="activeIsland" class="preview-caption">
          <div class="cap-top">
            <div>
              <span class="cinnabar-seal">{{ PALETTES[activeIsland.paletteCode]?.name || '东方雅色' }}</span>
              <h2>{{ activeIsland.title }}</h2>
              <small>
                筑岛人：{{ activeIsland.authorName || '守灯筑客' }} · {{ activeIsland.areaSqm }}㎡ ·
                {{ activeIsland.solarTerm }} {{ formatShichen(activeIsland.solarHour) }}
              </small>
            </div>

            <div class="cap-btns">
              <button
                type="button"
                class="btn-ghost"
                @click="handleLike(activeIsland)"
              >
                <OrientalIcon name="heart" :size="13" />
                <span>{{ likedIds.has(activeIsland.id) ? '已雅赏' : '雅赏' }} {{ activeIsland.likeCount }}</span>
              </button>
              <button
                type="button"
                class="btn-brass"
                :disabled="forkingId === activeIsland.id"
                @click="handleForkToStudio(activeIsland)"
              >
                <OrientalIcon name="branch" :size="14" />
                <span>一键借景套入我家 ({{ activeIsland.forkCount }})</span>
              </button>
            </div>
          </div>
          <p class="story-p">{{ activeIsland.storyNote || activeIsland.subtitle }}</p>
        </div>
      </section>

      <!-- Right: Scrollable Archipelago Cards -->
      <section class="cards-column">
        <article
          v-for="isl in filteredIslands"
          :key="isl.id"
          class="island-card lacquer-card"
          :class="{ selected: activeIsland?.id === isl.id }"
          @click="selectIslandForPreview(isl)"
        >
          <!-- Mini Floorplan & Item Footprint Blueprint -->
          <div class="mini-blueprint">
            <svg viewBox="0 0 120 90">
              <rect width="120" height="90" rx="4" fill="#1c1511" />
              <circle cx="60" cy="45" r="39" fill="none" stroke="rgba(197,155,77,0.28)" stroke-dasharray="3 2" />
              <polygon
                :points="getSvgMiniPoints(isl.scene.walls)"
                :fill="(PALETTES[isl.paletteCode]?.primary || '#8FAEA8') + '33'"
                :stroke="PALETTES[isl.paletteCode]?.primary || '#D4AE6A'"
                stroke-width="2"
              />
              <circle
                v-for="it in isl.scene.items"
                :key="it.uid"
                :cx="60 + it.x * 15"
                :cy="45 + it.z * 15"
                r="2.8"
                fill="#F2DFB6"
              />
            </svg>
            <span class="area-tag">{{ isl.areaSqm }}㎡</span>
          </div>

          <div class="card-body">
            <div class="card-meta-row">
              <span class="celadon-pill">{{ PALETTES[isl.paletteCode]?.name || '雨过天青' }}</span>
              <span class="author-txt">{{ isl.authorName }}</span>
            </div>
            <h3>{{ isl.title }}</h3>
            <p>{{ isl.subtitle }}</p>

            <div class="card-foot">
              <div class="stats">
                <span>器物 {{ isl.scene.items.length }} 件</span>
                <span>·</span>
                <span>{{ isl.solarTerm }}</span>
              </div>
              <div class="foot-btns" @click.stop>
                <button type="button" class="mini-like" @click="handleLike(isl)">
                  <OrientalIcon name="heart" :size="12" />
                  <span>{{ isl.likeCount }}</span>
                </button>
                <button
                  type="button"
                  class="btn-cinnabar fork-mini"
                  :disabled="forkingId === isl.id"
                  @click="handleForkToStudio(isl)"
                >
                  <OrientalIcon name="branch" :size="12" />
                  <span>借景套入</span>
                </button>
              </div>
            </div>
          </div>
        </article>
      </section>
    </div>
  </main>
</template>

<style scoped>
.arch-root {
  padding-left: 20px;
  padding-right: 20px;
  padding-bottom: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.arch-hero {
  padding: 16px 20px;
  border-top: 3px solid var(--cinnabar-bright);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 14px;
}
.arch-hero h1 {
  font-size: 21px;
  margin-top: 3px;
}
.arch-controls {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
}
.fork-mode-toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--celadon);
  cursor: pointer;
}
.fork-mode-toggle input {
  accent-color: var(--brass);
}
.filter-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.arch-layout {
  display: grid;
  grid-template-columns: 1.25fr 1fr;
  gap: 16px;
  min-height: calc(100vh - 210px);
}

.live-preview-panel {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-height: 510px;
}
.preview-3d-box {
  flex: 1;
  min-height: 360px;
  position: relative;
}
.preview-caption {
  padding: 14px 18px;
  border-top: 1px solid var(--brass-border);
  background: var(--bg-lacquer-elevated);
}
.cap-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 8px;
}
.cap-top h2 {
  font-size: 18px;
  margin-top: 5px;
  color: var(--brass-bright);
}
.cap-top small {
  display: block;
  font-size: 11.5px;
  color: var(--ink-muted);
  margin-top: 2px;
}
.cap-btns {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}
.story-p {
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--xuan-soft);
}

.cards-column {
  display: flex;
  flex-direction: column;
  gap: 11px;
  max-height: calc(100vh - 205px);
  overflow-y: auto;
  padding-right: 4px;
}

.island-card {
  display: grid;
  grid-template-columns: 132px 1fr;
  gap: 13px;
  padding: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.island-card:hover {
  border-color: var(--brass);
  transform: translateX(-2px);
}
.island-card.selected {
  border-color: var(--brass);
  background: linear-gradient(90deg, var(--brass-soft) 0%, var(--bg-lacquer-elevated) 100%);
}

.mini-blueprint {
  position: relative;
  border-radius: 5px;
  overflow: hidden;
  border: 1px solid var(--brass-border);
}
.mini-blueprint svg {
  width: 100%;
  height: 100%;
  display: block;
}
.area-tag {
  position: absolute;
  bottom: 5px;
  right: 6px;
  font-size: 10px;
  padding: 1px 5px;
  border-radius: 3px;
  background: rgba(28, 21, 17, 0.9);
  color: #ebd29d;
}

.card-meta-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}
.author-txt {
  font-size: 11px;
  color: var(--ink-muted);
}
.card-body h3 {
  font-size: 15px;
  color: var(--xuan);
  margin-bottom: 4px;
}
.card-body p {
  font-size: 11.5px;
  color: var(--xuan-soft);
  line-height: 1.45;
  margin-bottom: 9px;
}
.card-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.stats {
  display: flex;
  gap: 6px;
  font-size: 11px;
  color: var(--ink-muted);
}
.foot-btns {
  display: flex;
  gap: 7px;
  align-items: center;
}
.mini-like {
  padding: 5px 9px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  background: rgba(255, 255, 255, 0.04);
  font-size: 11.5px;
  cursor: pointer;
}
.fork-mini {
  padding: 5px 11px;
  font-size: 11.5px;
}

@media (max-width: 1040px) {
  .arch-layout {
    grid-template-columns: 1fr;
  }
  .cards-column {
    max-height: none;
  }
}
</style>
