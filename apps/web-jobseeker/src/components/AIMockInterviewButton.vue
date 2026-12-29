<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useDraggable } from '@vueuse/core'
import { getSession } from '../services/auth'

const router = useRouter()
const isHovered = ref(false)
const pulsePhase = ref(0)
const buttonRef = ref<HTMLElement | null>(null)

// Initialize standard position
const initialX = typeof window !== 'undefined' ? window.innerWidth - 104 : 0
const initialY = typeof window !== 'undefined' ? window.innerHeight / 2 - 40 : 0
const { x, y, style, isDragging } = useDraggable(buttonRef, {
  initialValue: { x: initialX, y: initialY }
})

// Track drag distance to differentiate from click
const dragStartX = ref(0)
const dragStartY = ref(0)
let clickPrevented = false

const onPointerDown = (e: PointerEvent) => {
  dragStartX.value = e.clientX
  dragStartY.value = e.clientY
  clickPrevented = false
}

const onPointerUp = (e: PointerEvent) => {
  const dx = e.clientX - dragStartX.value
  const dy = e.clientY - dragStartY.value
  // If moved more than 5px, it's a drag, not a click
  if (Math.abs(dx) > 5 || Math.abs(dy) > 5) {
    clickPrevented = true
  }
}

// 动画循环
const startAnimation = () => {
  setInterval(() => {
    pulsePhase.value = (pulsePhase.value + 1) % 360
  }, 50)
}

startAnimation()

const handleNavigateToInterview = (e: Event) => {
  if (clickPrevented || isDragging.value) {
    e.preventDefault()
    return
  }
  const session = getSession()
  if (!session) {
    return
  }

  // 构建SSO跳转URL，携带JWT令牌
  const token = session.access_token
  const interviewUrl = `http://${window.location.hostname}:3001/sso?token=${encodeURIComponent(token)}`

  // 在新窗口打开面试系统
  window.open(interviewUrl, '_blank')
}
</script>

<template>
  <div
    ref="buttonRef"
    class="ai-interview-float-button"
    :class="{ 'is-hovered': isHovered, 'is-dragging': isDragging }"
    :style="style"
    @mouseenter="isHovered = true"
    @mouseleave="isHovered = false"
    @pointerdown="onPointerDown"
    @pointerup="onPointerUp"
    @click="handleNavigateToInterview"
  >
    <!-- 外层光环 -->
    <div class="outer-ring"></div>
    
    <!-- 中层光环 -->
    <div class="middle-ring"></div>
    
    <!-- 内层光晕 -->
    <div class="inner-glow"></div>
    
    <!-- 核心按钮 -->
    <div class="button-core">
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8z" fill="currentColor"/>
        <circle cx="9" cy="10" r="1.5" fill="currentColor"/>
        <circle cx="15" cy="10" r="1.5" fill="currentColor"/>
        <path d="M12 17.5c2.5 0 4.5-1.5 5.5-3H6.5c1 1.5 3 3 5.5 3z" fill="currentColor"/>
      </svg>
    </div>
    
    <!-- 悬浮文字提示 -->
    <div class="tooltip-text">AI 模拟面试</div>
  </div>
</template>

<style scoped>
.ai-interview-float-button {
  position: fixed;
  z-index: 9999;
  cursor: grab;
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  touch-action: none; /* 防止触摸滑动时滚动页面 */
}

.ai-interview-float-button.is-dragging {
  cursor: grabbing;
}

/* 外层光环 - 呼吸效果 */
.outer-ring {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(37, 99, 255, 0.4), transparent 70%);
  animation: outerPulse 2s ease-in-out infinite;
  box-shadow: 0 0 30px rgba(37, 99, 255, 0.5);
}

@keyframes outerPulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.6;
  }
  50% {
    transform: scale(1.3);
    opacity: 0.3;
  }
}

/* 中层光环 - 旋转效果 */
.middle-ring {
  position: absolute;
  inset: 8px;
  border-radius: 50%;
  border: 2px solid transparent;
  border-top-color: #2563ff;
  border-right-color: #2563ff;
  animation: rotate 3s linear infinite;
  box-shadow: 
    0 0 15px rgba(37, 99, 255, 0.6),
    inset 0 0 15px rgba(37, 99, 255, 0.3);
}

@keyframes rotate {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

/* 内层光晕 - 持续发光 */
.inner-glow {
  position: absolute;
  inset: 12px;
  border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, rgba(100, 150, 255, 0.8), rgba(37, 99, 255, 0.6));
  box-shadow: 
    0 0 20px rgba(37, 99, 255, 0.8),
    0 0 40px rgba(37, 99, 255, 0.4),
    inset 0 0 10px rgba(255, 255, 255, 0.5);
  animation: innerGlow 1.5s ease-in-out infinite alternate;
}

@keyframes innerGlow {
  0% {
    box-shadow: 
      0 0 20px rgba(37, 99, 255, 0.8),
      0 0 40px rgba(37, 99, 255, 0.4),
      inset 0 0 10px rgba(255, 255, 255, 0.5);
  }
  100% {
    box-shadow: 
      0 0 30px rgba(37, 99, 255, 1),
      0 0 60px rgba(37, 99, 255, 0.6),
      inset 0 0 20px rgba(255, 255, 255, 0.8);
  }
}

/* 核心按钮 */
.button-core {
  position: relative;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: linear-gradient(135deg, #2563ff, #1e40af);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 24px;
  box-shadow: 
    0 4px 12px rgba(37, 99, 255, 0.4),
    inset 0 2px 4px rgba(255, 255, 255, 0.3);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  z-index: 2;
}

.ai-interview-float-button:hover .button-core {
  transform: scale(1.1);
  background: linear-gradient(135deg, #3b82f6, #2563ff);
  box-shadow: 
    0 6px 20px rgba(37, 99, 255, 0.6),
    0 0 30px rgba(37, 99, 255, 0.4),
    inset 0 2px 4px rgba(255, 255, 255, 0.5);
}

.button-core svg {
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2));
  transition: transform 0.3s ease;
}

.ai-interview-float-button:hover .button-core svg {
  transform: scale(1.1);
}

/* 悬浮文字提示 */
.tooltip-text {
  position: absolute;
  left: calc(100% + 16px);
  white-space: nowrap;
  padding: 8px 16px;
  background: rgba(37, 99, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 8px;
  color: white;
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.5px;
  box-shadow: 0 4px 12px rgba(37, 99, 255, 0.3);
  opacity: 0;
  transform: translateX(-10px);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  pointer-events: none;
}

.ai-interview-float-button:hover .tooltip-text {
  opacity: 1;
  transform: translateX(0);
}

/* 响应式调整 */
@media (max-width: 768px) {
  .ai-interview-float-button {
    right: 16px;
    width: 70px;
    height: 70px;
  }
  
  .button-core {
    width: 50px;
    height: 50px;
    font-size: 20px;
  }
  
  .tooltip-text {
    font-size: 12px;
    padding: 6px 12px;
  }
}
</style>
