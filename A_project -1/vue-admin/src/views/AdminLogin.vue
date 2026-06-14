<template>
  <div class="login-container">
    <div class="login-wrapper">
      <div class="left-section">
        <div class="logo-container">
          <img src="/src/assets/老年伴侣系统 logo 设计.png" alt="老年伴侣系统" class="logo">
        </div>
        <h1 class="system-title">老年伴侣系统</h1>
        <p class="system-slogan">用心陪伴，温暖守护每一位长者</p>
        <div class="features">
          <div class="feature-item">
            <span class="feature-icon">❤️</span>
            <span class="feature-text">贴心关怀</span>
          </div>
          <div class="feature-item">
            <span class="feature-icon">🏠</span>
            <span class="feature-text">智慧养老</span>
          </div>
          <div class="feature-item">
            <span class="feature-icon">🤝</span>
            <span class="feature-text">专业服务</span>
          </div>
        </div>
      </div>
      
      <div class="right-section">
        <div class="login-form-container">
          <h2 class="form-title">管理员登录</h2>
          <p class="form-subtitle">欢迎回来，请登录您的账号</p>
          
          <form @submit.prevent="handleLogin" class="login-form">
            <div class="form-group">
              <label for="username">账号</label>
              <div class="input-wrapper">
                <span class="input-icon">👤</span>
                <input 
                  type="text" 
                  id="username" 
                  v-model="loginForm.username" 
                  placeholder="请输入管理员账号"
                  required
                  :class="{ 'input-error': errorMessage }"
                >
              </div>
            </div>
            
            <div class="form-group">
              <label for="password">密码</label>
              <div class="input-wrapper">
                <span class="input-icon">🔒</span>
                <input 
                  type="password" 
                  id="password" 
                  v-model="loginForm.password" 
                  placeholder="请输入密码"
                  required
                  :class="{ 'input-error': errorMessage }"
                >
              </div>
            </div>
            
            <div class="form-options">
              <label class="remember-me">
                <input type="checkbox" v-model="rememberMe">
                <span>记住我</span>
              </label>
              <a href="#" class="forgot-password">忘记密码？</a>
            </div>
            
            <!-- 错误提示 -->
            <div v-if="errorMessage" class="error-message">
              <span class="error-icon">⚠️</span>
              <span>{{ errorMessage }}</span>
            </div>
            
            <button type="submit" class="login-btn" :disabled="isLoading">
              <span v-if="isLoading" class="btn-loading">⌛</span>
              <span class="btn-text">{{ isLoading ? '登录中...' : '登录' }}</span>
              <span class="btn-arrow">→</span>
            </button>
          </form>
          
          <div class="login-footer">
            <p>© 2026 老年伴侣系统 版权所有</p>
          </div>
        </div>
      </div>
    </div>
    
    <div class="success-modal" v-if="showSuccessModal" @click.self="closeModal">
      <div class="modal-content">
        <div class="modal-icon">
          <svg viewBox="0 0 100 100" class="success-icon">
            <circle cx="50" cy="50" r="50" fill="url(#successGradient)"/>
            <path d="M30 50 L45 65 L70 35" stroke="white" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round" class="check-mark"/>
            <defs>
              <linearGradient id="successGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#6EE7B7"/>
                <stop offset="100%" style="stop-color:#34D399"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <h3 class="modal-title">登录成功</h3>
        <p class="modal-message">欢迎回来，正在跳转到管理页面...</p>
        <div class="modal-progress">
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: progress + '%' }"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
// 导入Vue相关API
import { reactive, ref, onMounted } from 'vue'
// 导入路由API
import { useRouter } from 'vue-router'
// 导入请求工具
import request from '../utils/request'

// 初始化路由实例
const router = useRouter()

// 登录表单数据
const loginForm = reactive({
  username: '',
  password: ''
})

// 记住我状态
const rememberMe = ref(false)
// 登录成功模态框显示状态
const showSuccessModal = ref(false)
// 登录成功后进度条值
const progress = ref(0)
// 错误提示信息
const errorMessage = ref('')
// 登录加载状态
const isLoading = ref(false)

// 页面加载时，从本地存储读取登录信息
onMounted(() => {
  // 从本地存储获取保存的登录信息
  const savedLogin = localStorage.getItem('adminLogin')
  if (savedLogin) {
    try {
      // 解析本地存储中的登录信息
      const loginData = JSON.parse(savedLogin)
      // 填充表单数据
      loginForm.username = loginData.username
      loginForm.password = loginData.password
      // 设置记住我为选中状态
      rememberMe.value = true
    } catch (error) {
      // 处理解析失败的情况
      console.error('读取本地存储失败:', error)
    }
  }
})

