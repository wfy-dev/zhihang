import { defineStore } from 'pinia'
import { login as loginApi, logout as logoutApi, getUserInfo } from '../api/auth'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    userInfo: null
  }),

  actions: {
    // 登录动作
    async login(loginForm) {
      try {
        // 调用后端登录接口
        const token = await loginApi(loginForm)
        
        // 存储 Token
        this.token = token
        localStorage.setItem('token', token)
        
        return Promise.resolve()
      } catch (error) {
        return Promise.reject(error)
      }
    },

    // 获取用户信息
    async fetchUserInfo() {
      try {
        const userInfo = await getUserInfo()
        this.userInfo = userInfo
        return Promise.resolve(userInfo)
      } catch (error) {
        return Promise.reject(error)
      }
    },

    // 退出登录动作
    async logout() {
      try {
        await logoutApi()
      } catch (error) {
        console.error('Logout failed:', error)
      } finally {
        this.token = ''
        this.userInfo = null
        localStorage.removeItem('token')
      }
    }
  }
})
