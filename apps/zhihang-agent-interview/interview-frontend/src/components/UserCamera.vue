<template>
  <div class="user-camera-container">
    <video
      ref="videoRef"
      autoplay
      playsinline
      muted
      class="camera-video"
      v-show="store.isCamOn && !hasError"
    ></video>

    <div v-if="!store.isCamOn && !hasError" class="camera-placeholder">
      <span class="icon">📷</span>
      <p>摄像头已关闭</p>
    </div>

    <div v-if="hasError" class="camera-placeholder error">
      <span class="icon">⚠️</span>
      <p>{{ errorMessage }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import { useInterviewStore } from '../store/interviewStore'
import { useRoute } from 'vue-router'
import axios from 'axios'

const store = useInterviewStore()
const route = useRoute()
const videoRef = ref<HTMLVideoElement | null>(null)

let mediaStream: MediaStream | null = null
const hasError = ref(false)
const errorMessage = ref('')

let mediaRecorder: MediaRecorder | null = null
let recordedChunks: BlobPart[] = []

// 获取当前的 sessionId - 使用响应式变量，确保每次组件挂载时都重新获取
const getSid = () => route.query.sessionId || store.userId || 10314

// 【核心修改】：将视频 Blob 直接上传到后端 MinIO（不再保留本地副本）
const handleUploadToMinIO = async (videoBlob: Blob) => {
  console.log(' 录制完成！视频大小:', (videoBlob.size / 1024 / 1024).toFixed(2), 'MB')
  console.log('📤 开始上传视频到服务器 (MinIO)...')
  
  try {
    const formData = new FormData()
    // 传入视频文件，并指定文件名（带上真实的 sessionId 方便后端关联）
    const currentSessionId = getSid()
    formData.append('file', videoBlob, `interview_${currentSessionId}.webm`)
    formData.append('sessionId', String(currentSessionId)) // 告诉后端这是哪一次面试的视频

    // 发送到后端 8000 端口
    const res = await axios.post('/api/interview/upload-video', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    if (res.status === 200) {
      console.log('✅ 视频已成功同步上传至 MinIO！', res.data)
      store.isVideoUploaded = true
    } else {
      console.error('❌ 视频上传 MinIO 失败:', res.data)
    }
  } catch (error) {
    console.error('❌ 网络请求失败，视频未能上传至 MinIO:', error)
  }
}
let isComponentActive = true

const startCamera = async () => {
  try {
    hasError.value = false
    errorMessage.value = ''

    const stream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 640 }, height: { ideal: 480 }, frameRate: { ideal: 24 } },
      audio: true
    })

    if (!isComponentActive || !store.isCamOn || !store.isInterviewStarted) {
      console.warn('⚠️ 组件已卸载或状态改变，立刻释放刚申请的摄像头资源')
      stream.getTracks().forEach(track => track.stop())
      return
    }

    mediaStream = stream

    if (videoRef.value) {
      videoRef.value.srcObject = mediaStream
    }
    console.log('本地音视频流获取成功！')

    // 初始化录制器
    recordedChunks = []
    mediaRecorder = new MediaRecorder(mediaStream, { mimeType: 'video/webm; codecs=vp9' })

    mediaRecorder.ondataavailable = (event) => {
      if (event.data && event.data.size > 0) {
        recordedChunks.push(event.data)
      }
    }

    mediaRecorder.onstop = () => {
      // 停止录制时，将数据块打包成视频 Blob，并直接上传到 MinIO
      const videoBlob = new Blob(recordedChunks, { type: 'video/webm' })
      handleUploadToMinIO(videoBlob)
    }

    // 开始后台静默录制 (每秒钟截取一次数据块)
    mediaRecorder.start(1000)
    console.log('🔴 面试自动录像已开启...')

  } catch (error: any) {
    console.error('获取摄像头失败:', error)
    hasError.value = true
    errorMessage.value = '无法开启摄像头或麦克风，请检查授权。'
  }
}

const stopCameraFully = () => {
  console.log("🔴 正在触发物理级摄像头与麦克风资源强行释放...");
  
  // 1. 停止录制器对象
  if (mediaRecorder && mediaRecorder.state !== 'inactive') {
    mediaRecorder.stop();
    console.log("✅ 录制器已停止");
  }

  // 2. 【核心修复点】：拿到浏览器当前占用的 Stream 实例，强制关闭所有硬件轨道
  if (mediaStream) {
    const tracks = mediaStream.getTracks();
    tracks.forEach(track => {
      track.stop(); // 🌟 核心：强行关闭物理轨道
      console.log(`✅ 物理轨道 ${track.kind} 已彻底切断硬件电源`);
    });

    // 3. 将流对象彻底置空，解除浏览器的硬件指针锁
    mediaStream = null;
  }

  // 4. 视频标签资源释放
  if (videoRef.value) {
    videoRef.value.srcObject = null;
  }
  
  console.log("🔒 电脑摄像头/麦克风硬件灯已成功熄灭！");
};

onMounted(() => {
  console.log('🟢 UserCamera 组件成功挂载落地！当前 sessionId:', getSid())
  
  // 🔥 关键修复：如果 isCamOn 被意外关闭，强制重新打开
  if (!store.isCamOn) {
    console.warn('⚠️ 检测到 isCamOn 为 false，强制重新开启摄像头...')
    store.isCamOn = true
  }
  
  // 确保是在面试已经开始的情况下才去初始化摄像头
  if (store.isInterviewStarted && store.isCamOn) {
    console.log('✅ 满足条件，开始启动摄像头...')
    startCamera()
  } else {
    console.warn('⚠️ 不满足启动条件 - isInterviewStarted:', store.isInterviewStarted, 'isCamOn:', store.isCamOn)
  }
})

watch(
  () => store.isCamOn,
  (newVal) => {
    if (newVal && store.isInterviewStarted) {
      startCamera()
    } else {
      stopCameraFully()
    }
  }
)

watch(
  () => store.isInterviewStarted,
  (newVal) => {
    if (newVal && store.isCamOn) {
      startCamera()
    } else if (!newVal) {
      stopCameraFully()
    }
  }
)

onBeforeUnmount(() => {
  isComponentActive = false;
  console.log('🔴 UserCamera 组件即将卸载，开始回收硬件资源...');
  stopCameraFully();
})
</script>

<style scoped>
.user-camera-container {
  width: 100%;
  height: 100%;
  background-color: #020617;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.camera-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transform: scaleX(-1);
}

.camera-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #64748b;
  font-size: 0.85rem;
  gap: 8px;
  user-select: none;
}

.camera-placeholder .icon {
  font-size: 1.6rem;
}

.camera-placeholder.error {
  color: #f43f5e;
  padding: 12px;
  text-align: center;
  line-height: 1.4;
}
</style>