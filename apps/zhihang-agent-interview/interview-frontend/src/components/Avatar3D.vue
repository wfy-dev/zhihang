<template>
  <div class="avatar-3d-container">
    <div v-if="isLoading" class="loading-overlay">
      <div class="spinner"></div>
      <p>正在呼叫面试官...</p>
    </div>

    <canvas ref="canvasRef" class="vrm-canvas"></canvas>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import { useThreeVRM } from '../composables/useThreeVRM'
import { useInterviewStore } from '../store/interviewStore'

const canvasRef = ref<HTMLCanvasElement | null>(null)
const { initScene, disposeScene, isLoading } = useThreeVRM()
const store = useInterviewStore()

// 封装加载模型的逻辑
const loadModel = () => {
  if (canvasRef.value) {
    disposeScene() // 清理掉上一个模型，释放内存
    initScene(canvasRef.value, store.currentModelUrl)
  }
}

onMounted(() => {
  loadModel()
})

// 核心：监听全局模型 URL 的变化，一旦下拉框选择改变，立即重载
watch(
  () => store.currentModelUrl,
  () => {
    loadModel()
  }
)

onBeforeUnmount(() => {
  disposeScene()
})
</script>

<style scoped>
.avatar-3d-container {
  width: 100%;
  height: 100%;
  position: relative;
  background: radial-gradient(circle at 50% 40%, #f8fafc 0%, #cbd5e1 100%);
  overflow: hidden;
}

.vrm-canvas {
  width: 100%;
  height: 100%;
  display: block;
  outline: none;
}

.loading-overlay {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background-color: rgba(248, 250, 252, 0.85);
  color: #2563ff;
  z-index: 10;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(37, 99, 255, 0.15);
  border-top-color: #2563ff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>