import { ref } from 'vue'
import { defineStore } from 'pinia'
import type {
  IslandSceneJson,
  MentorAskResponseDto,
  MentorInspectResponseDto,
} from '@/types/api'
import { apiClient } from '@/api/client'

export const useMentorStore = defineStore('mentor', () => {
  const isOpen = ref(false)
  const activeTab = ref<'inspect' | 'ask'>('inspect')
  const loading = ref(false)

  const inspectResult = ref<MentorInspectResponseDto | null>(null)
  const askResult = ref<MentorAskResponseDto | null>(null)
  const lastQuestion = ref('什么是夹头榫与步步高赶枨？')

  function openDrawer(tab: 'inspect' | 'ask' = 'ask') {
    activeTab.value = tab
    isOpen.value = true
  }

  function closeDrawer() {
    isOpen.value = false
  }

  async function runInspection(scene: IslandSceneJson, question?: string) {
    activeTab.value = 'inspect'
    isOpen.value = true
    loading.value = true
    try {
      inspectResult.value = await apiClient.inspectScene(scene, question)
    } finally {
      loading.value = false
    }
  }

  async function runAsk(question: string, scene?: IslandSceneJson) {
    if (!question.trim()) return
    activeTab.value = 'ask'
    isOpen.value = true
    loading.value = true
    lastQuestion.value = question
    try {
      askResult.value = await apiClient.askMentor(question, scene)
    } finally {
      loading.value = false
    }
  }

  return {
    isOpen,
    activeTab,
    loading,
    inspectResult,
    askResult,
    lastQuestion,
    openDrawer,
    closeDrawer,
    runInspection,
    runAsk,
  }
})
