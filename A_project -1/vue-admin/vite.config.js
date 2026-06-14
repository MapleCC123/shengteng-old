import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  // 开发服务器配置
  server: {
    // 自定义端口号
    port: 5175,
    // 代理配置，解决跨域问题
    proxy: {
      // 匹配以/api开头的请求
      '/api': {
        // 代理目标地址（后端服务器地址）
        target: 'http://47.109.154.85:8080',
        // 启用跨域请求头修改
        changeOrigin: true,
        // 重写路径，移除/api前缀
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
