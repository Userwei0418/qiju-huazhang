<script setup lang="ts">
export type ClassicalOrnamentType =
  | 'endless-knot'
  | 'ruyi-cloud'
  | 'corner-cloud'
  | 'header-beam'

withDefaults(
  defineProps<{
    type: ClassicalOrnamentType
    size?: number | string
    flip?: boolean
  }>(),
  {
    size: 28,
    flip: false,
  },
)
</script>

<template>
  <!-- 1. 传统盘长结 / 盘肠纹（用于竖排题柱与章节题签上下冠冕，致敬霓裳云枢 png3 / png11） -->
  <svg
    v-if="type === 'endless-knot'"
    class="classical-ornament endless-knot"
    :class="{ 'is-flipped': flip }"
    :width="size"
    :height="Number(size) * 0.72"
    viewBox="0 0 44 32"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="square"
    stroke-linejoin="miter"
    aria-hidden="true"
  >
    <path d="M22 3L31 12L22 21L13 12L22 3Z" />
    <path d="M17.5 7.5L9 16L15 22L26.5 10.5" />
    <path d="M26.5 7.5L35 16L29 22L17.5 10.5" />
    <path d="M4 21L13 12M40 21L31 12" />
    <path d="M15 22L22 29L29 22" />
  </svg>

  <!-- 2. 传统如意云头纹（用于竖排手札竹笺上下纹头，致敬霓裳云枢 png12） -->
  <svg
    v-else-if="type === 'ruyi-cloud'"
    class="classical-ornament ruyi-cloud"
    :class="{ 'is-flipped': flip }"
    :width="size"
    :height="Number(size) * 0.58"
    viewBox="0 0 36 21"
    fill="none"
    stroke="currentColor"
    stroke-width="1.65"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path d="M18 2.5C14.5 2.5 12.5 5.2 13.5 7.8C10 7.2 7.2 9.8 8.2 12.8C5.2 12.8 3 15 2 18.2H11.5C12.5 15.5 15 14 18 14C21 14 23.5 15.5 24.5 18.2H34C33 15 30.8 12.8 27.8 12.8C28.8 9.8 26 7.2 22.5 7.8C23.5 5.2 21.5 2.5 18 2.5Z" />
    <circle cx="18" cy="9.5" r="1.6" fill="currentColor" />
  </svg>

  <!-- 3. 古建雀替 / 卷草拐子角花（用于重彩碑帖框四角装饰，致敬霓裳云枢 huabian1） -->
  <svg
    v-else-if="type === 'corner-cloud'"
    class="classical-ornament corner-cloud"
    :width="size"
    :height="size"
    viewBox="0 0 36 36"
    fill="none"
    stroke="currentColor"
    stroke-width="1.6"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <path d="M2 34V2H34" stroke-width="2" />
    <path d="M6 26V6H26" />
    <path d="M6 15H15V6" />
    <path d="M15 11H19.5C21.5 11 22.5 9.5 22.5 7.8" />
    <path d="M11 15V19.5C11 21.5 9.5 22.5 7.8 22.5" />
    <rect x="6" y="6" width="4.5" height="4.5" fill="currentColor" opacity="0.35" />
  </svg>

  <!-- 4. 古建额枋折线界格冠冕线（用于图谱大屏横眉，致敬霓裳云枢 ScreenPage header_border） -->
  <svg
    v-else-if="type === 'header-beam'"
    class="classical-ornament header-beam"
    width="100%"
    height="34"
    viewBox="0 0 1200 44"
    fill="none"
    preserveAspectRatio="none"
    aria-hidden="true"
  >
    <path d="M0 30H410L442 40H758L790 30H1200" stroke="currentColor" stroke-width="1.4" opacity="0.65" />
    <path d="M160 22H420L448 34H752L780 22H1040" stroke="currentColor" stroke-width="1" opacity="0.35" />
    <rect x="402" y="27" width="6" height="6" transform="rotate(45 405 30)" fill="currentColor" opacity="0.7" />
    <rect x="792" y="27" width="6" height="6" transform="rotate(45 795 30)" fill="currentColor" opacity="0.7" />
  </svg>
</template>

<style scoped>
.classical-ornament {
  display: inline-block;
  flex-shrink: 0;
}
.classical-ornament.is-flipped {
  transform: scaleY(-1);
}
.header-beam {
  display: block;
  width: 100%;
  height: 34px;
}
</style>
