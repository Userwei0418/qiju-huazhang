import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export type QijuThemeMode = 'dark' | 'light'

const STORAGE_KEY = 'qiju_theme_mode'

export const useThemeStore = defineStore('qijuTheme', () => {
  const saved = (typeof window !== 'undefined' ? localStorage.getItem(STORAGE_KEY) : null) as QijuThemeMode | null
  const mode = ref<QijuThemeMode>(saved === 'light' || saved === 'dark' ? saved : 'dark')

  function applyDomTheme(next: QijuThemeMode) {
    if (typeof document !== 'undefined') {
      document.documentElement.setAttribute('data-theme', next)
    }
  }

  function initTheme() {
    applyDomTheme(mode.value)
  }

  function setTheme(next: QijuThemeMode) {
    mode.value = next
    if (typeof window !== 'undefined') {
      localStorage.setItem(STORAGE_KEY, next)
    }
    applyDomTheme(next)
  }

  function toggleTheme() {
    setTheme(mode.value === 'dark' ? 'light' : 'dark')
  }

  watch(mode, (val) => applyDomTheme(val))

  return {
    mode,
    initTheme,
    setTheme,
    toggleTheme,
  }
})
