<template>
  <div class="dashboard-container">
    <div class="sidebar">
      <div class="sidebar-header">
        <img src="/src/assets/老年伴侣系统 logo 设计.png" alt="Logo" class="sidebar-logo">
        <h2 class="sidebar-title">老年伴侣系统</h2>
      </div>
      
      <nav class="sidebar-nav">
        <a href="#" class="nav-item" :class="{ active: activeTab === 'users' }" @click.prevent="activeTab = 'users'">
          <span class="nav-icon">👥</span>
          <span>用户账户管理</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'devices' }" @click.prevent="activeTab = 'devices'">
          <span class="nav-icon">📱</span>
          <span>设备管理</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'packages' }" @click.prevent="activeTab = 'packages'">
          <span class="nav-icon">📦</span>
          <span>服务套餐管理</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'alerts' }" @click.prevent="activeTab = 'alerts'">
          <span class="nav-icon">🔔</span>
          <span>全局告警中心</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'health' }" @click.prevent="activeTab = 'health'">
          <span class="nav-icon">❤️</span>
          <span>健康数据看板</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'system' }" @click.prevent="activeTab = 'system'">
          <span class="nav-icon">🖥️</span>
          <span>系统运行监控</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'content' }" @click.prevent="activeTab = 'content'">
          <span class="nav-icon">📚</span>
          <span>内容库管理</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'activities' }" @click.prevent="activeTab = 'activities'">
          <span class="nav-icon">📅</span>
          <span>活动管理</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'api' }" @click.prevent="activeTab = 'api'">
          <span class="nav-icon">🔗</span>
          <span>API接口管理</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'roles' }" @click.prevent="activeTab = 'roles'">
          <span class="nav-icon">🔐</span>
          <span>角色权限控制</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'audit' }" @click.prevent="activeTab = 'audit'">
          <span class="nav-icon">📋</span>
          <span>数据安全审计</span>
        </a>
        <a href="#" class="nav-item" :class="{ active: activeTab === 'security' }" @click.prevent="activeTab = 'security'">
          <span class="nav-icon">🛡️</span>
          <span>安全策略配置</span>
        </a>
      </nav>
      
      <div class="sidebar-footer">
        <button @click="handleLogout" class="logout-btn">
          <span class="logout-icon">🚪</span>
          <span>退出登录</span>
        </button>
      </div>
    </div>
    
    <div class="main-content">
      <header class="top-bar">
        <div class="top-bar-left">
          <h1 class="page-title">{{ pageTitle }}</h1>
        </div>
        <div class="top-bar-right">
          <div class="user-info">
            <img src="/src/assets/头像2.png" alt="Avatar" class="user-avatar">
            <span class="user-name">超级管理员</span>
          </div>
        </div>
      </header>
      
      <div class="content-wrapper">
        <component :is="currentComponent"></component>
      </div>
    </div>
    
    <div class="logout-modal" v-if="showLogoutModal" @click.self="cancelLogout">
      <div class="modal-content">
        <div class="modal-icon">
          <svg viewBox="0 0 100 100" class="logout-icon-svg">
            <circle cx="50" cy="50" r="50" fill="url(#logoutGradient)"/>
            <path d="M50 30 L50 55" stroke="white" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M50 70 L50 75" stroke="white" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M50 50 L70 50" stroke="white" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M30 50 L50 50" stroke="white" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M30 40 L40 50 L30 60" stroke="white" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <defs>
              <linearGradient id="logoutGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#FCA5A5"/>
                <stop offset="100%" style="stop-color:#F87171"/>
              </linearGradient>
            </defs>
          </svg>
        </div>
        <h3 class="modal-title">退出登录</h3>
        <p class="modal-message">确定要退出登录吗？</p>
        <div class="modal-actions">
          <button class="btn-cancel" @click="cancelLogout">取消</button>
          <button class="btn-confirm" @click="confirmLogout">确定</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import UserManagement from './components/UserManagement.vue'
import DeviceManagement from './components/DeviceManagement.vue'
import PackageManagement from './components/PackageManagement.vue'
import AlertCenter from './components/AlertCenter.vue'
import HealthDashboard from './components/HealthDashboard.vue'
import SystemMonitor from './components/SystemMonitor.vue'
import ContentManagement from './components/ContentManagement.vue'
import ActivityManagement from './components/ActivityManagement.vue'
import ApiManagement from './components/ApiManagement.vue'
import RoleManagement from './components/RoleManagement.vue'
import AuditLog from './components/AuditLog.vue'
import SecurityPolicy from './components/SecurityPolicy.vue'
// 导入请求工具
import request from '../utils/request'

const router = useRouter()
const activeTab = ref('users')

const components = {
  users: UserManagement,
  devices: DeviceManagement,
  packages: PackageManagement,
  alerts: AlertCenter,
  health: HealthDashboard,
  system: SystemMonitor,
  content: ContentManagement,
  activities: ActivityManagement,
  api: ApiManagement,
  roles: RoleManagement,
  audit: AuditLog,
  security: SecurityPolicy
}

