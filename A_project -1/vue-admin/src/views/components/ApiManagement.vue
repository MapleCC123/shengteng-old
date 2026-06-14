<template>
  <div class="api-management">
    <div class="action-bar">
      <button class="btn-primary" @click="showAddModal = true">
        <span>➕</span>
        <span>添加接口</span>
      </button>
    </div>
    
    <div class="api-list">
      <div class="api-card" v-for="api in apis" :key="api.id">
        <div class="api-header">
          <div class="api-icon" :style="{ background: api.color }">
            {{ api.icon }}
          </div>
          <div class="api-info">
            <h3 class="api-name">{{ api.name }}</h3>
            <p class="api-provider">{{ api.provider }}</p>
          </div>
          <div class="api-status" :class="api.status">
            {{ api.statusText }}
          </div>
        </div>
        
        <div class="api-details">
          <div class="detail-item">
            <span class="detail-label">接口地址</span>
            <span class="detail-value">{{ api.endpoint }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">认证方式</span>
            <span class="detail-value">{{ api.auth }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">调用次数</span>
            <span class="detail-value">{{ api.calls }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">成功率</span>
            <span class="detail-value">{{ api.successRate }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">平均响应</span>
            <span class="detail-value">{{ api.responseTime }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">最后调用</span>
            <span class="detail-value">{{ api.lastCall }}</span>
          </div>
        </div>
        
        <div class="api-actions">
          <button class="btn-test" @click="testApi(api)">
            <span>🧪</span>
            <span>测试</span>
          </button>
          <button class="btn-edit" @click="editApi(api)">
            <span>✏️</span>
            <span>编辑</span>
          </button>
          <button class="btn-toggle" @click="toggleApi(api)">
            {{ api.status === 'active' ? '停用' : '启用' }}
          </button>
        </div>
      </div>
    </div>
    
    <div class="modal" v-if="showAddModal" @click.self="showAddModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ editingApi ? '编辑接口' : '添加接口' }}</h3>
          <button class="close-btn" @click="showAddModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>接口名称</label>
            <input type="text" class="form-input" placeholder="请输入接口名称" v-model="apiForm.name">
          </div>
          <div class="form-group">
            <label>服务提供商</label>
            <input type="text" class="form-input" placeholder="请输入服务提供商" v-model="apiForm.provider">
          </div>
          <div class="form-group">
            <label>接口地址</label>
            <input type="text" class="form-input" placeholder="请输入接口地址" v-model="apiForm.endpoint">
          </div>
          <div class="form-group">
            <label>认证方式</label>
            <select class="form-select" v-model="apiForm.auth">
              <option value="API Key">API Key</option>
              <option value="OAuth 2.0">OAuth 2.0</option>
              <option value="Basic Auth">Basic Auth</option>
              <option value="JWT">JWT</option>
            </select>
          </div>
          <div class="form-group">
            <label>认证密钥</label>
            <input type="password" class="form-input" placeholder="请输入认证密钥" v-model="apiForm.secret">
          </div>
          <div class="form-group">
            <label>接口描述</label>
            <textarea class="form-textarea" rows="3" placeholder="请输入接口描述" v-model="apiForm.description"></textarea>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="showAddModal = false">取消</button>
          <button class="btn-primary" @click="saveApi">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const showAddModal = ref(false)
const editingApi = ref(null)

const apiForm = ref({
  name: '',
  provider: '',
  endpoint: '',
  auth: 'API Key',
  secret: '',
  description: ''
})

const apis = ref([
  {
    id: 1,
    name: '医院挂号',
    provider: '市人民医院',
    icon: '🏥',
    color: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)',
    endpoint: 'https://api.hospital.com/booking',
    auth: 'API Key',
    calls: '12,345',
    successRate: '99.8%',
    responseTime: '156ms',
    lastCall: '2025-01-15 10:30',
    status: 'active',
    statusText: '运行中'
  },
  {
    id: 2,
    name: '外卖配送',
    provider: '美团外卖',
    icon: '🛵',
    color: 'linear-gradient(135deg, #FCA5A5 0%, #FECACA 100%)',
    endpoint: 'https://api.meituan.com/delivery',
    auth: 'OAuth 2.0',
    calls: '8,567',
    successRate: '99.5%',
    responseTime: '234ms',
    lastCall: '2025-01-15 10:25',
    status: 'active',
    statusText: '运行中'
  },
  {
    id: 3,
    name: '药品配送',
    provider: '京东健康',
    icon: '💊',
    color: 'linear-gradient(135deg, #93C5FD 0%, #DBEAFE 100%)',
    endpoint: 'https://api.jdhealth.com/pharmacy',
    auth: 'API Key',
    calls: '5,678',
    successRate: '99.2%',
    responseTime: '189ms',
    lastCall: '2025-01-15 10:20',
    status: 'active',
    statusText: '运行中'
  },
  {
    id: 4,
    name: '紧急呼叫',
    provider: '120急救中心',
    icon: '🚑',
    color: 'linear-gradient(135deg, #FCA5A5 0%, #FEE2E2 100%)',
    endpoint: 'https://api.emergency.com/call',
    auth: 'JWT',
    calls: '234',
    successRate: '100%',
    responseTime: '45ms',
    lastCall: '2025-01-15 09:45',
    status: 'active',
    statusText: '运行中'
  },
])

const testApi = (api) => {
  alert(`测试接口：${api.name}\n接口地址：${api.endpoint}`)
}

const editApi = (api) => {
  editingApi.value = api
  apiForm.value = {
    name: api.name,
    provider: api.provider,
    endpoint: api.endpoint,
    auth: api.auth,
    secret: '',
    description: ''
  }
  showAddModal.value = true
}

const toggleApi = (api) => {
  if (confirm(`确定要${api.status === 'active' ? '停用' : '启用'}接口 ${api.name} 吗？`)) {
    api.status = api.status === 'active' ? 'inactive' : 'active'
    api.statusText = api.status === 'active' ? '运行中' : '已停用'
  }
}

const saveApi = () => {
  alert('接口保存成功')
  showAddModal.value = false
  editingApi.value = null
}
</script>

<style scoped>
.api-management {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.action-bar {
  margin-bottom: 24px;
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(168, 181, 194, 0.4);
}

.api-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 24px;
}

.api-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s;
}

.api-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.api-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  border-bottom: 1px solid #e2e8f0;
}

.api-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: white;
  flex-shrink: 0;
}

.api-info {
  flex: 1;
}

.api-name {
  margin: 0 0 4px 0;
  font-size: 18px;
  color: #2d3748;
  font-weight: 700;
}

.api-provider {
  margin: 0;
  font-size: 13px;
  color: #718096;
}

.api-status {
  padding: 6px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.api-status.active {
  background: #D1FAE5;
  color: #6EE7B7;
}

.api-status.inactive {
  background: #FEE2E2;
  color: #FCA5A5;
}

.api-details {
  padding: 20px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.detail-label {
  font-size: 12px;
  color: #a0aec0;
}

.detail-value {
  font-size: 14px;
  color: #2d3748;
  font-weight: 600;
  word-break: break-all;
}

.api-actions {
  display: flex;
  gap: 8px;
  padding: 16px 20px;
  background: #f8f9fa;
  border-top: 1px solid #e2e8f0;
}

.btn-test, .btn-edit, .btn-toggle {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

.btn-test {
  background: #E8EEF5;
  color: #6B7280;
}

.btn-test:hover {
  background: #A8B5C2;
  color: white;
}

.btn-edit {
  background: #F3E8FF;
  color: #C4B5FD;
}

.btn-edit:hover {
  background: #C4B5FD;
  color: white;
}

.btn-toggle {
  background: #f3f4f6;
  color: #4a5568;
}

.btn-toggle:hover {
  background: #e5e7eb;
}

.modal {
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
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #e2e8f0;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  color: #2d3748;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #a0aec0;
  transition: color 0.3s;
}

.close-btn:hover {
  color: #4a5568;
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
}

.form-input {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
}

.form-input:focus {
  border-color: #A8B5C2;
}

.form-select {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
}

.form-select:focus {
  border-color: #A8B5C2;
}

.form-textarea {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  resize: vertical;
  font-family: inherit;
}

.form-textarea:focus {
  border-color: #A8B5C2;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px 24px;
  border-top: 1px solid #e2e8f0;
}

.btn-secondary {
  padding: 10px 20px;
  background: #f3f4f6;
  color: #4a5568;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-secondary:hover {
  background: #e5e7eb;
}
</style>
