<template>
  <div class="agent-logo" :style="{ width: size + 'px', height: size + 'px' }">
    <div class="core"></div>
    <div class="ring ring-1"></div>
    <div class="ring ring-2"></div>
    <div class="particles">
      <span class="particle p-1"></span>
      <span class="particle p-2"></span>
      <span class="particle p-3"></span>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps({
  size: {
    type: Number,
    default: 40
  }
})
</script>

<style scoped>
.agent-logo {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.core {
  width: 40%;
  height: 40%;
  background: radial-gradient(circle at 30% 30%, #00f2fe, #4facfe);
  border-radius: 50%;
  box-shadow: 0 0 15px rgba(79, 172, 254, 0.8), inset 0 0 10px rgba(255,255,255,0.5);
  animation: pulse-core 2s infinite ease-in-out alternate;
  z-index: 2;
}

.ring {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  border-radius: 50%;
  border: 2px solid transparent;
}

.ring-1 {
  border-top-color: #00f2fe;
  border-right-color: transparent;
  border-bottom-color: #4facfe;
  border-left-color: transparent;
  animation: spin-right 3s linear infinite;
  opacity: 0.8;
}

.ring-2 {
  inset: 10%;
  border-top-color: transparent;
  border-right-color: #4facfe;
  border-bottom-color: transparent;
  border-left-color: #00f2fe;
  animation: spin-left 4s linear infinite;
  opacity: 0.6;
}

.particles {
  position: absolute;
  width: 100%;
  height: 100%;
  z-index: 3;
}

.particle {
  position: absolute;
  width: 4px;
  height: 4px;
  background: #ffffff;
  border-radius: 50%;
  box-shadow: 0 0 5px #00f2fe;
  opacity: 0;
}

.p-1 { top: 10%; left: 20%; animation: float-up 2s infinite ease-in; }
.p-2 { top: 70%; left: 80%; animation: float-up 2.5s infinite ease-in 0.5s; }
.p-3 { top: 40%; left: 85%; animation: float-up 3s infinite ease-in 1s; }

@keyframes pulse-core {
  0% { transform: scale(0.9); box-shadow: 0 0 10px rgba(79, 172, 254, 0.5); }
  100% { transform: scale(1.1); box-shadow: 0 0 20px rgba(79, 172, 254, 1); }
}

@keyframes spin-right {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@keyframes spin-left {
  0% { transform: rotate(360deg); }
  100% { transform: rotate(0deg); }
}

@keyframes float-up {
  0% { transform: translateY(0) scale(1); opacity: 0; }
  50% { opacity: 1; }
  100% { transform: translateY(-15px) scale(0.5); opacity: 0; }
}
</style>
