import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomeView.vue'),
      meta: { title: '咫尺乾坤 · 首页' },
    },
    {
      path: '/chronicle',
      name: 'chronicle',
      component: () => import('@/views/ChronicleView.vue'),
      meta: { title: '千秋筑脉 · 历代名筑与九州风土' },
    },
    {
      path: '/atlas',
      redirect: { path: '/chronicle', query: { tab: 'atlas' } },
    },
    {
      path: '/deconstruct',
      name: 'deconstruct',
      component: () => import('@/views/DeconstructView.vue'),
      meta: { title: '格物解构 · 榫卯双尺度拆解' },
    },
    {
      path: '/studio',
      name: 'studio',
      component: () => import('@/views/StudioView.vue'),
      meta: { title: '方寸筑屿 · 东方微缩雅居工作台' },
    },
    {
      path: '/archipelago',
      name: 'archipelago',
      component: () => import('@/views/ArchipelagoView.vue'),
      meta: { title: '万家雅集 · 东方雅居群岛' },
    },
    {
      path: '/insights',
      name: 'insights',
      component: () => import('@/views/InsightsView.vue'),
      meta: { title: '器脉万象 · 文化图谱大屏' },
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('@/views/AdminView.vue'),
      meta: { title: '司南中枢 · 群岛审定与运维' },
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      redirect: '/',
    },
  ],
})

router.afterEach((to) => {
  const sub = (to.meta?.title as string) || '栖居华章'
  document.title = `${sub} — 栖居华章 · 古器今居`
})

export default router
