<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/useAuthStore'
import { useMentorStore } from '@/stores/useMentorStore'
import { useStudioStore } from '@/stores/useStudioStore'
import { useThemeStore } from '@/stores/useThemeStore'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import OrientalSoundscape from './OrientalSoundscape.vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const mentorStore = useMentorStore()
const studioStore = useStudioStore()
const themeStore = useThemeStore()

const scrolled = ref(false)
const isHomeTop = computed(() => route.path === '/' && !scrolled.value)

// 严格对齐《01-项目总体设计文档》顶栏五大核心入口
const navItems = [
  { path: '/chronicle', ordinal: '卷壹', label: '千秋筑脉' },
  { path: '/deconstruct', ordinal: '卷贰', label: '格物解构' },
  { path: '/studio', ordinal: '卷叁', label: '方寸筑屿' },
  { path: '/archipelago', ordinal: '卷肆', label: '万家雅集' },
  { path: '/insights', ordinal: '卷伍', label: '器脉万象' },
]

function onWindowScroll() {
  scrolled.value = window.scrollY > 48
}

function openMentorSmart() {
  if (route.path === '/studio') {
    mentorStore.runInspection(studioStore.scene)
  } else {
    mentorStore.openDrawer('ask')
  }
}

onMounted(() => {
  onWindowScroll()
  window.addEventListener('scroll', onWindowScroll, { passive: true })
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', onWindowScroll)
})
</script>

<template>
  <header
    class="app-header"
    :class="{
      'is-home-top': isHomeTop,
      'is-scrolled': scrolled || route.path !== '/',
    }"
  >
    <!-- 顶部宫墙朱金锦带脊线 -->
    <div class="imperial-top-ridge" aria-hidden="true" />

    <div class="header-inner">
      <!-- 左侧：朱文方篆印与华文中宋正体题名 -->
      <div
        class="brand-area"
        :class="{ 'is-home': route.path === '/' }"
        role="button"
        tabindex="0"
        title="返回卷首 · 栖居华章"
        @click="router.push('/')"
      >
        <div class="zhuwen-stamp">
          <div class="stamp-inner">
            <span>栖居</span>
          </div>
        </div>
        <div class="brand-text">
          <div class="brand-main">栖居华章</div>
          <div class="brand-sub">古器今居 · 咫尺东方</div>
        </div>
      </div>

      <!-- 中央：五大正典模块 · 朱墨泥金中轴展线 -->
      <nav class="main-nav" aria-label="五大核心模块导航">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: route.path.startsWith(item.path) }"
        >
          <span class="nav-ordinal">{{ item.ordinal }}</span>
          <span class="nav-title">{{ item.label }}</span>
          <span class="nav-ink-line" aria-hidden="true" />
        </router-link>
      </nav>

      <!-- 右侧：声景 · 古笺/玄绛双境切换 · 营造司南 · 身份 -->
      <div class="header-actions">
        <OrientalSoundscape />

        <button
          type="button"
          class="theme-toggle-btn"
          :title="themeStore.mode === 'dark' ? '切换为「熟宣古笺」刻本主题' : '切换为「玄绛重彩」大漆主题'"
          @click="themeStore.toggleTheme()"
        >
          <OrientalIcon name="theme" :size="14" />
          <span>{{ themeStore.mode === 'dark' ? '古笺' : '玄绛' }}</span>
        </button>

        <button type="button" class="btn-cinnabar mentor-btn" @click="openMentorSmart">
          <OrientalIcon name="compass" :size="14" />
          <span>营造司南</span>
        </button>

        <router-link
          v-if="authStore.isAdmin"
          to="/admin"
          class="admin-entry-pill"
          :class="{ active: route.path === '/admin' }"
          title="掌院审定与三维资产台账"
        >
          <OrientalIcon name="scale" :size="13" />
          <span>掌院台账</span>
        </router-link>

        <button
          type="button"
          class="account-switch-btn"
          :class="{ 'is-admin': authStore.isAdmin }"
          :disabled="authStore.switching"
          title="点击切换演示身份（筑客 Zwww / 掌院 Admin）"
          @click="authStore.toggleQuickAccount()"
        >
          <span class="role-dot"></span>
          <span class="acc-name">{{ authStore.isAdmin ? '掌院·Admin' : '筑客·Zwww' }}</span>
        </button>
      </div>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: var(--header-height);
  z-index: 60;
  transition: background-color 0.32s var(--ease-ink), border-color 0.32s ease, box-shadow 0.32s ease;
  border-bottom: 1px solid transparent;
}

