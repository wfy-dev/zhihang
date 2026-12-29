<template>
  <div class="display-container">
    <AvatarStream v-if="store.avatarMode === 'vip'" />

    <Avatar3D v-else-if="store.avatarMode === 'vrm'" />

    <AvatarLite v-else />

    <div class="mode-badge">{{ modeName }}</div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useInterviewStore } from '../store/interviewStore'
import AvatarStream from './AvatarStream.vue'
import Avatar3D from './Avatar3D.vue'
import AvatarLite from './AvatarLite.vue'

const store = useInterviewStore()
const modeName = computed(() => {
  const maps = { vip: '2D拟真(VIP)', vrm: '3D虚拟(标准)', lite: '语音(基础)' }
  return maps[store.avatarMode]
})
</script>