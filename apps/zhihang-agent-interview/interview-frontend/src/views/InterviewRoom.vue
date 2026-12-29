<template>
  <div class="lobby-container">
    <div class="lobby-card">
      <h2>职航模拟面试 - 选择面试官</h2>
      <p class="subtitle">选择您心仪的面试官形象，点击进入模拟面试室（面试官性格与背景将在进入后自动激活）：</p>

      <div class="grid-container">
        <div 
          v-for="item in vrmList" 
          :key="item.id" 
          class="grid-item"
          :class="{ active: selectedAvatar === item.file }"
          @click="selectedAvatar = item.file"
        >
          <!-- 使用静态图片预览替代 3D Canvas -->
          <div class="avatar-preview-box">
            <img :src="item.imgUrl" :alt="item.name" class="avatar-img" />
          </div>

          <div class="card-footer">
            <div class="vrm-tag">
              <span class="status-dot"></span>
               {{ item.name }} 
            </div>
            <div class="vrm-file">{{ item.file }}</div>
          </div>
        </div>
      </div>

      <div class="action-area">
        <el-button 
          type="primary" 
          size="large" 
          class="start-btn" 
          :disabled="!selectedAvatar"
          @click="handleStartInterview"
        >
           确认形象并进入模拟面试室
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import { useInterviewStore } from '../store/interviewStore';

const router = useRouter();
const store = useInterviewStore();
const selectedAvatar = ref('interviewer.vrm'); // 默认选中第一个

// 配置面试官列表（图片与模型映射）
const vrmList = [
  { 
    id: 'vrm1', 
    name: '面试官 1号', 
    file: 'interviewer.vrm',
    imgUrl: '/models/interviewer0.png' // 对应你的图片文件名
  },
  { 
    id: 'vrm2', 
    name: '面试官 2号', 
    file: 'interviewer1.vrm',
    imgUrl: '/models/interviewer1.png'
  },
  { 
    id: 'vrm3', 
    name: '面试官 3号', 
    file: 'interviewer2.vrm',
    imgUrl: '/models/interviewer2.png'
  },
  { 
    id: 'vrm4', 
    name: '面试官 4号', 
    file: 'interviewer3.vrm',
    imgUrl: '/models/interviewer3.png'
  }
];

const handleStartInterview = async () => {
  try {
    // 从 localStorage 或 store 中获取 user_id，确保传入后端不会写死
    let userId = localStorage.getItem('user_id');
    if (!userId) {
        userId = store.userId || 1;
    }
    console.log('创建面试会话，用户 ID:', userId);
    
    // 发送到后端 8000 端口
    const res = await axios.post('/api/interview/sessions', { user_id: userId });
    
    // 直接进入面试房间，3D 模型将在 ActiveRoom 页面中加载
    router.push(`/interview/active-room?sessionId=${res.data.session_id}&avatarId=${selectedAvatar.value}`);
  } catch (error) {
    console.error("进入面试流转异常:", error);
  }
};
</script>

<style scoped>
/* ============================================================
   职航考官形象大厅大卡片与渐变按钮美化 (VIS 规范)
   ============================================================ */
.lobby-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  padding: 40px; /* 增加内边距，符合文档规范 */
  background: var(--gradient-bg-light); /* 流体背景渐变 */
}

.lobby-card {
  background: var(--gradient-card-soft) !important; /* 覆写卡片乳白渐变 */
  border-radius: var(--radius-lg) !important; /* 20px 优雅大圆角 */
  border: 1px solid var(--line) !important;
  box-shadow: var(--shadow-medium) !important;
  padding: 40px; /* 增加内边距 */
  color: var(--ink);
  width: 1000px; /* 稍微加宽 */
  backdrop-filter: blur(10px);
}

.lobby-card h2 {
  font-size: 28px;
  font-weight: 800;
  margin-bottom: 12px;
  background: var(--display-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.subtitle {
  color: var(--muted);
  font-size: 14px;
  margin-bottom: 30px;
  text-align: left;
  line-height: 1.6;
}

/* 四宫格独立框布局 */
.grid-container {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px; /* 增加间距 */
  margin-bottom: 40px;
}

/* 面试官的独立小卡片 */
.grid-item {
  border-radius: var(--radius-md) !important; /* 12px 圆角 */
  border: 1px solid rgba(19, 33, 58, 0.06) !important;
  background: #ffffff !important;
  cursor: pointer;
  transition: all var(--motion-base) !important; /* 200ms 缓动 */
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-sizing: border-box;
  box-shadow: var(--shadow-soft);
}

/* 面试官卡片悬停动效：符合（DO: 悬停左/上移 + 边框高亮） */
.grid-item:hover {
  transform: translateY(-5px) scale(1.01); /* 向上浮动 */
  border-color: var(--brand-primary) !important; /* 边框变品牌蓝 */
  box-shadow: var(--shadow-medium) !important;
}

/* 核心：选中后卡片整体外发光蓝边 */
.grid-item.active {
  transform: translateY(-5px) scale(1.01);
  border-color: var(--brand-primary) !important;
  box-shadow: 0 0 0 2px var(--brand-primary), var(--shadow-medium) !important; /* 选中的卡片增加一层外发光 */
}

/* 头像预览区域 */
.avatar-preview-box {
  width: 100%;
  height: 240px;
  background: radial-gradient(circle, #f0f7ff 0%, #eef5ff 100%); /* 浅色渐变背景 */
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.avatar-preview-box::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(180deg, transparent 60%, rgba(37, 99, 255, 0.05) 100%);
  pointer-events: none;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform var(--motion-base);
}

.grid-item:hover .avatar-img {
  transform: scale(1.05);
}

/* 底部标签区域 */
.card-footer {
  padding: 16px;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  flex-direction: column;
  gap: 8px;
  border-top: 1px solid var(--line);
}

.vrm-tag {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 700;
  color: var(--ink);
  text-align: left;
}

.status-dot {
  width: 8px;
  height: 8px;
  background-color: var(--muted);
  border-radius: 50%;
  transition: all var(--motion-base);
}

.grid-item.active .status-dot {
  background-color: var(--brand-primary);
  box-shadow: 0 0 8px var(--brand-primary);
}

.vrm-file {
  font-size: 12px;
  color: var(--muted);
  text-align: left;
  font-family: 'Courier New', monospace;
}

.grid-item.active .vrm-file {
  color: var(--brand-primary);
  font-weight: 600;
}

/* 【绝对重头戏】：确认形象进入面试舱的大按钮美化（对应文档 2.1 渐变方案） */
.action-area {
  display: flex;
  justify-content: center;
  margin-top: 10px;
}

.start-btn {
  height: 52px !important;
  padding: 0 48px !important;
  font-size: 16px !important;
  font-weight: 700 !important;
  letter-spacing: 0.05em;
  color: #ffffff !important;
  border: none !important;
  border-radius: var(--radius-round) !important; /* 胶囊形状圆角 999px */
  
  background: #2563ff !important;
  box-shadow: 0 4px 12px rgba(37, 99, 255, 0.15) !important;
  transition: transform var(--motion-base), background-color var(--motion-base), box-shadow var(--motion-base) !important;
}

.start-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  background: #1d4ed8 !important;
  box-shadow: 0 8px 20px rgba(37, 99, 255, 0.25) !important;
}

.start-btn:active:not(:disabled) {
  transform: translateY(0);
}

.start-btn:disabled {
  background: rgba(99, 113, 140, 0.15) !important;
  color: var(--muted) !important;
  box-shadow: none !important;
  cursor: not-allowed;
}
</style>