.imperial-top-ridge {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2.5px;
  background: linear-gradient(90deg, #5c1919 0%, #c59b4d 28%, #8f241f 50%, #c59b4d 72%, #5c1919 100%);
  opacity: 0.92;
}

.app-header.is-home-top {
  background: linear-gradient(180deg, rgba(22, 15, 12, 0.9) 0%, rgba(22, 15, 12, 0.66) 100%);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom-color: rgba(197, 155, 77, 0.26);
}

[data-theme='light'] .app-header.is-home-top {
  background: linear-gradient(180deg, rgba(25, 18, 14, 0.9) 0%, rgba(25, 18, 14, 0.68) 100%);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom-color: rgba(197, 155, 77, 0.3);
}

.app-header.is-home-top .brand-main,
.app-header.is-home-top .nav-item:not(.active),
.app-header.is-home-top .theme-toggle-btn,
.app-header.is-home-top .account-switch-btn {
  color: #eee5d4;
}

.app-header.is-scrolled {
  background: var(--bg-lacquer);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border-bottom: 1px solid var(--brass-border);
  box-shadow: 0 8px 28px rgba(0, 0, 0, 0.24);
}

.header-inner {
  max-width: 1560px;
  height: 100%;
  margin: 0 auto;
  padding: 2px 24px 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

/* ── 左侧：双阑朱文篆刻方印（摒弃西式斜体圆标，立金石古印之气） ── */
.brand-area {
  display: flex;
  align-items: center;
  gap: 11px;
  cursor: pointer;
  flex-shrink: 0;
  padding: 4px 6px 4px 2px;
  transition: opacity 0.2s ease;
}
.brand-area:hover {
  opacity: 0.9;
}

.zhuwen-stamp {
  width: 36px;
  height: 36px;
  padding: 2px;
  border-radius: 3px;
  background: linear-gradient(180deg, #8f241f 0%, #5c1919 100%);
  border: 1px solid rgba(235, 208, 158, 0.55);
  box-shadow: 0 3px 12px rgba(92, 25, 25, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
}

.stamp-inner {
  width: 100%;
  height: 100%;
  border: 1px solid rgba(248, 236, 212, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
}

.stamp-inner span {
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #f8efe0;
  line-height: 1;
}

.brand-main {
  font-family: var(--font-serif);
  font-size: 18px;
  font-weight: 700;
  color: var(--xuan);
  letter-spacing: 0.14em;
  line-height: 1.15;
}
.brand-area.is-home .brand-main {
  color: #e6cb8e;
}
[data-theme='light'] .app-header.is-scrolled .brand-area.is-home .brand-main {
  color: var(--cinnabar);
}

.brand-sub {
  font-family: var(--font-serif);
  font-size: 10.5px;
  color: var(--ink-muted);
  letter-spacing: 0.18em;
  margin-top: 2px;
}
.app-header.is-home-top .brand-sub {
  color: rgba(230, 203, 142, 0.78);
}

/* ── 中央：五大正典模块 · 朱墨套印展线 ── */
.main-nav {
  display: flex;
  align-items: center;
  gap: 4px;
}

.nav-item {
  position: relative;
  text-decoration: none;
  color: var(--ink-muted);
  padding: 10px 16px;
  font-family: var(--font-serif);
  font-size: 14.5px;
  font-weight: 600;
  letter-spacing: 0.08em;
  white-space: nowrap;
  display: inline-flex;
  align-items: baseline;
  gap: 5px;
  transition: color 0.24s var(--ease-ink);
}

.nav-ordinal {
  font-size: 10px;
  color: var(--brass);
  opacity: 0.72;
  letter-spacing: 0.04em;
}

.nav-item:hover {
  color: var(--xuan);
}

.nav-item.active {
  color: var(--brass-bright);
  font-weight: 700;
}
[data-theme='light'] .app-header.is-scrolled .nav-item.active {
  color: var(--cinnabar);
}

.nav-ink-line {
  position: absolute;
  bottom: 4px;
  left: 50%;
  width: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--cinnabar-bright), var(--brass), transparent);
  transform: translateX(-50%);
  transition: width 0.4s var(--ease-spring);
}

.nav-item:hover .nav-ink-line {
  width: 45%;
}

.nav-item.active .nav-ink-line {
  width: 78%;
}

/* ── 右侧工具组 ── */
.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.theme-toggle-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 10px;
  border-radius: 4px;
  border: 1px solid var(--brass-border);
  background: var(--surface-subtle);
  color: var(--xuan-soft);
  font-family: var(--font-serif);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.06em;
  cursor: pointer;
  transition: all 0.2s ease;
}
.theme-toggle-btn:hover {
  border-color: var(--brass);
  color: var(--brass-bright);
  background: var(--brass-soft);
}

.mentor-btn {
  padding: 6px 13px;
  font-size: 12.5px;
  white-space: nowrap;
}

.admin-entry-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  text-decoration: none;
  padding: 5px 10px;
  border-radius: 4px;
  font-family: var(--font-serif);
  font-size: 11.5px;
  font-weight: 700;
  color: var(--cinnabar-bright);
  background: var(--cinnabar-soft);
  border: 1px solid rgba(184, 55, 48, 0.48);
  transition: all 0.18s ease;
}
.admin-entry-pill.active,
.admin-entry-pill:hover {
  background: linear-gradient(180deg, #982621 0%, #681714 100%);
  color: #fff;
}

.account-switch-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 11px;
  border-radius: 4px;
  background: var(--surface-subtle);
  border: 1px solid var(--brass-border);
  color: var(--xuan-soft);
  font-size: 12px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s ease;
}
.account-switch-btn:hover {
  border-color: var(--brass);
  color: var(--xuan);
}
.account-switch-btn.is-admin {
  border-color: rgba(184, 55, 48, 0.58);
}
.role-dot {
  width: 6px;
  height: 6px;
  transform: rotate(45deg);
  background: var(--celadon);
}
.account-switch-btn.is-admin .role-dot {
  background: var(--cinnabar-bright);
}

@media (max-width: 1240px) {
  .brand-sub {
    display: none;
  }
  .nav-item {
    padding: 8px 10px;
    font-size: 13px;
  }
  .nav-ordinal {
    display: none;
  }
}
</style>
