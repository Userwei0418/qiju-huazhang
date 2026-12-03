import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { UserDto } from '@/types/api'
import { apiClient, getStoredToken, setStoredToken } from '@/api/client'
import { MOCK_USERS } from '@/data/mockData'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<UserDto>({ ...MOCK_USERS.zwww, unlockedCodes: [...MOCK_USERS.zwww.unlockedCodes] })
  const switching = ref(false)

  const isAdmin = computed(() => user.value.role === 'ADMIN' || user.value.username === 'admin')

  async function initAuth() {
    const existing = getStoredToken()
    if (!existing) {
      await switchAccount('zwww')
      return
    }
    try {
      const me = await apiClient.getMe()
      if (me && me.username) {
        user.value = me
      }
    } catch {
      // fallback already handled
    }
  }

  async function switchAccount(target: 'zwww' | 'admin') {
    switching.value = true
    try {
      const pwd = target === 'admin' ? 'admin123' : '123456'
      let res = await apiClient.login(target, pwd)
      // In case backend uses 123456 for both accounts
      if (!res?.token && target === 'admin') {
        res = await apiClient.login('admin', '123456')
      }
      if (res?.token) {
        setStoredToken(res.token)
      }
      if (res?.user) {
        user.value = res.user
      }
    } finally {
      switching.value = false
    }
  }

  async function toggleQuickAccount() {
    await switchAccount(isAdmin.value ? 'zwww' : 'admin')
  }

  function markCodeUnlocked(code: string) {
    if (!user.value.unlockedCodes.includes(code)) {
      user.value.unlockedCodes.push(code)
    }
  }

  function isCodeUnlocked(code: string, defaultUnlocked = true): boolean {
    if (isAdmin.value) return true
    if (user.value.unlockedCodes.includes(code)) return true
    return defaultUnlocked
  }

  return {
    user,
    switching,
    isAdmin,
    initAuth,
    switchAccount,
    toggleQuickAccount,
    markCodeUnlocked,
    isCodeUnlocked,
  }
})
