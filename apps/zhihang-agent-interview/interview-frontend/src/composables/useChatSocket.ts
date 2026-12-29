import { useInterviewStore } from '../store/interviewStore'
import { ref } from 'vue'

// 🌟 把 socket 和相关状态提升为全局单例，防止不同组件引用的实例互相独立导致漂移断连
const socket = ref<WebSocket | null>(null)
let audioContext: AudioContext | null = null
let messageQueue: string[] = [];
let activeSourceNode: AudioBufferSourceNode | null = null // 🌟 追踪当前正在播放的音轨，防止叠音
let audioQueue: string[] = []; // 🌟 音频分片播放队列
let isPlayingQueue = false;    // 🌟 是否正在播放队列中的音频

// 🎯 新增：音频播放完成的回调钩子（用于触发倒计时）
let onAudioCompleteCallback: (() => void) | null = null

export function useChatSocket() {
  const store = useInterviewStore()

  // 停止当前正在播放的声音，并归位嘴巴口型
  const stopAudio = () => {
    audioQueue = [] // 清空分片队列
    isPlayingQueue = false
    if (activeSourceNode) {
      try {
        activeSourceNode.stop()
      } catch (e) {
        // 防止未播放完毕就被强制停止抛错
      }
      activeSourceNode = null
    }
    store.setAgentSpeaking(false)
    store.setMouthOpenValue(0)
  }

  // 播放音频队列中的下一个片段
  const playNextQueue = async () => {
    if (audioQueue.length === 0) {
      isPlayingQueue = false
      store.setAgentSpeaking(false)
      store.setMouthOpenValue(0)
      
      // 🎯 音频播放完成，触发回调（启动倒计时）
      if (onAudioCompleteCallback) {
        console.log('🔔 [WebSocket] 面试官语音输出完毕，触发倒计时回调')
        onAudioCompleteCallback()
      }
      return
    }

    isPlayingQueue = true
    const nextAudio = audioQueue.shift()!
    await playAudioBase64(nextAudio)
  }

  // 基于 Web Audio API 解码并直接播放 Base64 音频
  const playAudioBase64 = async (base64Str: string) => {
    try {
      if (!audioContext) {
        const AudioContextClass = window.AudioContext || (window as any).webkitAudioContext
        audioContext = new AudioContextClass()
      }

      if (audioContext.state === 'suspended') {
        await audioContext.resume()
      }

      // 1. 将 base64 转为 ArrayBuffer
      const binaryString = window.atob(base64Str)
      const len = binaryString.length
      const bytes = new Uint8Array(len)
      for (let i = 0; i < len; i++) {
        bytes[i] = binaryString.charCodeAt(i)
      }
      const arrayBuffer = bytes.buffer

      // 2. 解码音频文件
      const audioBuffer = await audioContext.decodeAudioData(arrayBuffer)

      // 3. 创建 Source 节点与 Analyser 实时音量分析器
      const sourceNode = audioContext.createBufferSource()
      sourceNode.buffer = audioBuffer
      activeSourceNode = sourceNode // 记录到全局追踪变量中

      const analyzer = audioContext.createAnalyser()
      analyzer.fftSize = 256

      sourceNode.connect(analyzer)
      analyzer.connect(audioContext.destination)

      // 4. 启动播放并设为说话态
      store.setAgentSpeaking(true)
      sourceNode.start(0)

      const dataArray = new Uint8Array(analyzer.frequencyBinCount)
      let animationFrameId: number | null = null

      const updateMouth = () => {
        if (!store.isAgentSpeaking) {
          store.setMouthOpenValue(0)
          return
        }

        // 🌟 基于时域波形数据，计算高灵敏度的 RMS（均方根振幅）口型驱动
        analyzer.getByteTimeDomainData(dataArray)
        let sumSquares = 0
        for (let i = 0; i < dataArray.length; i++) {
          const amplitude = (dataArray[i] - 128) / 128
          sumSquares += amplitude * amplitude
        }
        const rms = Math.sqrt(sumSquares / dataArray.length)

        // RMS 平均说话范围在 0.0 ~ 0.25 左右，放大 5.0 倍可以实现更生动明显的张合，上限为 1.0
        const openValue = Math.min(rms * 5.0, 1.0)
        store.setMouthOpenValue(openValue)

        animationFrameId = requestAnimationFrame(updateMouth)
      }
      updateMouth()

      sourceNode.onended = () => {
        console.log('⏹️ [Web Audio] 播放自然结束')
        if (activeSourceNode === sourceNode) {
          activeSourceNode = null
        }
        if (animationFrameId !== null) {
          cancelAnimationFrame(animationFrameId)
        }
        // 继续播放队列中的下一个分片
        playNextQueue()
      }

    } catch (err) {
      console.error('❌ Web Audio 播放音频失败:', err)
      // 即使单个片段播放失败，也继续处理后续分片，防止卡死
      playNextQueue()
    }
  }

  const connect = (sessionId?: number | string) => {
    if (socket.value && socket.value.readyState === WebSocket.OPEN) return

    // 1. 强行转换并检查
    const actualSessionId = parseInt(sessionId as string);

    // 🚨 稍微放宽一点防串堂的判断，如果 NaN 或者小于等于1再拦截。
    if (isNaN(actualSessionId) || actualSessionId <= 1) {
      console.warn(`⚠️ [WebSocket 拦截] 检测到无效或默认的 sessionId = ${actualSessionId}，放弃建立错误连接。`);
      return;
    }

    const avatarId = store.currentModelUrl.split('/').pop() || 'chef'
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/interview?sessionId=${actualSessionId}&avatarId=${avatarId}`
    console.log(`🔌 [WebSocket] 正在建立安全的面试通道: ${wsUrl}`)

    socket.value = new WebSocket(wsUrl)

    socket.value.onopen = () => {
      console.log(`✅ [WebSocket] 成功为场次 ${actualSessionId} 锁定专属通道！`);
      // 连接建立后，处理队列中的消息
      while(messageQueue.length > 0) {
        const message = messageQueue.shift();
        if(message) {
          socket.value?.send(message);
        }
      }
    };

    socket.value.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        
        // 1. 收到文本响应，立刻在聊天面板中渲染（快车道）
        if (data.type === 'agent_reply') {
          store.setAgentThinking(false) // 收到回复，结束思考
          store.addMessage('agent', data.content)

          // 兼容旧包或整包音频格式
          if (data.audio) {
            console.log('🎵 [前端] 收到整包音频数据，播放...')
            stopAudio()
            playAudioBase64(data.audio)
          } else {
            // 流式分段播放下，先做微开嘴预备（张嘴预渲染）
            store.setAgentSpeaking(true)
            store.setMouthOpenValue(0.15)
          }
        }
        // 2. 陆续收到后续的音频分片数据
        else if (data.type === 'agent_audio_chunk') {
          if (data.audio) {
            console.log('🎵 [前端] 收到音频分片，加入播放队列...')
            audioQueue.push(data.audio)
            if (!isPlayingQueue) {
              playNextQueue()
            }
          }
        }
        // 3. 面试结束信号
        else if (data.type === 'interview_finished') {
          console.log('🎉 [前端] 收到面试结束信号')
          store.setIsInterviewFinished(true)
        }
      } catch (error) {
        console.log("收到的非JSON消息:", event.data);
      }
    }

    socket.value.onerror = (error) => {
      console.error('WebSocket 发生错误:', error)
      store.setAgentThinking(false)
    }

    socket.value.onclose = (event) => {
      console.warn(`WebSocket 连接已关闭, Code: ${event.code}, 原因: ${event.reason}`);
      store.setAgentThinking(false)
      if (event.code === 1006) {
        console.error("连接异常关闭，请检查后端服务是否崩溃或网络中断。");
      }
    }
  }

  const startChat = (sessionId?: number | string) => {
    if (!store.isInterviewStarted) return;
    console.log('用户手势捕获成功：开启音频并建立对话。');
    const AudioContextClass = window.AudioContext || (window as any).webkitAudioContext
    if (!audioContext) audioContext = new AudioContextClass()
    if (audioContext.state === 'suspended') audioContext.resume()
    connect(sessionId)
  }

  // 修改：sendMessage 时不在组件内部重连，直接依赖当前路由
  const sendMessage = (text: string, currentSessionId?: number) => {
    stopAudio() // 🌟 候选人一提交回答，立刻切断所有正在播放的考官发音，重置状态
    store.addMessage('user', text)
    store.setAgentThinking(true) // 开启思考状态
    const payload = JSON.stringify({ text });

    if (socket.value && socket.value.readyState === WebSocket.OPEN) {
      socket.value.send(payload)
      console.log("🚀 [发送成功] 候选人回答已提交给后端");
    } else {
      console.warn(`WebSocket 尚未连接，消息已加入队列。传入的 session 标识为: ${currentSessionId}`);
      messageQueue.push(payload);
      if((!socket.value || socket.value.readyState === WebSocket.CLOSED || socket.value.readyState === WebSocket.CLOSING) && currentSessionId) {
          connect(currentSessionId);
      }
    }
  }
  
  const closeSocket = () => {
    if (socket.value) {
      socket.value.close();
      socket.value = null;
    }
    stopAudio() // 🌟 关闭 Socket 时立刻停止所有发音，归位口型
  }

  // 🎯 设置音频播放完成的回调函数
  const setOnAudioComplete = (callback?: (() => void) | null) => {
    onAudioCompleteCallback = callback || null
    console.log('🔧 [WebSocket] 已注册音频播放完成回调')
  }

  return { sendMessage, startChat, closeSocket, stopAudio, socket, setOnAudioComplete }
}