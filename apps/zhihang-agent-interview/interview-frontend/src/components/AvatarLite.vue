<template>
  <div class="avatar-lite-container">
    <div class="ai-orb">
      <div class="orb-core"></div>
      <div class="orb-layer layer-1"></div>
      <div class="orb-layer layer-2"></div>
      <div class="orb-layer layer-3"></div>
      <!-- Voice reactive rings -->
      <div class="voice-ring r-1"></div>
      <div class="voice-ring r-2"></div>
      <div class="voice-ring r-3"></div>
    </div>
    <div class="status-text">
      <span class="pulse-dot"></span>
      🎙️ 语音基础模式待命
    </div>
  </div>
</template>

<style scoped>
.avatar-lite-container {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0f172a 0%, #020617 100%);
  color: #94a3b8;
  font-family: 'Inter', sans-serif;
  gap: 40px;
  position: relative;
  overflow: hidden;
}

/* Background grid effect */
.avatar-lite-container::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background-image: 
    linear-gradient(rgba(59, 130, 246, 0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(59, 130, 246, 0.05) 1px, transparent 1px);
  background-size: 30px 30px;
  z-index: 0;
}

.ai-orb {
  position: relative;
  width: 120px;
  height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1;
}

.orb-core {
  position: absolute;
  width: 40px;
  height: 40px;
  background: #60a5fa;
  border-radius: 50%;
  box-shadow: 0 0 20px #3b82f6, 0 0 40px #60a5fa, inset 0 0 10px #ffffff;
  animation: breathe 4s ease-in-out infinite;
  z-index: 5;
}

.orb-layer {
  position: absolute;
  border-radius: 50%;
  border: 1px solid transparent;
  mix-blend-mode: screen;
}

.layer-1 {
  width: 70px;
  height: 70px;
  background: conic-gradient(from 0deg, transparent, rgba(59, 130, 246, 0.4), transparent);
  animation: spin 3s linear infinite;
  z-index: 4;
}

.layer-2 {
  width: 100px;
  height: 100px;
  border-top-color: #3b82f6;
  border-bottom-color: #8b5cf6;
  animation: spin-reverse 5s linear infinite;
  z-index: 3;
}

.layer-3 {
  width: 130px;
  height: 130px;
  border-left-color: rgba(96, 165, 250, 0.5);
  border-right-color: rgba(139, 92, 246, 0.5);
  animation: spin 7s linear infinite;
  z-index: 2;
}

.voice-ring {
  position: absolute;
  border-radius: 50%;
  border: 2px solid #60a5fa;
  opacity: 0;
  animation: ripple 2s cubic-bezier(0.1, 0.8, 0.3, 1) infinite;
}

.r-1 { animation-delay: 0s; }
.r-2 { animation-delay: 0.6s; }
.r-3 { animation-delay: 1.2s; }

.status-text {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 1.1rem;
  font-weight: 500;
  letter-spacing: 1px;
  z-index: 1;
  text-shadow: 0 2px 4px rgba(0,0,0,0.5);
}

.pulse-dot {
  width: 8px;
  height: 8px;
  background: #10b981;
  border-radius: 50%;
  box-shadow: 0 0 8px #10b981;
  animation: dot-pulse 1.5s infinite alternate;
}

@keyframes spin {
  100% { transform: rotate(360deg); }
}

@keyframes spin-reverse {
  100% { transform: rotate(-360deg); }
}

@keyframes breathe {
  0%, 100% { transform: scale(1); filter: hue-rotate(0deg); }
  50% { transform: scale(1.15); filter: hue-rotate(15deg); }
}

@keyframes ripple {
  0% { width: 40px; height: 40px; opacity: 0.8; border-width: 3px; }
  100% { width: 200px; height: 200px; opacity: 0; border-width: 0px; }
}

@keyframes dot-pulse {
  0% { opacity: 0.4; }
  100% { opacity: 1; }
}
</style>
