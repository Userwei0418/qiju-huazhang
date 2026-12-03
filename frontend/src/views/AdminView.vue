<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import type { ArtifactDto, IslandDto } from '@/types/api'
import { apiClient } from '@/api/client'
import { PALETTES } from '@/constants/orientalTheme'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import { useAuthStore } from '@/stores/useAuthStore'
import { useStudioStore } from '@/stores/useStudioStore'

const router = useRouter()
const authStore = useAuthStore()
const studioStore = useStudioStore()

const islands = ref<IslandDto[]>([])
const artifacts = ref<ArtifactDto[]>([])
const statusFilter = ref<'ALL' | 'PENDING' | 'PUBLISHED' | 'REJECTED'>('ALL')
const auditingId = ref<number | null>(null)
const evicting = ref(false)
const evictLog = ref('')

const filteredIslands = computed(() => {
  if (statusFilter.value === 'ALL') return islands.value
  return islands.value.filter((i) => i.auditStatus === statusFilter.value)
})

const counts = computed(() => ({
  total: islands.value.length,
  pending: islands.value.filter((i) => i.auditStatus === 'PENDING').length,
  published: islands.value.filter((i) => i.auditStatus === 'PUBLISHED').length,
  rejected: islands.value.filter((i) => i.auditStatus === 'REJECTED').length,
}))

async function loadAdminData() {
  const [islList, artList] = await Promise.all([
    apiClient.getAdminIslands(),
    apiClient.getArtifacts(),
  ])
  islands.value = islList
  artifacts.value = artList
}

async function handleSwitchAdmin() {
  await authStore.switchAccount('admin')
  await loadAdminData()
}

async function handleAudit(isl: IslandDto, targetStatus: 'PUBLISHED' | 'REJECTED') {
  auditingId.value = isl.id
  try {
    const updated = await apiClient.auditIsland(isl.id, targetStatus)
    isl.auditStatus = updated.auditStatus
  } finally {
    auditingId.value = null
  }
}

async function handleEvictCache() {
  evicting.value = true
  try {
    const res = await apiClient.evictCache()
    evictLog.value = `✓ 多级缓存（Redis 热点器物池 / RAG 向量查询缓存 / AI 3D 预热池）已清理完毕 · ${res.timestamp}`
  } finally {
    evicting.value = false
  }
}

function inspectInStudio(isl: IslandDto) {
  studioStore.loadFullScene(isl.scene, {
    id: isl.id,
    title: isl.title,
    subtitle: isl.subtitle,
  })
  router.push('/studio')
}

onMounted(() => {
  loadAdminData()
})
</script>

