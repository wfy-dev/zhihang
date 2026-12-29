<template>
  <div class="hr-agent-logo" :style="{ width: size + 'px', height: size + 'px' }">
    <div class="hexagon-outer"></div>
    <div class="hexagon-inner"></div>
    <div class="core-dot"></div>
    <div class="scanner-line"></div>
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
.hr-agent-logo {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 8px; /* Slightly rounded edges for the container if needed */
}

/* Base Hexagon Shape via clip-path */
.hexagon-outer, .hexagon-inner {
  position: absolute;
  clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
}

.hexagon-outer {
  width: 90%;
  height: 90%;
  background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);
  animation: pulse-hex 3s infinite alternate;
  box-shadow: 0 0 10px #a18cd1;
}

.hexagon-inner {
  width: 70%;
  height: 70%;
  background: #1a1a2e; /* Dark inner background */
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
}

.core-dot {
  width: 25%;
  height: 25%;
  background: #fbc2eb;
  border-radius: 50%;
  z-index: 3;
  box-shadow: 0 0 15px #fbc2eb, 0 0 5px #fff;
  animation: core-glow 1.5s infinite alternate;
}

.scanner-line {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 2px;
  background: rgba(251, 194, 235, 0.8);
  box-shadow: 0 0 8px #fbc2eb;
  z-index: 4;
  animation: scan 2.5s linear infinite;
}

@keyframes pulse-hex {
  0% { transform: scale(0.95); filter: hue-rotate(0deg); }
  100% { transform: scale(1.05); filter: hue-rotate(30deg); }
}

@keyframes core-glow {
  0% { transform: scale(0.8); opacity: 0.7; }
  100% { transform: scale(1.2); opacity: 1; }
}

@keyframes scan {
  0% { transform: translateY(-10px); opacity: 0; }
  10% { opacity: 1; }
  90% { opacity: 1; }
  100% { transform: translateY(50px); opacity: 0; }
}
</style>