// 关闭登录成功模态框
const closeModal = () => {
  showSuccessModal.value = false
  progress.value = 0
}

// 处理登录逻辑
const handleLogin = async () => {
  console.log('登录信息:', loginForm)
  console.log('记住我:', rememberMe.value)
  
  // 清除之前的错误信息
  errorMessage.value = ''
  
  // 验证表单数据
  if (loginForm.username && loginForm.password) {
    try {
      // 设置加载状态
      isLoading.value = true
      
      // 发送登录请求（使用代理地址）
      const data = await request.post('/login', loginForm)
      console.log('登录响应:', data)
      
      // 处理登录成功
      if (data.success) {
        console.log('登录成功，响应数据:', data)
        console.log('响应中的token:', data.data?.token)
        // 存储token
        if (data.data?.token) {
          request.setToken(data.data.token)
          console.log('token已存储')
        } else {
          console.log('响应中没有token')
        }
        
        // 处理记住我功能
        if (rememberMe.value) {
          // 保存登录信息到本地存储
          localStorage.setItem('adminLogin', JSON.stringify({
            username: loginForm.username,
            password: loginForm.password
          }))
        } else {
          // 清除本地存储中的登录信息
          localStorage.removeItem('adminLogin')
        }
        
        // 显示登录成功模态框
        showSuccessModal.value = true
        
        // 模拟登录成功后跳转到管理页面的进度
        let currentProgress = 0
        const interval = setInterval(() => {
          currentProgress += 2
          progress.value = currentProgress
          
          if (currentProgress >= 100) {
            clearInterval(interval)
            setTimeout(() => {
              closeModal()
              router.push('/admin/dashboard')  // 跳转到管理页面
            }, 300)
          }
        }, 30)
      } else {
        // 处理登录失败
        errorMessage.value = '登录失败: ' + (data.errorMsg || '用户名或密码错误')
      }
    } catch (error) {
      // 处理网络错误
      console.error('登录请求失败:', error)
      errorMessage.value = '登录失败: 网络错误，请稍后重试'
    } finally {
      // 重置加载状态
      isLoading.value = false
    }
  } else {
    // 提示用户输入账号密码
    errorMessage.value = '请输入账号和密码'
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  width: 100vw;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #E8EEF5 0%, #F3F4F6 100%);
  padding: 0;
  margin: 0;
  overflow: hidden;
}

.login-wrapper {
  display: flex;
  width: 100%;
  height: 100%;
  background: white;
  border-radius: 0;
  box-shadow: none;
  overflow: hidden;
}

.left-section {
  flex: 1;
  background: linear-gradient(135deg, #D1E3F1 0%, #E8EEF5 100%);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 60px;
  color: #374151;
  position: relative;
  overflow: hidden;
}

.left-section::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 50%);
  animation: rotate 30s linear infinite;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.logo-container {
  position: relative;
  z-index: 1;
  margin-bottom: 30px;
}

.logo {
  width: 180px;
  height: 180px;
  filter: drop-shadow(0 8px 20px rgba(0, 0, 0, 0.2));
  object-fit: contain;
  background: transparent;
}

.system-title {
  font-size: 42px;
  font-weight: 700;
  margin: 0 0 20px 0;
  position: relative;
  z-index: 1;
  letter-spacing: 2px;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
}

.system-slogan {
  font-size: 18px;
  margin: 0 0 50px 0;
  opacity: 0.95;
  position: relative;
  z-index: 1;
  font-weight: 300;
  text-align: center;
  line-height: 1.6;
}

.features {
  display: flex;
  gap: 30px;
  position: relative;
  z-index: 1;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  backdrop-filter: blur(10px);
  transition: all 0.3s;
}

.feature-item:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-5px);
}

.feature-icon {
  font-size: 32px;
}

.feature-text {
  font-size: 14px;
  font-weight: 500;
}

.right-section {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px;
  background: #f8f9fa;
}

.login-form-container {
  width: 100%;
  max-width: 450px;
}

.form-title {
  font-size: 32px;
  color: #2d3748;
  margin: 0 0 10px 0;
  font-weight: 700;
}