const pageTitles = {
  users: '用户账户管理',
  devices: '设备管理',
  packages: '服务套餐管理',
  alerts: '全局告警中心',
  health: '健康数据看板',
  system: '系统运行监控',
  content: '内容库管理',
  activities: '活动管理',
  api: 'API接口管理',
  roles: '角色权限控制',
  audit: '数据安全审计',
  security: '安全策略配置'
}

const currentComponent = computed(() => components[activeTab.value])
const pageTitle = computed(() => pageTitles[activeTab.value])

const showLogoutModal = ref(false)

const handleLogout = () => {
  showLogoutModal.value = true
}

const cancelLogout = () => {
  showLogoutModal.value = false
}

const confirmLogout = () => {
  // 清除token
  request.clearToken()
  // 清除登录信息
  localStorage.removeItem('adminLogin')
  showLogoutModal.value = false
  router.push('/admin/login')
}
</script>

<style scoped>
.dashboard-container {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
  background: #f8f9fa;
}

.sidebar {
  width: 280px;
  background: linear-gradient(180deg, #E8EEF5 0%, #F3F4F6 100%);
  display: flex;
  flex-direction: column;
  padding: 0;
  color: #374151;
  flex-shrink: 0;
  height: 100vh;
}

.sidebar-header {
  padding: 30px 20px;
  text-align: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  flex-shrink: 0;
  background: linear-gradient(135deg, #C8D1DB 0%, #D9E2EC 100%);
}

.sidebar-logo {
  width: 80px;
  height: 80px;
  margin-bottom: 15px;
  object-fit: contain;
  background: transparent;
}

.sidebar-title {
  font-size: 20px;
  font-weight: 700;
  margin: 0;
  letter-spacing: 1px;
}

.sidebar-nav {
  flex: 1;
  padding: 20px 0;
  overflow-y: auto;
}

.nav-section {
  margin-bottom: 10px;
}

.nav-section-title {
  padding: 10px 25px;
  font-size: 12px;
  color: #9CA3AF;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 25px;
  color: #6B7280;
  text-decoration: none;
  transition: all 0.3s;
  border-left: 3px solid transparent;
  cursor: pointer;
  margin-bottom: 5px;
}

.nav-item:hover {
  background: rgba(168, 181, 194, 0.1);
  color: #374151;
}

.nav-item.active {
  background: rgba(168, 181, 194, 0.15);
  color: #374151;
  border-left-color: #A8B5C2;
}

.nav-icon {
  font-size: 18px;
}

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid rgba(168, 181, 194, 0.2);
}

.logout-btn {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 12px;
  background: rgba(168, 181, 194, 0.1);
  border: none;
  border-radius: 8px;
  color: #6B7280;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.logout-btn:hover {
  background: rgba(168, 181, 194, 0.2);
  color: #374151;
}

.logout-icon {
  font-size: 18px;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-bar {
  background: #F3F4F6;
  padding: 20px 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.page-title {
  font-size: 24px;
  color: #2d3748;
  margin: 0;
  font-weight: 700;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.user-name {
  font-size: 15px;
  color: #4a5568;
  font-weight: 600;
}

.content-wrapper {
  flex: 1;
  overflow-y: auto;
  padding: 30px;
}

@media (max-width: 1024px) {
  .sidebar {
    width: 240px;
  }
  
  .sidebar-header {
    padding: 20px 15px;
  }
  
  .sidebar-logo {
    width: 60px;
    height: 60px;
  }
  
  .sidebar-title {
    font-size: 16px;
  }
  
  .nav-item {
    padding: 12px 15px;
  }
}

@media (max-width: 768px) {
  .dashboard-container {
    flex-direction: column;
  }
  
  .sidebar {
    width: 100%;
    height: auto;
    max-height: 200px;
  }
  
  .sidebar-nav {
    display: none;
  }
}

.logout-modal {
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

.logout-modal .modal-content {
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

.logout-modal .modal-icon {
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

.logout-icon-svg {
  width: 80px;
  height: 80px;
  filter: drop-shadow(0 8px 20px rgba(252, 165, 165, 0.4));
}

.logout-modal .modal-title {
  font-size: 24px;
  color: #2d3748;
  margin: 0 0 10px 0;
  font-weight: 700;
}

.logout-modal .modal-message {
  font-size: 15px;
  color: #718096;
  margin: 0 0 25px 0;
  line-height: 1.6;
}

.logout-modal .modal-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.logout-modal .btn-cancel,
.logout-modal .btn-confirm {
  flex: 1;
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.logout-modal .btn-cancel {
  background: #f3f4f6;
  color: #4a5568;
}

.logout-modal .btn-cancel:hover {
  background: #e5e7eb;
}

.logout-modal .btn-confirm {
  background: linear-gradient(135deg, #FCA5A5 0%, #F87171 100%);
  color: white;
}

.logout-modal .btn-confirm:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(252, 165, 165, 0.4);
}
</style>
