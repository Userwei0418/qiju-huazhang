<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import OrientalIcon from '@/components/common/OrientalIcon.vue'
import { orientalAudio, type SoundscapePreset } from '@/utils/orientalAudio'

const playing = ref(false)
const panelOpen = ref(false)
const preset = ref<SoundscapePreset>('rain_guqin')
const volume = ref(45)

const presets: { id: SoundscapePreset; label: string; desc: string }[] = [
  { id: 'rain_guqin', label: '雨夜听琴', desc: '江南檐雨粉噪 + 古琴五声泛音合奏' },
  { id: 'eaves_rain', label: '檐雨竹风', desc: '双阶滤波柔雨穿竹林专注白噪音' },
  { id: 'guqin_only', label: '松下抚琴', desc: '宫商角徵羽空灵泛音间歇轻拨' },
]

function togglePlay() {
  if (playing.value) {
    orientalAudio.stop()
    playing.value = false
  } else {
    orientalAudio.start(preset.value)
    playing.value = true
  }
}

function choosePreset(id: SoundscapePreset) {
  preset.value = id
  orientalAudio.setPreset(id)
  if (!playing.value) {
    orientalAudio.start(id)
    playing.value = true
  }
}

function onVolumeInput() {
  orientalAudio.setVolume(volume.value / 100)
}

onBeforeUnmount(() => {
  orientalAudio.stop()
})
</script>

<template>
  <div class="soundscape-root">
    <div class="sound-pill" :class="{ active: playing }">
      <button class="sound-main-btn" type="button" @click="togglePlay" title="开启/关闭 Web Audio 东方声景">
        <OrientalIcon name="guqin" :size="14" />
        <span class="sound-label">{{ playing ? '丝桐流淌' : '东方声景' }}</span>
        <span v-if="playing" class="eq-bars" aria-hidden="true">
          <i></i><i></i><i></i>
        </span>
      </button>
      <button
        class="sound-caret"
        type="button"
        @click="panelOpen = !panelOpen"
        title="切换声景曲目"
      >
        ▾
      </button>
    </div>

    <transition name="fade-up">
      <div v-if="panelOpen" class="sound-popover lacquer-card corner-ornament">
        <div class="pop-head">
          <span class="brass-kicker">丝桐檐雨 · 实时声景合成</span>
          <button class="close-x" type="button" @click="panelOpen = false">✕</button>
        </div>

        <div class="preset-list">
          <button
            v-for="p in presets"
            :key="p.id"
            type="button"
            class="preset-item"
            :class="{ selected: preset === p.id }"
            @click="choosePreset(p.id)"
          >
            <strong>{{ p.label }}</strong>
            <small>{{ p.desc }}</small>
          </button>
        </div>

        <div class="vol-row">
          <span>声景音量 {{ volume }}%</span>
          <input v-model.number="volume" type="range" min="5" max="100" @input="onVolumeInput" />
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.soundscape-root {
  position: relative;
}

.sound-pill {
  display: inline-flex;
  align-items: center;
  border-radius: 6px;
  padding: 1px 3px 1px 9px;
  border: 1px solid var(--brass-border);
  background: var(--surface-subtle);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.sound-pill.active {
  border-color: var(--brass);
  background: var(--brass-soft);
}

.sound-main-btn {
  background: transparent;
  border: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--xuan-soft);
  cursor: pointer;
  padding: 5px 4px;
  white-space: nowrap;
}
.sound-pill.active .sound-main-btn {
  color: var(--brass-bright);
}

.sound-caret {
  background: transparent;
  border: none;
  color: var(--brass);
  cursor: pointer;
  padding: 4px 6px;
  font-size: 11px;
}

.eq-bars {
  display: inline-flex;
  align-items: flex-end;
  gap: 2px;
  height: 11px;
  margin-left: 2px;
}
.eq-bars i {
  width: 2px;
  background: var(--brass);
  border-radius: 1px;
  animation: eqBounce 0.85s ease-in-out infinite alternate;
}
.eq-bars i:nth-child(1) {
  height: 5px;
  animation-delay: 0s;
}
.eq-bars i:nth-child(2) {
  height: 11px;
  animation-delay: 0.2s;
}
.eq-bars i:nth-child(3) {
  height: 7px;
  animation-delay: 0.4s;
}

@keyframes eqBounce {
  from {
    transform: scaleY(0.35);
  }
  to {
    transform: scaleY(1);
  }
}

.sound-popover {
  position: absolute;
  right: 0;
  top: calc(100% + 10px);
  width: 268px;
  padding: 14px 15px;
  z-index: 90;
}

.pop-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.close-x {
  background: none;
  border: none;
  color: var(--ink-muted);
  cursor: pointer;
  font-size: 13px;
}

.preset-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 10px;
}
.preset-item {
  text-align: left;
  padding: 8px 10px;
  border-radius: 6px;
  background: var(--surface-subtle);
  border: 1px solid var(--border-subtle);
  cursor: pointer;
  transition: all 0.18s ease;
}
.preset-item strong {
  display: block;
  font-size: 12.5px;
  font-family: var(--font-serif);
  color: var(--xuan);
}
.preset-item small {
  display: block;
  font-size: 10.5px;
  color: var(--ink-muted);
  margin-top: 2px;
}
.preset-item.selected {
  border-color: var(--brass);
  background: var(--brass-soft);
}
.preset-item.selected strong {
  color: var(--brass-bright);
}

.vol-row {
  display: flex;
  flex-direction: column;
  gap: 5px;
  font-size: 11px;
  color: var(--xuan-soft);
}

.fade-up-enter-active,
.fade-up-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}
.fade-up-enter-from,
.fade-up-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}
</style>