.form-subtitle {
  font-size: 16px;
  color: #718096;
  margin: 0 0 40px 0;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.form-group label {
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 16px;
  font-size: 20px;
  z-index: 1;
}

.form-group input {
  width: 100%;
  padding: 16px 16px 16px 50px;
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  font-size: 15px;
  transition: all 0.3s;
  outline: none;
  background: white;
}

.form-group input:focus {
  border-color: #A8B5C2;
  box-shadow: 0 0 0 4px rgba(168, 181, 194, 0.15);
}

.form-group input::placeholder {
  color: #a0aec0;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: -10px;
}

.remember-me {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #718096;
  cursor: pointer;
  user-select: none;
}

.remember-me input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.forgot-password {
  font-size: 14px;
  color: #6B7280;
  text-decoration: none;
  transition: color 0.3s;
}

.forgot-password:hover {
  color: #374151;
  text-decoration: underline;
}

.login-btn {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  padding: 18px;
  background: linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%);
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 18px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s;
  margin-top: 10px;
  letter-spacing: 1px;
  box-shadow: 0 4px 15px rgba(168, 181, 194, 0.4);
}

.login-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(168, 181, 194, 0.5);
}

.login-btn:active {
  transform: translateY(-1px);
}

.login-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.login-btn:disabled:hover .btn-arrow {
  transform: none;
}

.btn-arrow {
  font-size: 20px;
  transition: transform 0.3s;
}

.btn-loading {
  margin-right: 8px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.login-btn:hover .btn-arrow {
  transform: translateX(5px);
}

/* 错误提示样式 */
.error-message {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: rgba(254, 226, 226, 0.8);
  border: 1px solid #fecaca;
  border-radius: 8px;
  color: #dc2626;
  font-size: 14px;
  margin-bottom: 10px;
  animation: fadeIn 0.3s ease;
}

.error-icon {
  font-size: 16px;
}

/* 输入框错误状态 */
.input-error {
  border-color: #fecaca !important;
  box-shadow: 0 0 0 4px rgba(254, 226, 226, 0.2) !important;
}

.login-footer {
  margin-top: 40px;
  text-align: center;
}

.login-footer p {
  font-size: 13px;
  color: #a0aec0;
  margin: 0;
}

@media (max-width: 1024px) {
  .login-wrapper {
    flex-direction: column;
    height: 100%;
  }
  
  .left-section {
    padding: 40px;
  }
  
  .logo {
    width: 120px;
    height: 120px;
    object-fit: contain;
    background: transparent;
  }
  
  .system-title {
    font-size: 32px;
  }
  
  .system-slogan {
    font-size: 16px;
  }
  
  .features {
    gap: 15px;
  }
  
  .feature-item {
    padding: 15px;
  }
  
  .right-section {
    padding: 40px;
  }
}

@media (max-width: 768px) {
  .left-section {
    padding: 30px;
  }
  
  .logo {
    width: 100px;
    height: 100px;
    object-fit: contain;
    background: transparent;
  }
  
  .system-title {
    font-size: 28px;
  }
  
  .features {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .right-section {
    padding: 30px 20px;
  }
  
  .login-form-container {
    max-width: 100%;
  }
}

.success-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.modal-content {
  background: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: slideUp 0.4s ease;
  min-width: 320px;
}

@keyframes slideUp {
  from {
    transform: translateY(30px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.modal-icon {
  margin-bottom: 20px;
  animation: scaleIn 0.5s ease;
}

@keyframes scaleIn {
  from {
    transform: scale(0);
  }
  to {
    transform: scale(1);
  }
}

.success-icon {
  width: 100px;
  height: 100px;
  filter: drop-shadow(0 8px 20px rgba(110, 231, 183, 0.4));
}

.check-mark {
  stroke-dasharray: 60;
  stroke-dashoffset: 60;
  animation: drawCheck 0.6s ease 0.3s forwards;
}

@keyframes drawCheck {
  to {
    stroke-dashoffset: 0;
  }
}

.modal-title {
  font-size: 24px;
  color: #2d3748;
  margin: 0 0 10px 0;
  font-weight: 700;
}

.modal-message {
  font-size: 15px;
  color: #718096;
  margin: 0 0 25px 0;
  line-height: 1.6;
}

.modal-progress {
  margin-top: 10px;
}

.progress-bar {
  width: 100%;
  height: 6px;
  background: #e2e8f0;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #6EE7B7 0%, #34D399 100%);
  border-radius: 3px;
  transition: width 0.1s linear;
}
</style>
