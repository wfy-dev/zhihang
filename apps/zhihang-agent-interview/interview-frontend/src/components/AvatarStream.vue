<template>
  <div class="avatar-stream">
    <div class="placeholder">
      <div class="status-indicator">
        <span class="dot"></span> AI 面试官待机中
      </div>
      <p>🎥 阿里云视频流渲染区</p>
    </div>
  </div>
</template>

<style scoped>
.avatar-stream {
  width: 100%;
  height: 100%;
}
.placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: #64748b;
  font-size: 1.2rem;
}
.status-indicator {
  position: absolute;
  top: 20px;
  left: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.9rem;
  background: rgba(0,0,0,0.5);
  padding: 6px 12px;
  border-radius: 20px;
}
.dot {
  width: 8px;
  height: 8px;
  background-color: #10b981;
  border-radius: 50%;
  box-shadow: 0 0 8px #10b981;
}
</style>