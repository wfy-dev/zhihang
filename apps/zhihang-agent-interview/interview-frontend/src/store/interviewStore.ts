import { defineStore } from 'pinia'

export interface ChatMessage {
  role: 'agent' | 'user'
  content: string
}

export type AvatarMode = 'vip' | 'vrm' | 'lite'

export interface VRMModelOption {
  id: string
  name: string
  url: string
}

export const useInterviewStore = defineStore('interview', {
  state: () => ({
    avatarMode: 'vrm' as AvatarMode,
    isInterviewStarted: false, // 是否已经点击开始面试
    isInterviewFinished: false, // 面试是否已经正式结束
    isVideoUploaded: false,    // 视频是否已经上传完毕
    isLoggedIn: false,         // 是否已经登录

    // --- 新增：登录用户信息状态 ---
    userId: null as number | null,
    username: '' as string,
    userToken: '' as string,

    availableModels: [
      { id: 'chef', name: '大厨面试官', url: '/models/interviewer.vrm' },
      { id: 'model1', name: '面试官 1号', url: '/models/interviewer1.vrm' },
      { id: 'model2', name: '面试官 2号', url: '/models/interviewer2.vrm' },
      { id: 'model3', name: '面试官 3号', url: '/models/interviewer3.vrm' }
    ] as VRMModelOption[],

    currentModelUrl: '/models/interviewer.vrm',

    isMicOn: true,
    isCamOn: true,
    isAgentSpeaking: false,
    isCandidateSpeaking: false,
    isAgentThinking: false,
    mouthOpenValue: 0,
    chatHistory: [
      { role: 'agent', content: '你好，我是职航AI面试官。请问你准备好开始面试了吗？' }
    ] as ChatMessage[]
  }),

  actions: {
    // --- 新增：设置登录成功后的用户信息 ---
    setUserInfo(userId: number, username: string, token: string) {
      this.userId = userId
      this.username = username
      this.userToken = token
      this.isLoggedIn = true // 登录成功标记
    },
    
    startInterview() {
      this.isInterviewStarted = true
    },
    setIsInterviewFinished(finished: boolean) {
      this.isInterviewFinished = finished
    },

    setCurrentModel(url: string) {
      this.currentModelUrl = url
    },
    setAvatarMode(mode: AvatarMode) {
      this.avatarMode = mode
    },
    toggleMic() {
      this.isMicOn = !this.isMicOn
    },
    toggleCam() {
      this.isCamOn = !this.isCamOn
    },
    setAgentSpeaking(speaking: boolean) {
      this.isAgentSpeaking = speaking
    },
    setCandidateSpeaking(speaking: boolean) {
      this.isCandidateSpeaking = speaking
    },
    setAgentThinking(thinking: boolean) {
      this.isAgentThinking = thinking
    },
    setMouthOpenValue(val: number) {
      this.mouthOpenValue = val
    },
    addMessage(role: 'agent' | 'user', content: string) {
      this.chatHistory.push({ role, content })
    },
    clearHistory() {
      this.chatHistory = []
    },
    
    // 退出面试时重置所有状态
    resetInterviewState() {
      this.isInterviewStarted = false
      this.isInterviewFinished = false
      this.isVideoUploaded = false
      this.isMicOn = true
      this.isCamOn = true
      this.isAgentSpeaking = false
      this.isCandidateSpeaking = false
      this.isAgentThinking = false
      this.mouthOpenValue = 0
      this.chatHistory = [
        { role: 'agent', content: '你好，我是职航AI面试官。请问你准备好开始面试了吗？' }
      ]
    }
  }
})