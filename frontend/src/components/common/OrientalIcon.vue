<script setup lang="ts">
export type OrientalIconName =
  | 'sundial'
  | 'map'
  | 'pagoda'
  | 'dougong'
  | 'mortise'
  | 'compass'
  | 'scroll'
  | 'guqin'
  | 'sun'
  | 'dusk'
  | 'moon'
  | 'lantern'
  | 'aerial'
  | 'awe'
  | 'layers'
  | 'orbit'
  | 'ruler'
  | 'pin'
  | 'wind'
  | 'water'
  | 'spark'
  | 'window'
  | 'frame'
  | 'vase'
  | 'branch'
  | 'heart'
  | 'theme'
  | 'check'
  | 'alert'
  | 'trash'
  | 'save'
  | 'hammer'
  | 'speaker'
  | 'mobile'
  | 'refresh'
  | 'scale'
  | 'target'
  | 'lock'
  | 'arrow-right'

withDefaults(
  defineProps<{
    name: OrientalIconName
    size?: number | string
  }>(),
  {
    size: 15,
  },
)
</script>

<template>
  <svg
    class="oriental-icon"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.55"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <!-- 日晷时序 / 千秋筑脉 -->
    <template v-if="name === 'sundial'">
      <circle cx="12" cy="12" r="8.5" />
      <circle cx="12" cy="12" r="2" />
      <path d="M12 3.5v3M12 17.5v3M3.5 12h3M17.5 12h3M12 12l5-5" />
    </template>

    <!-- 九州舆图 -->
    <template v-else-if="name === 'map'">
      <path d="M3.5 6.5l5.5-2 6 2 5.5-2v13l-5.5 2-6-2-5.5 2v-13z" />
      <path d="M9 4.5v13M15 6.5v13" />
    </template>

    <!-- 殿宇飞檐 -->
    <template v-else-if="name === 'pagoda'">
      <path d="M3 10.5c3.5-.4 6.5-2.2 9-5.5 2.5 3.3 5.5 5.1 9 5.5" />
      <path d="M5.5 10.5v8.5M18.5 10.5v8.5M9.5 19v-5h5v5M3.5 19h17" />
    </template>

    <!-- 斗拱铺作 -->
    <template v-else-if="name === 'dougong'">
      <path d="M3 7h18M5.5 7v3h13V7M8 10v3.5h8V10M10.5 13.5V20h3v-6.5" />
    </template>

    <!-- 鲁班榫卯十字结 -->
    <template v-else-if="name === 'mortise'">
      <path d="M9 3.5h6v5h5.5v7H15v5H9v-5H3.5v-7H9v-5z" />
      <rect x="9" y="8.5" width="6" height="7" />
    </template>

    <!-- 营造司南罗盘 -->
    <template v-else-if="name === 'compass'">
      <circle cx="12" cy="12" r="8.5" />
      <polygon points="12,6.5 14.4,12 12,17.5 9.6,12" />
      <circle cx="12" cy="12" r="1.2" fill="currentColor" />
    </template>

    <!-- 古籍竹简卷轴 -->
    <template v-else-if="name === 'scroll'">
      <path d="M6 4.5h11a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-11a2 2 0 0 1 2-2z" />
      <path d="M8.5 4.5v15M12 8.5h4M12 12h4M12 15.5h2.5" />
    </template>

    <!-- 古琴丝桐声景 -->
    <template v-else-if="name === 'guqin'">
      <path d="M3.5 9.5c4-1.5 13-1.5 17 0v5c-4 1.5-13 1.5-17 0v-5z" />
      <path d="M6.5 11h11M6.5 13h11M16.5 9v6" />
    </template>

    <!-- 晴昼明堂 -->
    <template v-else-if="name === 'sun'">
      <circle cx="12" cy="12" r="4.2" />
      <path d="M12 3v2.2M12 18.8V21M3 12h2.2M18.8 12H21M5.6 5.6l1.6 1.6M16.8 16.8l1.6 1.6M18.4 5.6l-1.6 1.6M7.2 16.8l-1.6 1.6" />
    </template>

    <!-- 丹霞夕照 -->
    <template v-else-if="name === 'dusk'">
      <path d="M3 17h18M5.5 20h13" />
      <path d="M6.5 17a5.5 5.5 0 0 1 11 0" />
      <path d="M12 6.5v2.2M5.8 10.2l1.6 1.5M18.2 10.2l-1.6 1.5" />
    </template>

    <!-- 戌时新月 -->
    <template v-else-if="name === 'moon'">
      <path d="M19.5 14.5A7.5 7.5 0 0 1 9.5 4.5a7.5 7.5 0 1 0 10 10z" />
    </template>

    <!-- 宫灯夜阑 -->
    <template v-else-if="name === 'lantern'">
      <path d="M9 4h6M12 2.5V4M7.5 7c0-1.7 2-3 4.5-3s4.5 1.3 4.5 3v7c0 1.7-2 3-4.5 3s-4.5-1.3-4.5-3V7z" />
      <path d="M9 17h6M12 17v4.5M10 20.5h4" />
    </template>

    <!-- 飞鸟巡礼俯瞰 -->
    <template v-else-if="name === 'aerial'">
      <path d="M3.5 9.5L12 5l8.5 4.5L12 14 3.5 9.5z" />
      <path d="M6 13.5L12 17l6-3.5M12 17v3.5" />
    </template>

    <!-- 丹陛礼制仰视 -->
    <template v-else-if="name === 'awe'">
      <path d="M4 19.5h16M6.5 16.5h11M9 13.5h6" />
      <path d="M12 11V4.5M9 7.5L12 4.5l3 3" />
    </template>

    <!-- 样式雷四层揭顶烫样 -->
    <template v-else-if="name === 'layers'">
      <polygon points="12,3.5 20,7.5 12,11.5 4,7.5" />
      <path d="M4 12l8 4 8-4M4 16.5l8 4 8-4" />
    </template>

    <!-- 环视轨道 -->
    <template v-else-if="name === 'orbit'">
      <ellipse cx="12" cy="12" rx="9" ry="4.2" />
      <path d="M15.5 8.2l2.5-.4-.8 2.4" />
      <circle cx="12" cy="12" r="1.8" />
    </template>

    <!-- 营造矩尺 / 梁思成剖面尺 -->
    <template v-else-if="name === 'ruler'">
      <path d="M4 4v16h16V15H9V4H4z" />
      <path d="M4 8.5h2.5M4 12.5h2.5M12.5 20v-2.5M16.5 20v-2.5" />
    </template>

    <!-- 州府地理坐标 -->
    <template v-else-if="name === 'pin'">
      <path d="M12 20.5s6-5.2 6-10a6 6 0 1 0-12 0c0 4.8 6 10 6 10z" />
      <circle cx="12" cy="10.5" r="2.2" />
    </template>

    <!-- 拔风对流 / 穿堂风 -->
    <template v-else-if="name === 'wind'">
      <path d="M4 9.5h11.5a2.2 2.2 0 1 0-2.2-2.2M3.5 13.5h14a2.2 2.2 0 1 1-2.2 2.2M5 17.5h7.5" />
    </template>

    <!-- 四水归堂 / 理水 -->
    <template v-else-if="name === 'water'">
      <path d="M12 4c3.5 4.5 5.5 7.4 5.5 10.2a5.5 5.5 0 1 1-11 0C6.5 11.4 8.5 8.5 12 4z" />
    </template>

    <!-- 灵犀造物星芒 -->
    <template v-else-if="name === 'spark'">
      <path d="M12 3.5l2.1 6.4 6.4 2.1-6.4 2.1L12 20.5l-2.1-6.4-6.4-2.1 6.4-2.1L12 3.5z" />
    </template>

    <!-- 传统冰裂花窗 -->
    <template v-else-if="name === 'window'">
      <rect x="4" y="4" width="16" height="16" rx="1.5" />
      <circle cx="12" cy="12" r="4.5" />
      <path d="M12 4v3.5M12 16.5V20M4 12h3.5M16.5 12H20" />
    </template>

    <!-- 书画立轴挂墙 -->
    <template v-else-if="name === 'frame'">
      <path d="M6 4h12M6 20h12M7.5 4v16M16.5 4v16" />
      <path d="M9.5 14.5l2.2-3 1.8 2 1.5-2" />
    </template>

    <!-- 案头清供胆瓶 -->
    <template v-else-if="name === 'vase'">
      <path d="M9.5 4.5h5M10.5 4.5v3.2c-2.2 1.5-3.2 3.8-3 6.8.2 2.8 2 5 4.5 5s4.3-2.2 4.5-5c.2-3-.8-5.3-3-6.8V4.5" />
    </template>

    <!-- 折枝借景 -->
    <template v-else-if="name === 'branch'">
      <path d="M5 19c3-5 7.5-9.5 14-13" />
      <path d="M11 13c-.5-2.8 1-4.8 3.8-5M13 11.5c2.5-.3 4.3 1.2 4.5 3.8M7.5 16c-.4-2.2.8-3.8 3-4" />
    </template>

    <!-- 雅赏花押心印 -->
    <template v-else-if="name === 'heart'">
      <path d="M12 19.5s-7-4.4-7-9.5a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.1-7 9.5-7 9.5z" />
    </template>

    <!-- 宣纸/玄墨阴阳主题切换 -->
    <template v-else-if="name === 'theme'">
      <circle cx="12" cy="12" r="8.5" />
      <path d="M12 3.5a4.25 4.25 0 0 1 0 8.5 4.25 4.25 0 0 0 0 8.5" />
      <circle cx="12" cy="7.8" r="1" fill="currentColor" />
      <circle cx="12" cy="16.2" r="1" />
    </template>

    <!-- 审定勾印 -->
    <template v-else-if="name === 'check'">
      <path d="M5 12.5l4.5 4.5L19 7.5" />
    </template>

    <!-- 堪舆警示 -->
    <template v-else-if="name === 'alert'">
      <polygon points="12,4 20.5,19 3.5,19" />
      <path d="M12 10v4.2M12 16.8h.01" />
    </template>

    <!-- 移出器物 -->
    <template v-else-if="name === 'trash'">
      <path d="M4.5 7h15M9.5 7V4.8h5V7M7 7l.8 12.2h8.4L17 7M10.2 11v5M13.8 11v5" />
    </template>

    <!-- 封存藏卷 -->
    <template v-else-if="name === 'save'">
      <path d="M5 4.5h11.5L19.5 7.5V19a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1V5.5a1 1 0 0 1 1-1z" />
      <path d="M8.5 4.5v5h7v-5M8 19.5v-5.5h8v5.5" />
    </template>

    <!-- 巧匠木槌 -->
    <template v-else-if="name === 'hammer'">
      <path d="M14 5l5 5-3 3-5-5 3-3zM12.5 9.5L5 17l2 2 7.5-7.5" />
    </template>

    <!-- 语音自述 -->
    <template v-else-if="name === 'speaker'">
      <polygon points="5,9.5 9,9.5 13.5,5.5 13.5,18.5 9,14.5 5,14.5" />
      <path d="M16.5 9a4.5 4.5 0 0 1 0 6M19 6.8a7.8 7.8 0 0 1 0 10.4" />
    </template>

    <!-- 移动终端 AR -->
    <template v-else-if="name === 'mobile'">
      <rect x="6.5" y="3.5" width="11" height="17" rx="2" />
      <path d="M10.5 6.5h3M12 17.5h.01" />
    </template>

    <!-- 刷新校准 -->
    <template v-else-if="name === 'refresh'">
      <path d="M19.5 12a7.5 7.5 0 1 1-2.1-5.2M19.5 4.5v3.8h-3.8" />
    </template>

    <!-- 权衡后台 -->
    <template v-else-if="name === 'scale'">
      <path d="M12 4v16M7 20h10M5 7.5h14M5 7.5L3 13h4L5 7.5zM19 7.5L17 13h4l-2-5.5z" />
    </template>

    <!-- 准星复位 -->
    <template v-else-if="name === 'target'">
      <circle cx="12" cy="12" r="7" />
      <circle cx="12" cy="12" r="2" />
      <path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5" />
    </template>

    <!-- 巧匠锁印 -->
    <template v-else-if="name === 'lock'">
      <rect x="6" y="10.5" width="12" height="9.5" rx="1.5" />
      <path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3" />
    </template>

    <!-- 展卷右引 -->
    <template v-else-if="name === 'arrow-right'">
      <path d="M4.5 12h15M13.5 6l6 6-6 6" />
    </template>
  </svg>
</template>

<style scoped>
.oriental-icon {
  display: inline-block;
  vertical-align: -0.18em;
  flex-shrink: 0;
}
</style>