<template>
  <main class="page-viewport admin-root">
    <!-- Top Admin Identity & Cache Operations Bar -->
    <section class="admin-banner lacquer-card corner-ornament">
      <div class="banner-left">
        <div class="badge-row">
          <span class="cinnabar-seal">司南中枢</span>
          <span class="celadon-pill">
            当前身份：{{ authStore.user.nickname }}（{{ authStore.isAdmin ? 'ADMIN 掌院权限' : 'USER 访客视图' }}）
          </span>
        </div>
        <h1>全站微缩群岛审定与三维器物资产运维</h1>
      </div>

      <div class="banner-actions">
        <button
          v-if="!authStore.isAdmin"
          type="button"
          class="btn-brass"
          @click="handleSwitchAdmin"
        >
          <OrientalIcon name="scale" :size="14" />
          <span>一键切换为「司南掌院Admin」身份</span>
        </button>
        <button type="button" class="btn-ghost" @click="loadAdminData">
          <OrientalIcon name="refresh" :size="14" />
          <span>刷新列表</span>
        </button>
        <button
          type="button"
          class="btn-cinnabar"
          :disabled="evicting"
          @click="handleEvictCache"
        >
          <span>{{ evicting ? '清理中…' : '一键清理多级缓存' }}</span>
        </button>
      </div>
    </section>

    <div v-if="evictLog" class="evict-toast lacquer-card">
      {{ evictLog }}
    </div>

    <!-- Island Submission Audit Table -->
    <section class="lacquer-card section-box corner-ornament">
      <div class="sec-head">
        <div>
          <span class="brass-kicker">投稿审定 · 万家雅集准入治理</span>
          <h2>
            微缩岛投稿队列（总计 {{ counts.total }} · 待审 {{ counts.pending }} · 已入集
            {{ counts.published }}）
          </h2>
        </div>
        <div class="filter-tabs">
          <button
            type="button"
            class="btn-ghost"
            :class="{ active: statusFilter === 'ALL' }"
            @click="statusFilter = 'ALL'"
          >
            全部 ({{ counts.total }})
          </button>
          <button
            type="button"
            class="btn-ghost"
            :class="{ active: statusFilter === 'PENDING' }"
            @click="statusFilter = 'PENDING'"
          >
            ◆ 待审 ({{ counts.pending }})
          </button>
          <button
            type="button"
            class="btn-ghost"
            :class="{ active: statusFilter === 'PUBLISHED' }"
            @click="statusFilter = 'PUBLISHED'"
          >
            ✓ 已发布 ({{ counts.published }})
          </button>
          <button
            type="button"
            class="btn-ghost"
            :class="{ active: statusFilter === 'REJECTED' }"
            @click="statusFilter = 'REJECTED'"
          >
            ✕ 已驳回 ({{ counts.rejected }})
          </button>
        </div>
      </div>

      <div class="table-wrap">
        <table class="oriental-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>雅居题名与手记</th>
              <th>创作者</th>
              <th>户型 / 色谱 / 节气</th>
              <th>器物数</th>
              <th>状态</th>
              <th>掌院操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="isl in filteredIslands" :key="isl.id">
              <td>#{{ isl.id }}</td>
              <td>
                <strong>{{ isl.title }}</strong>
                <small>{{ isl.subtitle }}</small>
              </td>
              <td>{{ isl.authorName || '守灯筑客' }}</td>
              <td>
                {{ isl.areaSqm }}㎡ · {{ PALETTES[isl.paletteCode]?.name || isl.paletteCode }} ·
                {{ isl.solarTerm }}
              </td>
              <td>{{ isl.scene.items.length }} 件</td>
              <td>
                <span class="status-pill" :class="isl.auditStatus.toLowerCase()">
                  {{
                    isl.auditStatus === 'PUBLISHED'
                      ? '已发布'
                      : isl.auditStatus === 'REJECTED'
                        ? '已驳回'
                        : '待审定'
                  }}
                </span>
              </td>
              <td>
                <div class="row-btns">
                  <button
                    type="button"
                    class="btn-ghost"
                    @click="inspectInStudio(isl)"
                  >
                    3D 检视
                  </button>
                  <button
                    type="button"
                    class="btn-brass"
                    :disabled="auditingId === isl.id || isl.auditStatus === 'PUBLISHED'"
                    @click="handleAudit(isl, 'PUBLISHED')"
                  >
                    ✓ 准予入集
                  </button>
                  <button
                    type="button"
                    class="btn-cinnabar"
                    :disabled="auditingId === isl.id || isl.auditStatus === 'REJECTED'"
                    @click="handleAudit(isl, 'REJECTED')"
                  >
                    ✕ 驳回
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- 3D Artifact Library Matrix -->
    <section class="lacquer-card section-box corner-ornament">
      <div class="sec-head">
        <div>
          <span class="brass-kicker">资产台账 · 60 套标准化 GLB 器物与古建剖面库</span>
          <h2>三维传世器物与古建构件统计（共 {{ artifacts.length }} 项）</h2>
        </div>
      </div>

      <div class="table-wrap">
        <table class="oriental-table">
          <thead>
            <tr>
              <th>编码 Code</th>
              <th>器物名称</th>
              <th>分类 / 朝代 / 流派</th>
              <th>物理包络尺寸 (W×H×D)</th>
              <th>GLB 模型资产路径</th>
              <th>榫卯拆解</th>
              <th>累计入岛热度</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in artifacts" :key="a.code">
              <td class="mono">{{ a.code }}</td>
              <td><strong>{{ a.name }}</strong></td>
              <td>{{ a.category }} · {{ a.era }} · {{ a.school }}</td>
              <td class="mono">{{ a.bbox[0] }}m × {{ a.bbox[1] }}m × {{ a.bbox[2] }}m</td>
              <td class="mono">{{ a.glbUrl }}</td>
              <td>
                <span v-if="a.puzzleLocked" class="celadon-pill">支持巧匠拆解</span>
                <span v-else style="color: var(--ink-muted)">整器入室</span>
              </td>
              <td><strong style="color: var(--brass-bright)">{{ a.useCount }}</strong> 次</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </main>
</template>

<style scoped>
.admin-root {
  padding-left: 20px;
  padding-right: 20px;
  padding-bottom: 28px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.admin-banner {
  padding: 16px 20px;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 14px;
}
.badge-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}
.admin-banner h1 {
  font-size: 20px;
}
.banner-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.evict-toast {
  padding: 10px 16px;
  border-color: var(--brass);
  color: var(--brass-bright);
  font-size: 12.5px;
}

.section-box {
  padding: 16px 18px;
}
.sec-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.sec-head h2 {
  font-size: 16.5px;
  margin-top: 3px;
}
.filter-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.table-wrap {
  overflow-x: auto;
}
.oriental-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}
.oriental-table th {
  text-align: left;
  padding: 10px 10px;
  color: var(--brass);
  border-bottom: 1px solid var(--brass-border);
  font-weight: 600;
  white-space: nowrap;
}
.oriental-table td {
  padding: 10px 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  vertical-align: middle;
}
.oriental-table td strong {
  display: block;
  color: var(--xuan);
}
.oriental-table td small {
  display: block;
  font-size: 11px;
  color: var(--ink-muted);
  margin-top: 2px;
}
.mono {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 11.5px;
  color: var(--celadon);
}

.status-pill {
  display: inline-block;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
}
.status-pill.published {
  background: rgba(103, 212, 156, 0.16);
  color: #82e3b0;
  border: 1px solid rgba(103, 212, 156, 0.4);
}
.status-pill.pending {
  background: rgba(212, 174, 106, 0.18);
  color: var(--brass-bright);
  border: 1px solid var(--brass-border-strong);
}
.status-pill.rejected {
  background: rgba(208, 68, 56, 0.22);
  color: #ffb2a8;
  border: 1px solid rgba(208, 68, 56, 0.45);
}

.row-btns {
  display: flex;
  gap: 6px;
  white-space: nowrap;
}
.row-btns button {
  padding: 5px 10px;
  font-size: 11.5px;
}
</style>
