import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3001,
    strictPort: true,
    proxy: {
      // 劫持所有前端发起的 /api 请求，帮其转发到 FastAPI 后端
      '/api': {
        target: 'http://localhost:8000', // 这里修改为你后端的真实运行端口
        changeOrigin: true,
      }
    }
  }
})
