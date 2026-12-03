<script setup lang="ts">
import { onMounted } from 'vue'
import AppTopHeader from '@/components/global/AppTopHeader.vue'
import MentorFloatingDrawer from '@/components/global/MentorFloatingDrawer.vue'
import { useAuthStore } from '@/stores/useAuthStore'
import { useThemeStore } from '@/stores/useThemeStore'

const authStore = useAuthStore()
const themeStore = useThemeStore()

onMounted(() => {
  themeStore.initTheme()
  authStore.initAuth()
})
</script>

<template>
  <div class="qiju-app-shell">
    <AppTopHeader />
    <router-view v-slot="{ Component }">
      <transition name="route-fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
    <MentorFloatingDrawer />
  </div>
</template>

<style scoped>
.qiju-app-shell {
  min-height: 100vh;
  position: relative;
}

.route-fade-enter-active,
.route-fade-leave-active {
  transition: opacity 0.24s cubic-bezier(0.22, 1, 0.36, 1);
}
.route-fade-enter-from,
.route-fade-leave-to {
  opacity: 0;
}
</style>
