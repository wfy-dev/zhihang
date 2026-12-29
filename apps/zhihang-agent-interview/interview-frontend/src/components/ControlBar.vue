<template>
  <div class="control-bar">
    <button
      :class="['ctrl-btn', { active: store.isMicOn }]"
      @click="store.toggleMic()"
    >
      <span class="icon">{{ store.isMicOn ? '🎤' : '🔇' }}</span>
      {{ store.isMicOn ? '静音' : '取消静音' }}
    </button>

    <button
      class="ctrl-btn danger"
      @click="handleEndInterview"
      :disabled="isEnding"
    >
      <span class="icon">☎️</span>
      {{ isEnding ? '正在处理中...' : '结束面试' }}
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useInterviewStore } from '../store/interviewStore'

const store = useInterviewStore()
const isEnding = ref(false)
const emit = defineEmits(['end-interview'])

const handleEndInterview = () => {
  if (!confirm('确定要结束本次面试吗？系统将自动为您生成面试报告。')) return

  // 1. 变成“正在处理”状态，防止用户重复狂点
  isEnding.value = true

  // 2. 触发父组件的结束逻辑
  emit('end-interview')

  setTimeout(() => {
    isEnding.value = false
  }, 3000)
}
</script>

<style scoped>
.control-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  height: 100%;
}

.ctrl-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 24px;
  border-radius: 8px;
  border: 1px solid #475569;
  background-color: #1e293b;
  color: #f8fafc;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s;
}

.ctrl-btn:hover:not(:disabled) {
  background-color: #334155;
}

.ctrl-btn.active {
  background-color: #3b82f6;
  border-color: #3b82f6;
}

.ctrl-btn.danger {
  background-color: #f43f5e;
  border-color: #f43f5e;
  font-weight: bold;
}

.ctrl-btn.danger:hover:not(:disabled) {
  background-color: #e11d48;
}

.ctrl-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.icon {
  font-size: 1.2rem;
}
</style>